#!/usr/bin/env python3
"""Local FLAC trimmer: serves index.html, cuts sample-accurate and lossless with ffmpeg."""
import os, re, subprocess, tempfile, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8777

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        with open(os.path.join(HERE, "index.html"), "rb") as f:
            body = f.read()
        self._send(200, body, "text/html; charset=utf-8")

    def do_POST(self):
        q = parse_qs(urlparse(self.path).query)
        try:
            start, end = float(q["start"][0]), float(q["end"][0])
            fi, fo = float(q.get("fi", ["0"])[0]), float(q.get("fo", ["0"])[0])
            curve = q.get("curve", ["qsin"])[0]
            assert 0 <= start < end and 0 <= fi and 0 <= fo and fi + fo <= end - start
            assert curve in ("tri", "qsin", "log", "exp")
        except Exception:
            return self._send(400, b"bad start/end", "text/plain")
        fades = (f",afade=t=in:st=0:d={fi:.6f}:curve={curve}" if fi else "") + \
                (f",afade=t=out:st={end - start - fo:.6f}:d={fo:.6f}:curve={curve}" if fo else "")
        name = re.sub(r"[^\w\-. ]", "_", q.get("name", ["audio"])[0]).rsplit(".", 1)[0]
        data = self.rfile.read(int(self.headers["Content-Length"]))
        with tempfile.TemporaryDirectory() as d:
            src, dst = os.path.join(d, "in"), os.path.join(d, "out.flac")
            open(src, "wb").write(data)
            cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src,
                   "-map", "0:a:0", "-map", "0:v?", "-map_metadata", "0",
                   # atrim is sample-exact; asetnsamples avoids a tiny first block the FLAC encoder rejects
                   "-af", f"atrim=start={start:.6f}:end={end:.6f},asetpts=N/SR/TB{fades},asetnsamples=n=4096:p=0",
                   "-c:a", "flac", "-compression_level", "8", "-c:v", "copy", dst]
            r = subprocess.run(cmd, capture_output=True)
            if r.returncode:
                return self._send(500, r.stderr, "text/plain")
            out = open(dst, "rb").read()
        fn = f"{name}_{start:.3f}-{end:.3f}.flac"
        self._send(200, out, "audio/flac", {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(fn)}"})

    def _send(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}/"
    print("FLAC trimmer:", url, "(Ctrl+C to stop)")
    webbrowser.open(url)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
