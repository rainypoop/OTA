# gm/ID characterization of SKY130 nfet_01v8 / pfet_01v8 (W=10um, |VDS|=0.9V)
import subprocess, numpy as np, os, sys
os.chdir(sys.argv[1] if len(sys.argv)>1 else '.')
def sweep(typ, L, vds=0.9):
    if typ=='n':
        dev=f"X1 d g 0 0 sky130_fd_pr__nfet_01v8 W=10 L={L}"; src="Vd d 0 {vds}\nVg g 0 0"
    else:
        dev=f"X1 d g 0 0 sky130_fd_pr__pfet_01v8 W=10 L={L}"; src="Vd d 0 -{vds}\nVg g 0 0"
    sgn = 1 if typ=='n' else -1
    cir=f"""char
.include models_tt.spice
{src.format(vds=vds)}
{dev}
.control
dc Vg 0 {sgn*1.8} {sgn*0.005}
wrdata /tmp/ch.txt {'-' if typ=='n' else ''}i(Vd)
.endc
.end
"""
    open('/tmp/ch.cir','w').write(cir)
    subprocess.run(['ngspice','-b','/tmp/ch.cir'],capture_output=True)
    d=np.loadtxt('/tmp/ch.txt'); vg=np.abs(d[:,0]); i=np.abs(d[:,1])
    return vg,i
def gds_at(typ,L,vgs):
    # gds by finite diff in VDS
    out=[]
    for vds in (0.85,0.95):
        sgn=1 if typ=='n' else -1
        name='nfet' if typ=='n' else 'pfet'
        cir=f"""g
.include models_tt.spice
Vd d 0 {sgn*vds}
Vg g 0 {sgn*vgs}
X1 d g 0 0 sky130_fd_pr__{name}_01v8 W=10 L={L}
.control
op
print i(Vd)
.endc
.end
"""
        open('/tmp/g.cir','w').write(cir)
        r=subprocess.run(['ngspice','-b','/tmp/g.cir'],capture_output=True,text=True).stdout
        v=[float(l.split('=')[1]) for l in r.splitlines() if 'i(vd)' in l.lower()][0]
        out.append(abs(v))
    return (out[1]-out[0])/0.1
for typ in 'np':
    for L in (0.5,1,2):
        vg,i=sweep(typ,L); gm=np.gradient(i,vg); gmid=gm/np.maximum(i,1e-15)
        print(f"\n{typ}fet L={L}um")
        for target in (8,10,12,15,18):
            k=np.where((gmid<=target)&(i>1e-9))[0]
            k=[x for x in k if vg[x]>0.2][0]
            g=gds_at(typ,L,vg[k])
            print(f" gm/ID={target:>2}: VGS={vg[k]:.3f} ID/W={i[k]/10*1e6:7.3f} uA/um  gm/gds={gm[k]/g:6.1f}")
