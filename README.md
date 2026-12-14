# flac-cutter-lossless

A local, browser-based FLAC cutter. Pick the cut points on the waveform with millisecond precision, then download a FLAC whose audio samples are bit-identical to the source.

## Why not `ffmpeg -c copy`?

Stream copy can only cut FLAC at frame boundaries (about 93 ms at 44.1 kHz). This tool cuts sample-accurately with `atrim` and writes the result back to FLAC. FLAC is lossless, so the decoded PCM of the cut equals the same range of the original: no resampling, no dither, no gain change. Bit depth, sample rate, tags and cover art are kept.

Check it yourself (start sample 441000 = 10 s at 44.1 kHz):

```bash
ffmpeg -v error -i original.flac -af atrim=start_sample=441000:end_sample=882000 -f md5 -c:a pcm_s16le -
ffmpeg -v error -i cut.flac -f md5 -c:a pcm_s16le -
```

The two MD5 values match.

## Features

- Waveform with zoom (wheel) down to single milliseconds, pan (shift+wheel)
- Drag to select; drag the green/red edges to adjust; ±10 ms nudges; type exact seconds
- Scrub: drag the white cursor or the bottom time strip to hear the audio under it
- Play selection (Space), play from cursor (Enter)
- Optional fade in / fade out (4 curves). Only the fade region changes; every other sample stays bit-identical. Leave both at 0 for a pure cut.

## Requirements

- Python 3 (standard library only)
- ffmpeg on `PATH`
- A modern browser

## Run

```bash
python3 server.py
```

It opens `http://127.0.0.1:8777/`. The server listens on localhost only; your file never leaves your machine. The cut file is downloaded as `<name>_<start>-<end>.flac`.

## License

MIT
