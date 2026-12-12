# Aqwa source

The live app is the files in the repo root (`index.html`, `sw.js`, `manifest.webmanifest`, `img/`, icons).
They are **generated** from the files in this folder. Edit here, then build.

## Files

| File | What it is |
|---|---|
| `app_v9.js` | All app logic and screens (template-literal HTML, one delegated click handler) |
| `ar_dict.js` | Arabic translations: `AR_DICT` (exact strings) and `AR_RX` (patterns with numbers) |
| `base.html` | Original page shell the build injects into |
| `extra.css`, `theme_a.css`, `v5.css`, `v7.css`, `v9.css` | Styles, appended in that order (`v9.css` is the newest) |
| `img/` | Body map layers: `b-*` male, `bf-*` female, `3d-*` 3D view |
| `ver.txt` | Cache version. Bump it on every release so phones pick up the update |
| `build.py` | Builds everything into `src/site/` |
| `tests/` | Playwright checks (Chrome) |
| `fonts/` | Local copies of the web fonts, used only by the tests |
| `art/` | Logo generator, body art sources, and the scripts that cut the female body map into muscles |

## Release

```
cd src
# 1. bump ver.txt (v20 -> v21)
python3 build.py
# 2. copy the result to the repo root
cp site/index.html site/sw.js site/manifest.webmanifest ..
cp site/img/* ../img/
# 3. commit and push; GitHub Pages deploys in about a minute
```

## Tests

```
cd src && python3 build.py
mkdir -p site/_fonts && cp fonts/* site/_fonts/
(cd site && python3 -m http.server 8765 &)
cd tests && for t in t2 t4 t7 t8 t9 t10 t11 t12; do python3 $t.py; done
```

The tests find Google Chrome on macOS or Linux automatically (see `tests/chrome.py`; set `CHROME=/path/to/chrome` to override). Needs `python3 -m pip install --user playwright`.
Known outdated checks, not app bugs: t2 "cannot change type of a done set", t4 "invalid backup rejected", t5 "service worker precaches body images".

## Notes

- Data lives in the browser's localStorage under the key `pr1`. Never rename the repo: the URL changes and users lose their data.
- Hyrox is hidden behind `HXF=false` in `app_v9.js`. Set it to `true` to bring it back.
- The body map drawing for men was AI-made by Adnan. The female drawing was AI-made too and segmented with `art/seg.py` and `art/make.py`.
