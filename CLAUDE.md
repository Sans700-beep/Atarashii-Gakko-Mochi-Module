# Project: Atarashii Gakko theme (Mochy module) — v4.2, author "Sans700"

Fan theme for a music app. Folder `theme/` is the module: zip its CONTENTS (manifest.json at the zip root) to ship.
`reference/` has the manifests of two good themes (Ki Ni Natteru, Hatsune Miku) — use them as the schema docs; there is no official documentation.
`tools/` are the old Python generators (reference only, paths are stale). `assets/` has the 4 cut-out portraits (PNG, transparent).
Owner chats in Spanish and tests on his phone, sending screenshots. Reply in Spanish, keep answers short, English inside the theme.

## Design
Navy #0B1737, uniform white #FFFFFF, armband red #D7263D, blue spheres. Hand-drawn icons (collar, round glasses, school bag, armband, laurel ring). Everything in the theme is in English. Never write the owner's real name anywhere (author is Sans700). Artwork belongs to its creators; keep it a non-commercial fan theme and credit artists when known.

## Schema facts verified on the owner's phone
- Actions that work: close, editPlayer, like, lyrics, next, playPause, previous, queue, repeat, shuffle, songInfo, details (the last two open the native song box). `options` opens the account options. `songMenu` and `menu` do NOT work.
- Buttons: {"type":"button","action":"shuffle|repeat","size":30,...} — the app draws the icon and state.
- Own sheets: top-level `sheets`, opened with "openSheet"; chips use box + "set":{key,value} + "when":"key=value" / "key!=value"; toggles use "toggle". Sheets with a fixed "height" only scroll with "scroll": true (no height = always scrolls).
- Settings types seen: select, slider, toggle. No image picker, no carousel block (slideshow is faked with looping opacity keyframes).
- Shader uniforms are auto-provided (never declared in the manifest). Player: size, time, density, progress, bass, level, playing... Pages: only size, time, density, touch, pressed, accent. Bar: adds pill, pillShown. AGSL.
- In pages (home) only type-specific keys work: image = image/height/corner/when; no animate, x, y, opacity. `customise.settings` is a list of setting keys; sliders must be in top-level settings.
- The player vertically centres content: making a block taller pushes everything up. Offset visuals with "y" instead of changing heights.
- When the player is taller than the screen (owner's phone: ~800dp minus insets), the LAST blocks get squeezed: a stack gets less height and its children are clamped/cropped to it. Keep every view's total block height <= 615 dp (header..last block; art/disc/video/lyrics all sit at 614-615 in 5.0, ~8 dp margin); a child taller than its stack is clamped too.
- Video: {"type":"cover","aspect":"16:9","size":1,"media":"video"} inside a `view=video` column.
- Page backgrounds are cropped to the phone aspect (1080x2400): compose wallpapers at that size.

## Current state (5.0)
Player views (art/disc/video/lyrics), 8 artworks + slideshow, shuffle/repeat, NEXT side tab, title card opens song box (songInfo), player order: header, visualizer "Blue Sphere Stage" (player.blocks[2]; native bars + images/viz_*.png from tools/make_viz.py), views (art/disc/video stacks all 137 dp; lyrics view = 248 dp card with viz_girl1-4 dancing in its corners), title card, progress, controls, lyric panel (player.blocks[14], view!=lyrics: viz_girl1-4 cycling every 5 s via looping opacity keyframes + images/lyric_bubble.png oval from tools/make_lyric_panel.py + custom lyrics boxed in the ellipse's inscribed rectangle: anchor/gap/past/next opacity 0 so only the sung line shows). Font: regular Poppins, bold Bangers (OFL) — one font per theme, so every bold text is Bangers. Shaders only get 4 audio numbers (no spectrum): use the native visualizer for anything spectrum-like, options sheet, home with shader-animated spheres (shaders/hb0..hb4.agsl: 92x92 1-bit portraits), library, bar, mini player, CHANGELOG.md.
Not yet verified on the phone: 5.0 disc/video views with the bubble, the lyrics view corner girls.

## Rules for changes
1. Edit the manifest/shaders directly (python json for big edits). 2. Bump version + add to CHANGELOG.md (that is the "commit"). 3. Zip contents as `old-versions/atarashii-gakko-vX.Y.zip` AND copy it over `atarashii-gakko.mochyymodule.zip` at the repo root (README's download link points there, never rename it); update the version in README's download heading. 4. Push to the work branch and fast-forward `main` (the link reads `main`). 5. Say what could not be tested; the owner reports with screenshots. A fix (no new feature) is X.Y.Z, not a new X.Y.
