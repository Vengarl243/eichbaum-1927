#!/usr/bin/env bash
# Rebuild the phone/web version in docs/ (served by GitHub Pages) from Figuren/release.glb.
# release.glb itself comes from Figuren/release.sh after a Blender build (see README).
set -euo pipefail
cd "$(dirname "$0")/../Figuren"
node phone.mjs   # simplified model -> docs/model-*.bin + docs/parts.json (also Claude/eichbaum.glb)
node -e "
const js=require('../work/node_modules/esbuild').buildSync({nodePaths:['../work/node_modules'],entryPoints:['webapp/view.js'],bundle:true,format:'iife',minify:true,write:false,legalComments:'eof'}).outputFiles[0].text;
require('fs').writeFileSync('../docs/app.js',js+'\n/* three.js – MIT License, Copyright © 2010-2025 three.js authors */\n')"
cp webapp/index.html ../docs/index.html
cp -L sky.hdr ../docs/sky.hdr
touch ../docs/.nojekyll
echo "docs/ rebuilt. Test with tools/serve.sh, then commit and push to update the public site."
