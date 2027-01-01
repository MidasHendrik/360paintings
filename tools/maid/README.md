# The Milkmaid, from painting to body

Everything in metres, seen from the painter's spot in `geo.py` (vanishing point, height of his eye and distance measured in the painting). `WD` is a folder for work in progress, outside the project; `PIC` in `parts.py` is the scan; `MH` is a copy of the CC0 body and shapes of MakeHuman.

1. `parts.py` outlines of every piece in the painting, read by hand
2. `face.py` shape of head and face, fitted to points read in her face; `pose.py` the body, fitted to joints in the picture and to real lengths of bones; `hands.py` both hands, fitted to the picture and to the skin of the jug (`jug.py`)
3. `wear.py`, `cap.py`, `dress.py` clothes over the real body; `sim.py` skirt and apron hung by Blender; `relief.py` folds read from light and dark; `fit.py` outlines to within a pixel or two; `snap.py` edges between two pieces
4. `room.py`, `simtable.py`, `rest.py` kitchen, still life, house, yard, street
5. `sh all.sh 64` meshes (`scene.py`), sheets (`uv.py`), daylight (`bake.py`), paint (`paint.py`); `look.py` quick pictures, `clay.py` the same without paint
6. `pack.py` writes `public/world/vermeer*`
