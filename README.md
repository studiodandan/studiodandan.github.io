# Studio Dandan

The studio's brand and its public site, served by GitHub Pages from `docs/` on `main` as
https://studiodandan.github.io/ (the repository must be `studiodandan/studiodandan.github.io`).
Pages settings: Deploy from a branch, `main`, `/docs`. Only `docs/` is served; `tools/`, `src/` and `brand/` are not.
The repository is private until the game's pages go public, so Pages is off for now.

| Served path (`docs/…`) | What |
| --- | --- |
| `/` | The studio's page: the mark, its games, contact |
| `/nonovariants/` (`ko/`, `ja/`) | Nonogram Variants' introduction, with its own `assets/` |
| `/privacy/` (`ko/`, `ja/`) | The privacy policy (the game on Steam and Google Play, and this site) |
| `/app-ads.txt` | For AdMob: it must stay at the root of the stores' developer website |

Not served: `brand/` (the mark as SVG, avatars and the social preview; `brand/source/make.py` redraws the PNGs),
`src/` (the fonts, icon and game stylesheet the build starts from) and `tools/`.

The pages are generated; edit `tools/build.py` (text, layout, the studio page's CSS) or `src/site.css`
(the game's page), then:

    python tools/build.py              # pages, fonts, images; trailer posters only if missing
    python tools/build.py --video      # also remake the trailer posters
    python tools/build.py --no-images  # pages and fonts only

It reads screenshots, capsules and trailers from `D:/dev/nonovariants-assets` (`--assets` to change).
Needs Python with Pillow and fontTools, and ffmpeg for the trailer posters. The trailers themselves are on
YouTube (their ids are in `STRINGS`); the page loads YouTube's player only when the trailer is played.

Preview: `python -m http.server 5175 --directory docs`, then http://localhost:5175/.

Fonts (Archivo, Jost, Zen Maru Gothic, Gowun Dodum) are under the SIL Open Font License; the
licence is copied next to them (`docs/assets/fonts/OFL.txt`, `docs/nonovariants/assets/fonts/OFL.txt`).

Moved here on 2026-12-11 from the `nonovariants.github.io` folder, which was never published.
