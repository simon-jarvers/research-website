# Pralinen film (offline renders)

Procedural Blender/Cycles models of the pralines and the cellophane bag. Not published: the Pages workflow only copies listed folders.

    python3.13 -m venv bl && bl/bin/pip install bpy numpy
    bl/bin/python t_eins.py lebkuchen schnitt      # one still (ganz | schnitt)
    bl/bin/python tuete.py bag.png 40              # the bag, transparent with shadow
    bl/bin/python t_seq.py lebkuchen 0 4           # opening sequence, worker 0 of 4 (79 frames)

`stuecke.py` holds materials, fillings (`FILL`, drafts) and toppings, `tuete.py` the bag, `lib.py` noise, scene and mesh helpers.
