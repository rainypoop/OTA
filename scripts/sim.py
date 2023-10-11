"""Full characterization of the two-stage OTA (ota.sp) with SKY130 models in ngspice."""
import subprocess, re, os, itertools, json, numpy as np
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(D); os.makedirs('data',exist_ok=True)
IB='8u'
def ng(cir, name):
    fn=f'/tmp/{name}.cir'; open(fn,'w').write(cir)
    return subprocess.run(['ngspice','-b',fn],capture_output=True,text=True).stdout
def val(out,k):
    m=re.search(rf'^\s*{k}\s*=\s*([-\d.eE+]+)',out,re.M|re.I); return float(m.group(1)) if m else float('nan')
def hdr(c,t,v): return f".include models_{c}.spice\n.include ota.sp\n.temp {t}\nVdd vdd 0 {v}\nIb vdd ib {IB}\n"

def openloop(c='tt',t=27,v=1.8,tag=None):
    tag=tag or f"{c}_{t}_{v}"
    wr=f"wrdata data/{tag}_ac.txt vdb(out) cph(out)"
    o=ng(hdr(c,t,v)+f"""Vcm cm 0 0.9
Vin inp cm dc 0 ac 1
X1 inp fb out vdd 0 ib ota
Lfb out fb 1G
Cfb fb 0 1
CL out 0 2p
.control
op
let ptot=-i(Vdd)*{v}
print ptot
let vos=v(out)-0.9
print vos
ac dec 100 1 1G
meas ac a0 find vdb(out) at=1
meas ac ugb when vdb(out)=0
meas ac ph find vp(out) when vdb(out)=0
let pm=180+ph*180/pi
print pm
meas ac f180 when vp(out)=-3.14159265
meas ac gm_db find vdb(out) at=f180
{wr}
.endc
.end""",f'ol{c}{t}{v}')
    d=np.loadtxt(f'data/{tag}_ac.txt'); f,mag,ph=d[:,0],d[:,1],np.degrees(d[:,3])
    k=np.where(ph<=-180)[0]; gmarg=-np.interp(-180,ph[::-1],mag[::-1]) if len(k) else float('inf')
    return dict(power_uW=val(o,'ptot')*1e6, offset_mV=val(o,'vos')*1e3, gain_dB=val(o,'a0'),
                ugb_MHz=val(o,'ugb')/1e6, pm_deg=val(o,'pm'), gainmargin_dB=gmarg)

def follower(c='tt',t=27,v=1.8,tag='x',lo=0.8,hi=1.0):
    ng(hdr(c,t,v)+f"""Vs inf 0 pulse({lo} {hi} 200n 1n 1n 1.5u 3u)
X2 inf out out vdd 0 ib ota
CL out 0 2p
.control
tran 0.2n 3.2u
wrdata data/{tag}_tran.txt v(out) v(inf)
.endc
.end""",f'tr{tag}')
    d=np.loadtxt(f'data/{tag}_tran.txt'); tt_,y=d[:,0],d[:,1]; st=hi-lo
    def edge(t0,t1,a,b):
        m=(tt_>=t0)&(tt_<t1); T,Y=tt_[m],y[m]
        l1=a+0.1*(b-a); l2=a+0.9*(b-a)
        cross=lambda L: T[np.where((Y-L)*np.sign(b-a)>=0)[0][0]]
        sr=abs(0.8*(b-a))/(cross(l2)-cross(l1))
        bad=np.where(np.abs(Y-b)>0.01*st)[0]   # 1% settling
        ts=T[bad[-1]]-t0 if len(bad) else 0
        return sr/1e6, ts*1e9
    sr_r,ts_r=edge(200e-9,1.7e-6,lo,hi); sr_f,ts_f=edge(1.7e-6,3.2e-6,hi,lo)
    return dict(sr_rise_Vus=sr_r, sr_fall_Vus=sr_f, settle1pct_ns=max(ts_r,ts_f))

def extras():
    r={}
    # CMRR and PSRR (DC, 1 kHz) via unity feedback trick
    for kind in ('cm','ps'):
        src_cm = "ac 1" if kind=='cm' else ""
        src_ps = "ac 1" if kind=='ps' else ""
        o=ng(f""".include models_tt.spice
.include ota.sp
Vdd vdd 0 dc 1.8 {src_ps}
Ib vdd ib {IB}
Vcm inp 0 dc 0.9 {src_cm}
X1 inp fb out vdd 0 ib ota
Lfb out fb 1G
Cfb fb {'inp' if kind=='cm' else '0'} 1
CL out 0 2p
.control
ac dec 10 1 1meg
meas ac acm find vdb(out) at=10
.endc
.end""",'x'+kind)
        r[kind]=val(o,'acm')
    # Note: with DC feedback open at AC, out = Acm*vcm (cm) or Aps*vdd (ps); compare to diff gain
    a0=openloop()['gain_dB']
    r=dict(cmrr_dB=a0-r['cm'], psrr_dB=a0-r['ps'])
    # input-referred noise
    o=ng(""".include models_tt.spice
.include ota.sp
Vdd vdd 0 1.8
Ib vdd ib """+IB+"""
Vcm cm 0 0.9
Vin inp cm dc 0 ac 1
X1 inp fb out vdd 0 ib ota
Lfb out fb 1G
Cfb fb 0 1
CL out 0 2p
.control
noise v(out) Vin dec 20 1 100meg
setplot noise1
wrdata data/noise.txt inoise_spectrum
.endc
.end""",'noise')
    d=np.loadtxt('data/noise.txt')
    r['noise_1kHz_nV']=float(np.interp(1e3,d[:,0],d[:,1]))*1e9; r['noise_100kHz_nV']=float(np.interp(1e5,d[:,0],d[:,1]))*1e9
    # ICMR: open-loop DC gain vs input common mode; range where gain is within 6 dB of its peak
    cms=np.round(np.arange(0.3,1.71,0.02),2); gs=[]
    for vc in cms:
        o=ng(f""".include models_tt.spice
.include ota.sp
Vdd vdd 0 1.8
Ib vdd ib {IB}
Vcm cm 0 {vc}
Vin inp cm dc 0 ac 1
X1 inp fb out vdd 0 ib ota
Lfb out fb 1G
Cfb fb 0 1
.control
ac lin 1 10 10
print vdb(out)
.endc
.end""",'icmr')
        gs.append(val(o,'vdb\\(out\\)'))
    gs=np.array(gs); np.savetxt('data/icmr.txt',np.c_[cms,gs]); ok=cms[gs>=np.nanmax(gs)-6]
    r['icmr_V']=(float(ok.min()),float(ok.max()))
    # output swing: open-loop DC sweep of input, where gain stays > 50% of max
    ng(""".include models_tt.spice
.include ota.sp
Vdd vdd 0 1.8
Ib vdd ib """+IB+"""
Vn inn 0 0.9
Vp inp 0 0.9
X1 inp inn out vdd 0 ib ota
RL out 0 1T
.control
dc Vp 0.898 0.902 0.000002
wrdata data/swing.txt v(out)
.endc
.end""",'swing')
    d=np.loadtxt('data/swing.txt'); g=np.gradient(d[:,1],d[:,0]); ok=d[g>0.5*g.max(),1]
    r['swing_V']=(round(ok.min(),2),round(ok.max(),2))
    return r

if __name__=='__main__':
    res={'tt':{**openloop(tag='tt'),**follower(tag='tt'),**extras()}}
    print(json.dumps(res['tt'],indent=1),flush=True)
    rows=[]
    for c,t,v in itertools.product(['tt','ss','ff','sf','fs'],[-40,27,125],[1.62,1.8,1.98]):
        r={'corner':c,'temp':t,'vdd':v,**openloop(c,t,v),**follower(c,t,v,tag=f'{c}_{t}_{v}')}
        rows.append(r); print(c,t,v,{k:round(x,1) for k,x in r.items() if isinstance(x,float) and k not in ('vdd',)},flush=True)
    res['corners']=rows
    json.dump(res,open('results.json','w'),indent=1,default=str)
