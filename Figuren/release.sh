set -eu
node optimize.mjs >optfinal.log 2>&1
node finalcheck.cjs >checkfinal.log 2>&1
node -e "const r=require('./report.json');if(r.issues.numErrors||r.issues.numWarnings)throw Error('Check report')"
cp release.glb ../Edition/Eichbaum_1927_Edition.glb
node pack.cjs
node test.cjs >offlinefinal.log 2>&1
tail -10 offlinefinal.log
