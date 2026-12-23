# bash nacht.sh <pose> <out> <width> <minutes>: final frames, four workers, resumes where it stopped, ends itself after <minutes>
export FEIN=1; mkdir -p $2; for k in 0 1 2 3; do timeout ${4}m ../bl/bin/python film_blocking.py $1 $2 $3 ${SPP:-60} $k 4 > nacht_$2_$k.log 2>&1 & done; wait; echo "$(ls $2/*.png | wc -l) frames in $2"; grep -h -A6 Traceback nacht_$2_*.log; true
