# Studio Dandan

The studio's brand and its public site, served by GitHub Pages from the root of `main` as
https://studiodandan.github.io/ (the repository must be `studiodandan/studiodandan.github.io`).

| Path | What |
| --- | --- |
| `/` | The studio's page: the mark, its games, contact |
| `/nonovariants/` (`ko/`, `ja/`) | Nonogram Variants' introduction, with its own `assets/` |
| `/privacy/` (`ko/`, `ja/`) | The privacy policy (the game on Steam and Google Play, and this site) |
| `/app-ads.txt` | For AdMob: it must stay at the root of the stores' developer website |
| `brand/` | The mark as SVG, avatars and the social preview (`brand/source/make.py` redraws the PNGs) |

The pages are generated; edit `tools/build.py` (text, layout, the studio page's CSS) or `src/site.css`
(the game's page), then:

    python tools/build.py              # pages, fonts, images; trailers only if missing
    python tools/build.py --video      # also re-encode the trailers
    python tools/build.py --no-images  # pages and fonts only

It reads screenshots, capsules and trailers from `D:/dev/nonovariants-assets` (`--assets` to change).
Needs Python with Pillow and fontTools, and ffmpeg for the trailers.

Preview: `python -m http.server 5175` in this folder, then http://localhost:5175/.

Fonts (Archivo, Jost, Zen Maru Gothic, Gowun Dodum) are under the SIL Open Font License; the
licence is copied next to them (`assets/fonts/OFL.txt`, `nonovariants/assets/fonts/OFL.txt`).

Moved here on 2026-12-11 from the `nonovariants.github.io` folder, which was never published.
