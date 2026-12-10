import numpy as np, matplotlib.pyplot as plt, fitz, glob, csv
from pathlib import Path
from scipy.constants import e, m_e, epsilon_0, k, atomic_mass
plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.22,'figure.dpi':160})
up=np.array([[.50,263.9],[1,258.2],[1.46,259.2],[2.05,261.1],[2.49,262.4],[3.15,264.3],[3.57,265.2],[3.99,265.8],[4.49,266.3],[4.84,266.7]])
down=np.array([[4.89,266.6],[4.51,266.3],[3.79,265.5],[3.52,265.1],[2.90,263.8],[2.25,261.9],[1.83,260.6],[1.18,258.7],[.72,259.8]])
data={
5:([25,22.1,19,16.1,13,10.2,8,6,4.1,2,.1],[31.4,30.5,29.2,28.1,26.8,25.6,24.4,22.6,19.1,11.8,2.6],[25,22.2,19.1,16.1,13,10,8.1,6,4.1,2,.6],[23.2,21.4,20.6,19.7,18.8,17.7,16.8,15.5,12.9,7.1,1.4]),
3:([25,22,19,16,13,10,8.1,6,4,2.1,.7],[20.5,19.9,19.2,18.4,17.5,16.6,15.9,14.6,11.9,7.7,3.4],[25,22.1,19,16.1,13.1,10,8,6.1,4,1.9,.7],[13.9,13.5,12.9,12.4,11.8,11.1,10.5,9.6,7.6,4,.8]),
1.5:([25,22.1,19,16,12.9,10,7.9,6.2,4,2.1,.3],[12,11.6,11.2,10.7,10.2,9.6,8.9,8.1,6.3,3.8,1.1],[25,22,19.1,16.1,12.9,10,8.1,6.1,4,1.9,.8],[8.8,8.4,8.1,7.8,7.3,6.8,6.4,5.7,4.4,2.1,.6])}
S=np.pi*.0002*.0052; mi=22*atomic_mass; Ti=300; P=2*133.322; n0=P/(k*Ti)
def analyze(x,y,outer=5,inner=4):
 a,b=np.polyfit(x[:outer],y[:outer],1); c,d=np.polyfit(x[-outer:],y[-outer:],1)
 idx=np.argsort(abs(x))[:inner]; g,h=np.polyfit(x[idx],y[idx],1)
 u0=((b+d)/2-h)/(g-(a+c)/2); i0=g*u0+h; sat=(c*u0+d-a*u0-b)/2
 T=sat/(2*g); n=sat*1e-6/(.4*e*S*np.sqrt(2*e*T/mi)); w=np.sqrt(n*e**2/(epsilon_0*m_e)); de=np.sqrt(epsilon_0*e*T/(n*e**2)); di=np.sqrt(epsilon_0*k*Ti/(n*e**2)); D=1/np.sqrt(1/de**2+1/di**2); N=4*np.pi/3*n*D**3; alpha=n/n0
 return np.array([u0,i0,sat,g,T,n/1e6,w,de*1e3,D*1e3,N,alpha]),(a,b,c,d,g,h,idx)
def save(name):
 plt.tight_layout(); plt.savefig(name+'.pdf',bbox_inches='tight'); plt.close()
plt.figure(figsize=(7,3.6));
for arr,l in [(up,'Нарастание тока'),(down,'Убывание тока')]:plt.plot(arr[:,1],arr[:,0],'+-',label=l,markersize=7,linewidth=.9)
plt.xlabel('$U_р$, В');plt.ylabel('$I_р$, мА');plt.legend();save('discharge')
res={}; unc={}; raw={}
for ir,(upv,upi,dnv,dni) in sorted(data.items()):
 x=np.r_[-np.array(dnv),np.array(upv)[::-1]];y=np.r_[-np.array(dni),np.array(upi)[::-1]]; r,pars=analyze(x,y);res[ir]=r;raw[ir]=(x,y,pars)
 # uncertainty from fit interval choices, not metrological total
 variants=np.array([analyze(x,y,o,i)[0] for o in (4,5,6) for i in (4,6)])
 unc[ir]=np.max(abs(variants-r),axis=0)
 print(ir,r,unc[ir],pars)
 with open(f'probe_{ir:g}.csv','w') as f:csv.writer(f).writerows([['U_V','I_uA'],*zip(x,y)])
plt.figure(figsize=(7,4.2))
for ir,(x,y,p) in raw.items():
 u0,i0,*_=res[ir];plt.plot(x-u0,y-i0,'+-',label=f'$I_р={ir:g}$ мА',linewidth=.8,markersize=6)
plt.axhline(0,color='k',lw=.6);plt.axvline(0,color='k',lw=.6);plt.xlabel('$U_з-U_c$, В');plt.ylabel('$I_з-I_c$, мкА');plt.legend();save('family')
for ir,(x,y,p) in raw.items():
 u0,i0,sat,g,*_=res[ir];a,b,c,d,g,h,idx=p
 plt.figure(figsize=(7,3.5));plt.plot(x-u0,y-i0,'+',label='Эксперимент',markersize=7)
 xx=np.linspace(x.min(),u0,100);plt.plot(xx-u0,a*xx+b-i0,'--',color='tab:orange',label='Асимптоты (МНК)')
 xx=np.linspace(u0,x.max(),100);plt.plot(xx-u0,c*xx+d-i0,'--',color='tab:orange')
 xx=np.linspace(-4,4,100);plt.plot(xx,g*xx,color='tab:green',label=f'G = ({g:.2f} ± {unc[ir][3]:.2f}) мкА/В')
 plt.errorbar([0,0],[-sat,sat],yerr=[unc[ir][2]]*2,fmt='o',color='tab:red',markersize=4,capsize=3,label='Пересечения с осью ординат')
 for sign,offset,ha in [(1,(32,-13),'left'),(-1,(9,-12),'left')]:
  plt.annotate(f'{sign*sat:+.2f} ± {unc[ir][2]:.2f} мкА'.replace('.',','),xy=(0,sign*sat),xytext=offset,textcoords='offset points',ha=ha,va='center',color='tab:red',fontsize=9,arrowprops=dict(arrowstyle='-',color='tab:red',lw=.7))
 plt.axhline(0,color='k',lw=.5);plt.axvline(0,color='k',lw=.5);plt.xlabel("$U'$, В");plt.ylabel("$I'$, мкА");plt.title(f'$I_р={ir:g}$ мА');plt.legend(fontsize=8,loc='upper left');save(f'fit{ir:g}')
for name,j,label in [('temperature',4,'$k_Б T_e$, эВ'),('density',5,'$n_e$, $10^9$ см$^{-3}$')]:
 plt.figure(figsize=(7,3.4));xx=list(res);scale=1e9 if j==5 else 1;plt.errorbar(xx,[res[i][j]/scale for i in xx],yerr=[unc[i][j]/scale for i in xx],fmt='+-',capsize=3,label='Эксперимент; разброс по интервалам МНК');plt.xlabel('$I_р$, мА');plt.ylabel(label);plt.legend(fontsize=8);save(name)
p=fitz.open(glob.glob('/mnt/data/Лабораторный*.pdf')[0])[268] if False else None
with fitz.open(glob.glob('/mnt/data/Лабораторный*.pdf')[0]) as doc:
 p=doc[268];p.get_pixmap(matrix=fitz.Matrix(4,4),clip=fitz.Rect(45,325,380,491)).save('scheme.png')
np.savez('results.npz',**{f'r{i}':v for i,v in res.items()},**{f'u{i}':v for i,v in unc.items()})
for arr in (up,down): print('R',np.diff(arr[:,1])/np.diff(arr[:,0]))
