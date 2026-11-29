# The one-minute TEF video: frames, subtitles, draft

Script and shot list: `docs/26-final-video.md` (office version, 29 Nov 2026). The number in each file name is its
place in the video.

- `02-europe-road.jpg`, `04-ferry-held.jpg`, `06-meeting-carriers.jpg`, `07-building-the-line.jpg`, `08-network.jpg` —
  felt scenes from `design/final-pitch/` that are not in the final deck or on the site, set on a 1920×1080 paper frame.
- `03-countries-map.png` — drawn from `site/data/europe-map.json` (Natural Earth 1:50m, public domain) by `map.html`:
  every country its own tone, neighbours never the same; red dots are the crossings the radar watches.
- `10-end-card.png` — `endcard.html`: logo, the three functions, zhol.live over `close-vineyard.jpg`.
- `zhol-video.srt` — the English subtitles with the planned timings.
- `build_draft.py` — builds the srt and a silent draft mp4 (push-in on each still, subtitles burned in, grey cards
  where the face shots and the screen recording go): `python3 design/final-video/build_draft.py <out_dir>`.
  Frames 01, 05 and 09 are filmed by the team.

## HyperFrames version (29 Nov 2026)

`hf/` is the same minute as a HyperFrames project (plugin `hyperframes@hyperframes`, CLI 0.9.106): `python3 build.py`
writes `index.html` and one scene per file in `hf/compositions/`; the map assembles country by country from
`site/data/europe-map.json` and lights the crossings; the site part is three real screens of zhol.live (radar, an
event opened, Zholdas the assistant); calm captions in groups of up to six words. Put the filmed clips in
`hf/assets/face-alikhan.mp4` and `hf/assets/face-team.mp4`, run `build.py` again and render.
