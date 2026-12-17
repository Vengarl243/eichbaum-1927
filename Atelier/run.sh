set -e
python3 make.py
blender -b -t 12 --factory-startup --python-exit-code 1 -P build.py -P render.py -- "$@"
