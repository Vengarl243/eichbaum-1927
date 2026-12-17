set -eu
blender -b --factory-startup -t 13 --python-exit-code 1 -P build.py -P hair.py -P render.py -- export full 8 4 7 3 2 1 6 5 > finish.log 2>&1
tail -15 finish.log
