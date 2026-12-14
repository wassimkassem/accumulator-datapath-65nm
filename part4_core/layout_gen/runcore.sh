#!/bin/bash
# usage: ./runcore.sh   (in ~/ps4)  Calibre DRC + LVS on core.gds / core.cdl
c=core; cd ~/ps4
: "${TSMC65_INST_DIR:?set TSMC65_INST_DIR to the PDK install directory}"
rm -rf drc_$c lvs_$c; mkdir -p drc_$c lvs_$c; ln -sfn $(dirname $(readlink -f rules))/DFM lvs_$c/DFM
LC_ALL=C sed "1,5s/mux2/$c/" drc65/drc.rule > drc_$c/drc.rule
LC_ALL=C sed -e "s|\"../mux2.gds\"|\"../$c.gds\"|" -e "s|\"../mux2.cdl\"|\"../$c.cdl\"|" -e "s|\"mux2\"|\"$c\"|" lvs65/lvs.rule > lvs_$c/lvs.rule
echo "[1/2] DRC running (about 2 to 4 min, do not Ctrl-C)"; (cd drc_$c && calibre -drc -hier -turbo 4 drc.rule > drc.log 2>&1)
echo "[2/2] LVS running (about 1 to 2 min)";               (cd lvs_$c && calibre -lvs -hier -turbo 4 lvs.rule > lvs.log 2>&1)
{ echo "=== $c DRC"; python3 sum65.py drc_$c/drc.db 2>&1 | tail -80
  echo "=== $c LVS: $(grep -m1 -o 'INCORRECT\|CORRECT\|NOT COMPARED' lvs_$c/lvs.rep 2>/dev/null)"
  grep -m12 -i "error\|warning" lvs_$c/lvs.log | head -12
  echo "=== rcx"; R=$(dirname $(dirname $(dirname $(readlink -f rules))))/rcx_online; ls $R | head; ls $R/* | head -40; } > res_$c.txt 2>&1
tar czf res_$c.tgz res_$c.txt lvs_$c/lvs.rep lvs_$c/lvs.rep.ext drc_$c/drc.rep drc_$c/drc.db 2>/dev/null; cat res_$c.txt | head -70
echo "DONE"
# ---- C-only parasitic extraction (Calibre xRC), first attempt + deck info
RD=$(dirname $(dirname $(dirname $(readlink -f rules))))/rcx_online/1p9m_6X1Z1U
rm -rf pex_$c; mkdir -p pex_$c; ln -sfn $RD/DFM pex_$c/DFM
{ cat <<EOT
LAYOUT PATH "../$c.gds"
LAYOUT PRIMARY "$c"
LAYOUT SYSTEM GDSII
SOURCE PATH "../$c.cdl"
SOURCE PRIMARY "$c"
SOURCE SYSTEM SPICE
MASK SVDB DIRECTORY "svdb" QUERY XRC
LVS REPORT "lvs.rep"
PEX NETLIST "$c.pex.scs" SPECTRE 1 SOURCENAMES
EOT
LC_ALL=C grep -v -i '^[[:space:]]*\(LAYOUT[[:space:]]\+\(PATH\|PRIMARY\|SYSTEM\)\|SOURCE[[:space:]]\+\(PATH\|PRIMARY\|SYSTEM\)\|LVS[[:space:]]\+REPORT[[:space:]]\+"\|MASK[[:space:]]\+SVDB\|PEX[[:space:]]\+NETLIST\)' $RD/calibre.rcx; } > pex_$c/pex.rule
echo "[3/3] extraction attempt (about 3 to 8 min)"
( cd pex_$c && timeout 900 calibre -xrc -phdb -turbo 4 pex.rule > phdb.log 2>&1; timeout 900 calibre -xrc -pdb -c -turbo 4 pex.rule > pdb.log 2>&1; timeout 600 calibre -xrc -fmt -c pex.rule > fmt.log 2>&1 )
{ echo "=== PEX"; ls -la pex_$c | head -30
  for f in phdb pdb fmt; do echo "--- $f.log"; grep -a -i -m8 "error\|abort\|not found\|cannot" pex_$c/$f.log; tail -4 pex_$c/$f.log; done
  echo "--- netlist"; wc pex_$c/$c.pex.scs* 2>/dev/null; head -40 pex_$c/$c.pex.scs 2>/dev/null | cut -c1-200
  echo "--- deck directives"; ls $RD; LC_ALL=C grep -a -n -i '^[[:space:]]*\(#DEFINE\|//#DEFINE\|#IFDEF\|#IFNDEF\|LAYOUT \|SOURCE \|PEX \|MASK \|INCLUDE\|LVS REPORT\|LVS POWER\|LVS GROUND\)' $RD/calibre.rcx | head -90
  echo "--- README"; cat $RD/../1p6m_4X1Z0U/README 2>/dev/null | head -40
  echo "--- old pex files"; ls ~/ps4 ~/ps5 ~/ps7 2>/dev/null | grep -i "pex\|rcx\|xrc\|svdb" | head; } > res_pex.txt 2>&1
tar czf res_$c.tgz res_$c.txt res_pex.txt lvs_$c/lvs.rep drc_$c/drc.rep drc_$c/drc.db pex_$c/*.log pex_$c/$c.pex.scs* 2>/dev/null
echo "ALL DONE -> ~/ps4/res_core.tgz"
