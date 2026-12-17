blender -b --factory-startup -t 12 --python-exit-code 1 -P build.py -P hair.py -P render.py -- "$@" > trial.log 2>&1
tail -15 trial.log
