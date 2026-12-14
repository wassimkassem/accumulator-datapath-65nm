#!/bin/bash
# usage: ./runcell.sh <cell>   (run in ~/ps4)  builds layout, streams GDS, runs Calibre DRC + LVS, prints a summary
c=$1; cd ~/ps4
: "${TSMC65_INST_DIR:?set TSMC65_INST_DIR to the PDK install directory}"
LM=$(ls $TSMC65_INST_DIR/tsmcN65/*.layermap | head -1)
timeout 300 virtuoso -nograph -replay $c.il -log $c.log > /dev/null 2>&1
grep -a "\*Error\*\|\*WARNING\* (DB" $c.log | head -5
rm -f $c.gds; strmout -library core -topCell $c -view layout -strmFile $c.gds -layerMap $LM -logFile strm_$c.log > /dev/null 2>&1
rm -rf drc_$c lvs_$c; mkdir -p drc_$c lvs_$c; ln -sfn $(dirname $(readlink -f rules))/DFM lvs_$c/DFM
LC_ALL=C sed "1,5s/mux2/$c/" drc65/drc.rule > drc_$c/drc.rule
LC_ALL=C sed -e "s|\"../mux2.gds\"|\"../$c.gds\"|" -e "s|\"../mux2.cdl\"|\"../$c.cdl\"|" -e "s|\"mux2\"|\"$c\"|" lvs65/lvs.rule > lvs_$c/lvs.rule
(cd drc_$c && calibre -drc -hier -turbo 4 drc.rule > drc.log 2>&1)
(cd lvs_$c && calibre -lvs -hier -turbo 4 lvs.rule > lvs.log 2>&1)
{ echo "=== $c DRC"; python3 sum65.py drc_$c/drc.db 2>&1 | tail -60
  echo "=== $c LVS: $(grep -m1 -o 'INCORRECT\|CORRECT\|NOT COMPARED' lvs_$c/lvs.rep 2>/dev/null)"; } > res_$c.txt
tar czf res_$c.tgz res_$c.txt $c.gds lvs_$c/lvs.rep $c.log 2>/dev/null; cat res_$c.txt
