* Two-stage Miller-compensated OTA, SKY130 1.8 V devices (sizes in um, .option scale=1u)
* Ports: inp inn out vdd vss ibias (ibias: 8 uA current sunk into this node)
.subckt ota inp inn out vdd vss ibias
.param Wi=6 Li=1 Wm=8 Lm=1 Wt=1.2 Lt=1 W6=74.7 L6=1 W7=5.6 L7=1 Cc=0.7p Rz=7k
* bias diode + tail
XM8 ibias ibias vss vss sky130_fd_pr__nfet_01v8 W={Wt} L={Lt}
XM5 tail  ibias vss vss sky130_fd_pr__nfet_01v8 W={Wt} L={Lt}
* input pair
XM1 n1 inn tail vss sky130_fd_pr__nfet_01v8 W={Wi} L={Li}
XM2 n2 inp tail vss sky130_fd_pr__nfet_01v8 W={Wi} L={Li}
* PMOS mirror load
XM3 n1 n1 vdd vdd sky130_fd_pr__pfet_01v8 W={Wm} L={Lm}
XM4 n2 n1 vdd vdd sky130_fd_pr__pfet_01v8 W={Wm} L={Lm}
* second stage
XM6 out n2 vdd vdd sky130_fd_pr__pfet_01v8 W={W6} L={L6}
XM7 out ibias vss vss sky130_fd_pr__nfet_01v8 W={W7} L={L7}
* compensation
Rz n2 nz {Rz}
Cc nz out {Cc}
.ends
