# Eichbaum-Brauerei, Mannheim, um 1927

Interactive 3D reconstruction of the Eichbaum brewery on Käfertaler Straße in Mannheim around 1927, with the director's villa, brewhouse, malthouse, horse-drawn beer wagons and brewery staff in period clothing.

**Open it:** https://vengarl243.github.io/eichbaum-1927/ (optimized for phones)

The layout follows the historical 1927 factory view held by the [MARCHIVUM](https://www.marchivum.de/sites/default/files/2018-04/NST_Ost_Brauerei.pdf). Dimensions, colours, rear façades, courtyards, clothing and figures are interpretive additions.

## Project layout

| Folder | What it is |
|---|---|
| `docs/` | Phone/web version, served by GitHub Pages |
| `tools/` | Helper scripts: build the web version, serve it locally, phone emulator test |
| `work/` | Stage 1: first model (Blender, Python) |
| `Atelier/` → `Realismus/` | Stage 2: photorealistic materials, windows, draft horses |
| `Figuren/` → `Edition/` | Stage 3 (current): realistic people in 1927 clothing, horse lighting |
| `Claude/` | Variant hosted as a private claude.ai artifact |

Only scripts and `docs/` are in Git. Blender files, GLBs, renders, downloaded textures, base models and reference photos stay on the local machine (`.gitignore`).

## Rebuilding

Requires Blender 5.3, Node.js and the local asset folders.

1. `cd Figuren && bash finish.sh`: builds the scene in Blender and writes `Edition/Eichbaum_1927_Edition.blend`, `.glb` and the renders.
2. `cd Figuren && bash release.sh`: optimizes and validates the GLB, packs the offline desktop viewer `Edition/Eichbaum_1927_Edition.html`.
3. `tools/build-web.sh`: makes the phone version in `docs/` (simplified trees, WebP textures, compressed model).
4. `tools/serve.sh`, then `tools/phone-test.sh`: check it locally.
5. Commit and push: GitHub Pages updates the public site within about a minute.

## Credits

- Historical reference: MARCHIVUM, Mannheim
- Materials and sky: [Poly Haven](https://polyhaven.com), CC0
- Base models for draft horses and figures: [Mint](https://mint.gg/free-3d-models/), CC0
- Rendering on the web: [three.js](https://threejs.org), MIT License
