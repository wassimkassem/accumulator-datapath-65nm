#!/bin/bash
# usage: ./runsim.sh   (in ~/ps4)  C-only extraction of the core (with probe labels) + Spectre runs on the extracted netlist
cd ~/ps4; SP=/tools/cadence/SPECTRE/bin/spectre
RD=$(dirname $(dirname $(dirname $(readlink -f rules))))/rcx_online/1p9m_6X1Z1U
rm -rf pex_probe; mkdir -p pex_probe; ln -sfn $RD/DFM pex_probe/DFM; ln -sfn $RD/rules pex_probe/rules
LC_ALL=C sed -e 's|"lvs_top.gds"|"../core_probe.gds"|' -e 's|"lvs_top.cdl"|"../core.cdl"|' -e 's|"lvs_top"|"core"|' $RD/calibre.rcx > pex_probe/pex.rule
echo "[1] extraction (about 1 min)"
( cd pex_probe && calibre -xrc -phdb -turbo 4 pex.rule > phdb.log 2>&1; calibre -xrc -pdb -c -turbo 4 pex.rule > pdb.log 2>&1; calibre -xrc -fmt -c pex.rule > fmt.log 2>&1 )
cd sim; { echo "=== extraction"; python3 conv.py ../pex_probe/net.dist core_pex.scs; grep -c "" ../pex_probe/net.dist
  M=$SPECTRE_MODEL65; echo "model sections: $(grep -a -o '^ *section [a-z_0-9]*' $M | tr -s ' \n' ' ' | cut -c1-300)"; echo "sram models: $(grep -a -c 'nchpd_sr' $M)"; } > ../res_sim.txt 2>&1
cat ../res_sim.txt
run() { python3 tb.py $2 $1; rm -rf $1.raw; s=$SECONDS; $SP $1.scs +aps +mt=4 -format psfascii -raw $1.raw > $1.log 2>&1; echo "    $1 (T=$2 ns): $((SECONDS-s)) s, $(grep -a -c 'Error' $1.log) error lines"; }
echo "[2] functional run at 4 ns period (time unknown, likely 2 to 10 min; do not Ctrl-C)"; run f4 4
if ! ls f4.raw/tran.tran* > /dev/null 2>&1; then { echo "=== f4 FAILED"; grep -a -i -m25 "error\|fatal" f4.log; tail -15 f4.log; } >> ../res_sim.txt; else
  python3 post.py f4 4 f4.csv >> ../res_sim.txt 2>&1; grep -a "===" ../res_sim.txt | tail -1
  echo "[3] at-speed runs"; best=""
  for T in 2.0 1.5 1.2 1.0 0.9 0.8 0.7 0.6; do n=t$(echo $T | tr -d .); run $n $T; python3 post.py $n $T $n.csv > $n.res 2>&1; cat $n.res >> ../res_sim.txt; head -1 $n.res
    if grep -q "PASS" $n.res; then best=$n; fi; done
  echo "fastest passing run: $best" >> ../res_sim.txt
fi
cd ..; grep -a -i -m6 "warning.*\(nch\|model\)\|error" sim/f4.log >> res_sim.txt
tar czf res_sim.tgz res_sim.txt sim/f4.csv sim/${best:-f4}.csv sim/f4.log pex_probe/net.dist pex_probe/net.dist.CORE.pxi 2>/dev/null
echo "ALL DONE -> ~/ps4/res_sim.tgz"
