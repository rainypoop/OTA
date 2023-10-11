import numpy as np, json, glob, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B,O,A='#257de0','#f47230','#00b894'; TX,T2,GR='#191919','#666666','#e6e6e6'
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':TX,'xtick.color':T2,'ytick.color':T2,
  'axes.grid':True,'grid.color':GR,'grid.linewidth':0.8,'axes.spines.top':False,'axes.spines.right':False,'lines.linewidth':2,'figure.dpi':150})
R=json.load(open('results.json')); tt=R['tt']
# Bode with corner envelope
files=[f for f in glob.glob('data/*_ac.txt')]
d0=np.loadtxt('data/tt_ac.txt'); f=d0[:,0]
mags=[];phs=[]
for fn in files:
    d=np.loadtxt(fn); mags.append(d[:,1]); phs.append(np.degrees(d[:,3]))
mags=np.array(mags); phs=np.array(phs)
fig,(a1,a2)=plt.subplots(2,1,figsize=(7,5.6),sharex=True)
a1.fill_between(f,mags.min(0),mags.max(0),color='#b6d5f8',lw=0,label='All 45 PVT corners')
a1.semilogx(f,d0[:,1],color=B,label='Typical (tt, 27 °C, 1.8 V)')
a1.axhline(0,color=T2,lw=1); a1.set_ylabel('Gain (dB)')
a1.annotate(f"DC gain {tt['gain_dB']:.1f} dB",(2,tt['gain_dB']),xytext=(2,tt['gain_dB']-25),color=TX,fontsize=9)
a1.annotate(f"UGB {tt['ugb_MHz']:.1f} MHz",(tt['ugb_MHz']*1e6,0),xytext=(3e5,-35),color=TX,fontsize=9,arrowprops=dict(arrowstyle='-',color=T2))
a1.legend(frameon=False,loc='upper right',fontsize=9); a1.set_title('Open-loop frequency response, CL = 2 pF',loc='left',color=TX)
a2.fill_between(f,phs.min(0),phs.max(0),color='#b6d5f8',lw=0)
a2.semilogx(f,np.degrees(d0[:,3]),color=B); a2.axhline(-180,color=T2,lw=1)
a2.annotate(f"Phase margin {tt['pm_deg']:.1f}°",(tt['ugb_MHz']*1e6,tt['pm_deg']-180),xytext=(2e4,-150),color=TX,fontsize=9,arrowprops=dict(arrowstyle='-',color=T2))
a2.set_ylabel('Phase (°)'); a2.set_xlabel('Frequency (Hz)'); a2.set_ylim(-270,10); a2.set_xlim(1,1e9)
fig.tight_layout(); fig.savefig('plots/bode.png'); plt.close()
# Step response
fig,ax=plt.subplots(figsize=(7,3.8))
for fn,c,lab in [('data/tt_tran.txt',B,'tt, 27 °C, 1.8 V'),('data/ss_125_1.62_tran.txt',O,'ss, 125 °C, 1.62 V'),('data/ff_-40_1.98_tran.txt',A,'ff, −40 °C, 1.98 V')]:
    d=np.loadtxt(fn); ax.plot(d[:,0]*1e6,d[:,1],color=c,label=lab)
d=np.loadtxt('data/tt_tran.txt'); ax.plot(d[:,0]*1e6,d[:,3],color=T2,lw=1,ls='--',label='Input')
ax.set_xlim(0.15,0.4); ax.set_ylim(0.78,1.02)
ax.set_xlabel('Time (µs)'); ax.set_ylabel('Output (V)'); ax.legend(frameon=False,fontsize=9,loc='lower right')
ax.set_title(f"Unity-gain follower, 0.8→1.0 V step: SR ≈ {tt['sr_rise_Vus']:.1f} V/µs, 1% settling {tt['settle1pct_ns']:.0f} ns (rising edge)",loc='left',color=TX,fontsize=10)
fig.tight_layout(); fig.savefig('plots/step.png'); plt.close()
# ICMR
d=np.loadtxt('data/icmr.txt'); fig,ax=plt.subplots(figsize=(6,3.4))
ax.plot(d[:,0],d[:,1],color=B); lo,hi=tt['icmr_V']; ax.axvspan(lo,hi,color='#cce3fd',lw=0,zorder=0)
ax.text((lo+hi)/2,20,f'ICMR {lo:.2f} to {hi:.2f} V\n(gain within 6 dB of peak)',ha='center',color=TX,fontsize=9)
ax.set_xlabel('Input common-mode voltage (V)'); ax.set_ylabel('DC gain (dB)'); ax.set_title('Gain vs input common mode (tt, 27 °C, 1.8 V)',loc='left',color=TX,fontsize=10)
fig.tight_layout(); fig.savefig('plots/icmr.png'); plt.close()
# Noise
d=np.loadtxt('data/noise.txt'); fig,ax=plt.subplots(figsize=(6,3.4))
ax.loglog(d[:,0],d[:,1]*1e9,color=B); ax.set_xlabel('Frequency (Hz)'); ax.set_ylabel('nV/√Hz')
ax.set_title('Input-referred noise (tt, 27 °C)',loc='left',color=TX,fontsize=10); ax.set_xlim(1,1e8)
fig.tight_layout(); fig.savefig('plots/noise.png'); plt.close()
print('ok')
