# all parts, three at a time; finished ones are skipped
L="lebkuchen_zu maracuja_zu mandel1 beere1"; for v in maracuja kaffee himbeer nougat mandel pistazie; do L="$L ${v}_h ${v}_v"; done; for v in kaffee himbeer nougat mandel pistazie; do L="$L ${v}_zu"; done
L="$L mango frucht scheibe wuerfel bohne1 bohne2 beere2 stueck1 stueck2 nuss kern1 kern2 nussschale mandel2 pist1 pist2 pist3"
echo $L | tr ' ' '\n' | xargs -P3 -I{} sh -c '[ -f live/roh/{}_ao.png ] || bl/bin/python live/backen2.py {} > live/roh/{}.log 2>&1; grep -h -e "fertig" -e Error live/roh/{}.log'
