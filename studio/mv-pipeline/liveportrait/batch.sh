#!/usr/bin/env bash
# Animate each keyframe with a driving clip. ~3-5 min per shot on 4 CPUs.
# Usage: LP_ROOT=/tmp/lp MV_DIR=/tmp/mv bash batch.sh > batch.log
LP_ROOT=${LP_ROOT:-/tmp/lp}; MV_DIR=${MV_DIR:-/tmp/mv}; PY=${PY:-/opt/studio-venv/bin/python}
cd "$LP_ROOT/LivePortrait"; KF=$MV_DIR/kf; D=$LP_ROOT/drv; mkdir -p anim; export LP_STRENGTH=${LP_STRENGTH:-1}
run(){ echo "START $1 $2 $(date +%T)"; "$PY" inference.py -s $KF/$1.png -d $D/$2.mp4 -o anim $3 >anim/$1.log 2>&1 && echo "OK $1 $(date +%T)" || echo "FAIL $1 $(tail -2 anim/$1.log | tr '\n' ' ')"; }
# key  driver  (lip-zero off = keep the driver's mouth: open-mouth / tongue shots)
run m04 d14 --no-flag-lip-zero
run m01 d14
run m06 d16
run m03 d0 --no-flag-lip-zero
run m05 d19
run m09 d15
run m07 d9
run m02 d19
run m08 d16
echo ALLDONE

# Softer pass for non-punchline shots (render.py uses anim_soft/ unless a shot is marked 'strong'):
#   sed 's/-o anim/-o anim_soft/; s#mkdir -p anim#mkdir -p anim_soft#' batch.sh | LP_STRENGTH=0.5 bash
