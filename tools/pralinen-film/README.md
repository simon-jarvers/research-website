# Pralinen: film and 3D models

Procedural Blender/Cycles models of the pralines and the cellophane bag, and the film rendered from them. All shapes and materials are made by the code; no outside models, textures or photos are used.

The page visitors see is the live 3D version in [`live/`](live/README.md), built from the same models. The rendered film is its finished predecessor and the backup. This folder is not published: the Pages workflow only copies listed folders. Models, frames and textures are too large for the repository and are built again by the steps below.

    python3.13 -m venv bl && bl/bin/pip install bpy numpy scikit-image
    bl/bin/python t_eins.py lebkuchen schnitt      # one still (ganz | schnitt)
    bl/bin/python t_szene.py himbeer 1500 40 1     # cut praline with its ingredients (width, samples, threads)
    bl/bin/python t_szene.py himbeer 720 48 1 g    # whole praline with shadow
    bl/bin/python tuete.py bag.png 72 1050         # the bag with six pralines (samples, width; add x for the clip)
    bl/bin/python t_seq.py lebkuchen 0 4           # opening sequence, worker 0 of 4 (79 frames)

Scroll film (42 frames per scene, two cuts: `quer` 16:9 and `hoch` 9:16; frames that already exist are skipped):

    bl/bin/python film.py kaffee quer 1280 14 0 1        # scene, cut, width, samples, worker 0 of 1
    bl/bin/python film_tuete.py hoch 608 20 0 4          # the bag; played backwards it is the ending
    bl/bin/python seite/packen.py f seite/f              # frames to transparent WebP sheets (3x2)

`seite/index.html` is the player; it needs `hanken-grotesk.woff2` next to it and the sheets in `f/`.

Things that are not rigid get a new shape per frame: the coffee (`spritzer(..., lauf=)`) is a jet that ripples, thins and tears, with per-point velocity for the blur. The gold clip (`clip(stufen)`) is a flat strip that bends only at its four creases, tips first, before it slips off the neck.

`stuecke.py` holds materials, fillings (`FILL`) and toppings, `zutaten.py` the ingredients, `tuete.py` the bag, `lib.py` noise, scene and mesh helpers.

Each piece is one signed distance field (`koerper`), so the poured foot blends into the body. `bruch` breaks it in half: shell and filling are separate volumes. `licht` is the shared light: broad from the top right, one soft spot from the middle left.

## Blocking

`blocking/` is the low-res directing scene (three.js): camera path, break poses (`POSE`), positions, text and timing are decided there before anything is rendered. To run it, put a three.js module build (`three.module.min.js`, with `CanvasTexture`) and `hanken-grotesk.woff2` next to it. Texts (German and English) live in `texte.js` as normal HTML text, placed in the scene with the camera's matrix.

From blocking to photoreal frames:

    node pose.js 16 pose16.json                                          # camera and every object, 16 frames per scroll unit
    python film_blocking.py pose16.json bauen 640 20 0 1                 # build all models once into bau.blend (about 8 min)
    python film_blocking.py pose16.json tuete 640 20 0 1                 # rebuild only the bag (30 s), needed after a new packing
    python film_blocking.py pose16.json out 960 28 0 4                   # render, worker 0 of 4 (add 0,40,56 for single frames)
    python webpv.py out frames                                           # clean grain and stray shadows, pack 3x3 WebP sheets

A bag holds six: the film opens with the almond marzipan and is refilled with the pistachio one. `t_pack.py` finds a turn for each marzipan in which it touches no neighbour. `mach_vorschau.py` turns the blocking page into the page that plays the rendered frames.

Final quality (motion blur, 40 frames per scroll unit); it can be stopped and started again, finished frames are skipped:

    node pose.js 40 pose40.json           # add "hoch" for the portrait version
    bash nacht.sh pose40.json quer 1600 112        # landscape, stops after 112 minutes
    HOCH=1 bash nacht.sh pose40h.json hoch 800 112 # portrait 1:2

The finished page (`scrollseite/`) needs no 3D library. It plays the packs from `packe.py` and moves live text along the path recorded by `spur.js`:

    BLOCK=blocking node scrollseite/spur.js quer final/quer_spur.json   # and hoch
    python packe.py quer final/f quer 74                                # and hoch
    BLOCK=blocking python scrollseite/mach_seite.py                     # writes final/index.html; film.js and the font go next to it
