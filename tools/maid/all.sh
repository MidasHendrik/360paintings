#!/bin/sh
# the whole chain: meshes, sheets, light, paint
set -e
python3 scene.py > /tmp/sc.log; python3 uv.py > /tmp/uv.log; python3 bake.py ${1:-48} > /tmp/bake.log; python3 paint.py > /tmp/paint.log 2>&1; grep turned /tmp/sc.log; grep bake /tmp/bake.log
