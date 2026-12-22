# Pralinen film (offline renders)

Procedural Blender/Cycles models of the pralines and the cellophane bag. Not published: the Pages workflow only copies listed folders.

    python3.13 -m venv bl && bl/bin/pip install bpy numpy scikit-image
    bl/bin/python t_eins.py lebkuchen schnitt      # one still (ganz | schnitt)
    bl/bin/python t_szene.py himbeer 1500 40 1     # cut praline with its ingredients (width, samples, threads)
    bl/bin/python t_szene.py himbeer 720 48 1 g    # whole praline with shadow
    bl/bin/python tuete.py bag.png 72 1050         # the bag with six pralines (samples, width; add x for the clip)
    bl/bin/python t_seq.py lebkuchen 0 4           # opening sequence, worker 0 of 4 (79 frames)

`stuecke.py` holds materials, fillings (`FILL`) and toppings, `zutaten.py` the ingredients, `tuete.py` the bag, `lib.py` noise, scene and mesh helpers.

Each piece is one signed distance field (`koerper`), so the poured foot blends into the body. `bruch` breaks it in half: shell and filling are separate volumes, and fillings with `fluss` run over the edge. `licht` is the shared light: broad from the top right, one soft spot from the middle left.
