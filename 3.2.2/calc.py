import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
C=np.array([24.8,33.2,47.6,57.5,68,81.6,102.8]); f=np.array([31.4,27.3,22.9,20.8,19.2,17.4,15.6]); U=np.array([12.19,10.92,9.53,8.84,8.,7.29,6.97]); E=.52
w=2*np.pi*f*1e3; L=1/(w*w*C*1e-9)*1e6; Q=U/E; rho=1/(w*C*1e-9); R=rho/Q; Rs=.001*rho; I=U/rho*1000
print(np.column_stack([C,f,U,L,Q,rho,R,Rs,I]));print('mean sd',L.mean(),L.std(ddof=1),R.mean(),R.std(ddof=1),'Rs/R',Rs/R)
a1f=np.array([30.70,30.79,30.88,30.97,31.06,31.15,31.24,31.33,31.42,31.51,31.60,31.69,31.78,31.87,31.96,32.05,32.10]); a1u=np.array([7.98,8.61,9.29,10.00,10.69,11.32,11.79,12.09,12.16,12.02,11.69,11.23,10.72,10.16,9.60,9.04,8.77]); a5f=np.arange(184,200)/10; a5u=np.array([4.91,5.33,5.81,6.33,6.85,7.37,7.77,8.03,8.09,7.93,7.63,7.22,6.75,6.28,5.82,5.4]); p1f=np.arange(296,327,2)/10; p1u=np.array([3.89,4.29,4.7,5.48,6.28,7.34,8.65,10.19,11.56,12.14,11.68,10.6,9.37,8.22,7.27,6.41]); p1x=np.array([.2,.3,.35,.4,.45,.6,.8,1,1.2,1.5,1.8,2,2.2,2.3,2.6,2.5]); p1x0=np.array([3.2,3.3,3.3,3.2,3.25,3.2,3.2,3.2,3.15,3.1,3,3,3.1,3,3,3]); p5f=np.arange(176,207,2)/10; p5u=np.array([2.84,3.18,3.6,4.14,4.85,5.84,6.92,7.85,8.14,7.71,6.82,5.87,5.04,4.3,3.76,3.32]); p5x=np.array([.3,.3,.4,.45,.5,.6,.8,1,1.2,1.4,1.7,1.8,1.9,2,2,2.1]); p5x0=np.array([2.8,2.7,2.7,2.7,2.6,2.6,2.6,2.6,2.5,2.5,2.5,2.5,2.4,2.4,2.3,2.2]);
# supplement C1 right side with measured amplitude from phase series
fa1=np.r_[a1f,32.2,32.4]; ua1=np.r_[a1u,8.22,7.27];
def cross(f,y,h):
 return [f[i]+(h-y[i])*(f[i+1]-f[i])/(y[i+1]-y[i]) for i in range(len(f)-1) if (y[i]-h)*(y[i+1]-h)<=0 and y[i]!=y[i+1]]
for j,ff,uu in [(0,fa1,ua1),(4,a5f,a5u)]:
 h=U[j]/np.sqrt(2); cr=cross(ff,uu,h); q=f[j]/np.diff(cr)[0]; print('A',j,h,cr,q)
 # normalized ratio uncertainty conservative 3% each, independent extremes; use crossing envelope from measured phase data if outside range
 # include C1 left supplementary 30.6, C5 left 18.2 and right 20.0 for upper/lower bounds
 if j==0: ff2=np.r_[30.6,ff]; uu2=np.r_[7.34,uu]
 else: ff2=np.r_[18.2,ff,20.0]; uu2=np.r_[4.14,uu,5.04]
 for k in [.97/1.03,1.03/.97]:
  cr2=cross(ff2,uu2,h*k); print(' bound',cr2, f[j]/np.diff(cr2)[0])
for j,ff,xx,xx0 in [(0,p1f,p1x,p1x0),(4,p5f,p5x,p5x0)]:
 y=xx/xx0; dy=.05/xx0*(1+y) # worst-case from reading precision
 cr=[cross(ff,y,h)[0] for h in [.25,.75]]; q=f[j]/np.diff(cr)[0]; print('P',j,cr,q)
 # point envelopes + frequency record resolution (.05 for f0, .05 for phase frequency)
 bounds=[[cross(ff,y+dy,h)[0],cross(ff,y-dy,h)[0]] for h in [.25,.75]]; print(' bounds',bounds, f[j]/(bounds[1][1]-bounds[0][0]),f[j]/(bounds[1][0]-bounds[0][1]))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.grid':True,'grid.alpha':.28,'figure.figsize':(7.5,4.3),'axes.axisbelow':True})
from matplotlib.ticker import AutoMinorLocator

def start(xl,yl):
 fig,ax=plt.subplots(); ax.set_xlabel(xl); ax.set_ylabel(yl); ax.minorticks_on(); ax.grid(which='minor',alpha=.12); return fig,ax

def save(fig,name):
 fig.tight_layout(); fig.savefig(name+'.pdf',bbox_inches='tight'); plt.close(fig)
fig,ax=start(r'$\nu$, кГц',r'$U_C$, В')
for ff,uu,label,col in [(a1f,a1u,r'$C_1=24{,}8$ нФ','tab:blue'),(a5f,a5u,r'$C_5=68{,}0$ нФ','tab:red')]: ax.errorbar(ff,uu,yerr=.03*uu,fmt='o-',ms=3,lw=.9,capsize=2,label=label,color=col)
ax.plot([32.2,32.4],[8.22,7.27],'o--',mfc='white',color='tab:blue',ms=4,label='Доп. точки $C_1$'); ax.legend(); save(fig,'afc')
fig,ax=start(r'$\nu/\nu_0$',r'$U_C(\nu)/U_C(\nu_0)$')
for j,ff,uu,col,label in [(0,fa1,ua1,'tab:blue','$C_1$'),(4,a5f,a5u,'tab:red','$C_5$')]:
 yy=uu/U[j]; ax.errorbar(ff/f[j],yy,yerr=(1.03/.97-1)*yy,fmt='o-',ms=3,lw=.9,capsize=2,label=label,color=col); cr=cross(ff,uu,U[j]/np.sqrt(2)); ax.plot(np.array(cr)/f[j],[1/np.sqrt(2)]*2,'s',ms=5,color=col)
ax.axhline(1/np.sqrt(2),ls='--',color='black',lw=.8,label='Уровень 0,707');ax.legend();save(fig,'norm')
fig,ax=start(r'$\nu/\nu_0$',r'$\psi_C/\pi$')
for j,ff,xx,xx0,col,label in [(0,p1f,p1x,p1x0,'tab:blue','$C_1$'),(4,p5f,p5x,p5x0,'tab:red','$C_5$')]:
 y=xx/xx0; dy=.05/xx0*(1+y);ax.errorbar(ff/f[j],y,yerr=dy,fmt='o-',ms=3,lw=.9,capsize=2,color=col,label=label); cr=[cross(ff,y,h)[0] for h in [.25,.75]];ax.plot(np.array(cr)/f[j],[.25,.75],'s',color=col,ms=5)
for h in [.25,.5,.75]:ax.axhline(h,ls='--',lw=.7,color='gray')
ax.legend();save(fig,'phase')
fig,ax=start(r'$\nu_0$, кГц',r'$R_L+R+R_S=R_\Sigma$, Ом');ax.errorbar(f,R,yerr=R*.061,fmt='o',capsize=3,color='tab:blue'); ax.axhline(R.mean(),ls='--',color='black',label=r'$\langle R_\Sigma\rangle$');ax.set(xlim=(.6*f[-1],33),ylim=(0,10));ax.legend();save(fig,'resist')
fig,ax=plt.subplots(figsize=(6,5));ax.grid(alpha=.22);j=6; e=E; u=U[j];
# use total active component on x axis, reactive equal opposites; not individual active resistances
for dx,dy,col,label,tx,ty in [(e,0,'black',r'$\mathcal{E}$',e+.05,.2),(0,u,'tab:blue',r'$U_{L,\mathrm{реакт}}$',.15,u*.85),(0,-u,'tab:red',r'$U_{C,\mathrm{реакт}}$',.15,-u*.88)]:
 ax.annotate('',xy=(dx,dy),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':2,'color':col});ax.text(tx,ty,label,color=col,fontsize=12)
ax.annotate('',xy=(e*2.7,0),xytext=(e*1.1,0),arrowprops={'arrowstyle':'->','lw':1.4,'color':'tab:green'});ax.text(e*2.8,.2,r'$I$ (направление)',color='tab:green');ax.axhline(0,color='gray',lw=.6);ax.axvline(0,color='gray',lw=.6);ax.set(xlim=(-1,3),ylim=(-8,8),xlabel='Активная составляющая, В',ylabel='Реактивная составляющая, В');save(fig,'vector')
