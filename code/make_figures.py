"""Figures 1-5 of the PM-15 manuscript, drawn from the saved Kaggle results only. Output: manuscript/figures/ (png 300 dpi + pdf).
Run: python code/make_figures.py"""
import os,numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=H+'/results/analysis/';F=H+'/manuscript/figures/'
INK,INK2,GRID='#1a1a1a','#5f5f5f','#e4e4e4';BL,OR,AQ='#257de0','#f47230','#00b894'
DET=['stat','ae','panns','clap'];NAME=dict(stat='STAT-kNN',ae='AE',panns='PANNs-kNN',clap='CLAP-kNN')
plt.rcParams.update({'font.family':'Arial','font.size':9,'axes.edgecolor':INK2,'axes.labelcolor':INK,'xtick.color':INK2,'ytick.color':INK2,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','pdf.fonttype':42,'legend.frameon':False})
def save(f,n): f.savefig(F+n+'.png',dpi=300,bbox_inches='tight');f.savefig(F+n+'.pdf',bbox_inches='tight');plt.close(f)
C=pd.read_csv(A+'curves_split.csv',dtype={'sec':str});P=C[C.role=='primary']

# Fig 1: design of one draw
f,a=plt.subplots(figsize=(7.1,3.5));a.set_xlim(-1,108);a.set_ylim(0,52);a.axis('off')
def box(x,y,w,h,t,fc='white',ec=INK2,c=INK,fs=8.3,b=False): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',fc=fc,ec=ec,lw=1));a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,color=c,fontweight='bold' if b else 'normal',linespacing=1.35)
def arr(p,q,c=INK2): a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',color=c,lw=1.1,shrinkA=0,shrinkB=0))
box(0,30,20,14,'990 normal\ntraining clips\n(source domain)','#f3f3f3');box(0,4,20,14,'Released\ntest clips\n(source domain)','#f3f3f3')
box(27,38,20,9,'First n clips of the\ndraw (n = 8 to 512)');box(27,24,20,9,'478 clips never\nused in this draw')
box(54,44,19,7,'n/2: fit detector');box(54,34.5,19,7,'n/2: set threshold');box(54,24,19,7,'50 unused clips',fc='#e9e9e9');box(54,11.5,19,7,'50 normal clips',fc='#dcebfd',ec=BL);box(54,1.5,19,7,'50 anomalous\nclips')
box(80,24,20,7,'Same-pool\nfalse-alarm rate',fc='#e9e9e9',b=True);box(80,11.5,20,7,'Test-clip\nfalse-alarm rate',fc='#dcebfd',ec=BL,b=True);box(80,1.5,20,7,'AUC and\ndetection rate',b=True);box(80,38,20,9,'Alarm if score\nexceeds threshold')
for p,q in[((20,39),(27,42.5)),((20,35),(27,28.5)),((47,43.5),(54,47.5)),((47,41.5),(54,38)),((47,27.5),(54,27.5)),((20,13),(54,15)),((20,8),(54,5)),((73,47.5),(80,44)),((73,38),(80,41)),((73,27.5),(80,27.5)),((73,15),(80,15)),((73,5),(80,5))]: arr(p,q)
a.annotate('',(102.5,14),(102.5,28.5),arrowprops=dict(arrowstyle='<->',color=INK,lw=1.1));a.text(104,21.2,'H2: gap',fontsize=8.3,va='center',rotation=90,clip_on=False)
save(f,'fig1_design')

# Fig 2: false-alarm rates per machine section at n = 512
Q=P[P.n==512];T=['bearing','fan','gearbox','slider','valve'];f,ax=plt.subplots(1,4,figsize=(7.1,4.3),sharey=True)
ys={};y=0
for t in T:
    for s in('00','01','02'): ys[(t,s)]=y;y-=1
    y-=.6
for i,(b,d) in enumerate(zip(ax,DET)):
    b.axvline(.1,color=INK2,lw=.9,ls='--')
    for (t,s),yy in ys.items():
        r=Q[(Q.dom==t)&(Q.sec==s)&(Q.det==d)].iloc[0];b.plot([r.far_pool50,r.far_dep],[yy,yy],color='#a9cbf5',lw=2,zorder=1);b.plot(r.far_pool50,yy,'o',ms=5.5,mfc='white',mec=INK2,mew=1.2,zorder=3);b.plot(r.far_dep,yy,'o',ms=6,color=BL,mec='white',mew=.6,zorder=2 if abs(r.far_dep-r.far_pool50)<.03 else 4)
    b.set_title(NAME[d]);b.set_xlim(-.03,1.03);b.set_xticks([0,.5,1]);b.set_xticklabels(['0','0.5','1']);b.grid(axis='x',color=GRID,lw=.6);b.set_axisbelow(True);b.tick_params(axis='y',length=0,labelcolor=INK);b.spines['left'].set_visible(False)
ax[0].set_yticks(list(ys.values()));ax[0].set_yticklabels([f'{t.capitalize()} {s}' for t,s in ys]);f.supxlabel('False-alarm rate at 512 clips (target 0.10, dashed)',fontsize=9,y=.075)
f.legend([plt.Line2D([],[],marker='o',ls='',ms=5.5,mfc='white',mec=INK2,mew=1.2),plt.Line2D([],[],marker='o',ls='',ms=6,color=BL)],['Unused clips of the training pool','Released test clips'],ncol=2,loc='upper center',bbox_to_anchor=(.55,.045),fontsize=8.5);f.tight_layout(rect=(0,.05,1,1));save(f,'fig2_gap_per_section')

# Fig 3: false-alarm rate against the number of clips
iid=pd.read_csv(A+'s2_iid_theory.csv');iid=iid[iid.usable.astype(str)=='True'];N=[32,64,128,256,512];f,ax=plt.subplots(1,4,figsize=(7.1,2.7),sharey=True)
for b,d in zip(ax,DET):
    q=P[(P.det==d)&P.n.isin(N)]
    for k,g in q.groupby(['dom','sec']): g=g.sort_values('n');b.plot(g.n,g.far_dep,color='#b9d3f3',lw=.8,zorder=1)
    m=q.groupby('n')[['far_dep','far_pool50']].mean();b.plot(m.index,m.far_dep,color=BL,lw=2,marker='o',ms=4.5,zorder=4);b.plot(m.index,m.far_pool50,color=INK2,lw=2,marker='s',ms=4,zorder=3)
    b.axhline(.1,color=INK2,lw=.9,ls='--');b.set_xscale('log',base=2);b.set_xticks(N);b.set_xticklabels(['32','','128','','512']);b.minorticks_off();b.set_title(NAME[d]);b.set_ylim(0,1);b.grid(axis='y',color=GRID,lw=.6);b.set_axisbelow(True)
ax[0].set_ylabel('False-alarm rate');f.supxlabel('Normal clips per machine section',fontsize=9,y=.10)
f.legend([plt.Line2D([],[],color=BL,lw=2,marker='o',ms=4.5),plt.Line2D([],[],color='#b9d3f3',lw=1.2),plt.Line2D([],[],color=INK2,lw=2,marker='s',ms=4),plt.Line2D([],[],color=INK2,lw=.9,ls='--')],['Released test clips, mean','Released test clips, each section','Unused pool clips, mean','Target'],ncol=4,loc='upper center',bbox_to_anchor=(.53,.06),fontsize=8,columnspacing=1.3);f.tight_layout(rect=(0,.06,1,1));save(f,'fig3_gap_vs_clips')

# Fig 4: share of sections that meet each criterion
S=pd.read_csv(A+'s1_share_of_sections.csv');S=S[S.role=='primary'];B=[8,16,32,64,128,256,512];f,ax=plt.subplots(1,4,figsize=(7.1,2.7),sharey=True)
for b,d in zip(ax,DET):
    for c,col,mk in(('alarm-reliable',BL,'o'),('ranking-ready',OR,'s'),('fully reliable',AQ,'^')):
        r=S[(S.detector==NAME[d])&(S.criterion==c)].iloc[0];b.plot(B,[15*r[f'n<={n}'] for n in B],color=col,lw=2,marker=mk,ms=4.5,clip_on=False)
    b.set_xscale('log',base=2);b.set_xticks(B);b.set_xticklabels(['8','','32','','128','','512']);b.minorticks_off();b.set_title(NAME[d]);b.set_ylim(0,15);b.set_yticks([0,5,10,15]);b.grid(axis='y',color=GRID,lw=.6);b.set_axisbelow(True)
ax[0].set_ylabel('Machine sections (of 15)');f.supxlabel('Normal clips per machine section',fontsize=9,y=.10)
f.legend([plt.Line2D([],[],color=c,lw=2,marker=m,ms=4.5) for c,m in((BL,'o'),(OR,'s'),(AQ,'^'))],['Alarm-reliable','Ranking-ready','Fully reliable'],ncol=3,loc='upper center',bbox_to_anchor=(.53,.06),fontsize=8.5);f.tight_layout(rect=(0,.06,1,1));save(f,'fig4_sections_ready')

# Fig 5 (post hoc, additional analysis): spectral difference between test and training normals against the gap
R=lambda k:pd.read_csv(H+f'/results/addendum/{k}.csv',dtype={'sec':str}).query("role=='primary'")
gp=P[(P.n==512)&(P.det!='ae')].assign(gap=lambda x:x.far_dep-x.far_pool50).groupby(['dom','sec']).gap.mean().reset_index();t=R('a3').merge(gp);b3=R('a3_bands')
f=plt.figure(figsize=(7.1,3.1));gs=f.add_gridspec(2,5,width_ratios=[1,1,1,.28,2.1],hspace=.55,wspace=.18);hz=700*(10**((2595*np.log10(1+8000/700)*np.arange(1,129)/129)/2595)-1)/1000;top=t.sort_values('gap',ascending=False).head(6).sort_values(['dom','sec']);b0=None
for i,(_,r) in enumerate(top.iterrows()):
    b=f.add_subplot(gs[i//3,i%3],sharey=b0);b0=b0 or b;q=b3[(b3.dom==r.dom)&(b3.sec==r.sec)].sort_values('band');b.axhline(0,color=INK2,lw=.7);b.plot(hz,q.fault_db,color=OR,lw=1);b.plot(hz,q.diff_db,color=BL,lw=1.4);b.set_title(f'{r.dom.capitalize()} {r.sec}',fontsize=8.5);b.set_xlim(0,8);b.set_xticks([0,4,8]);b.grid(axis='y',color=GRID,lw=.6);b.set_axisbelow(True);b.tick_params(labelsize=8,labelleft=i%3==0,labelbottom=i>2)
f.text(.335,-.02,'Frequency (kHz)',ha='center',fontsize=9);f.text(.055,.5,'Level difference (dB)',rotation=90,va='center',fontsize=9)
b=f.add_subplot(gs[:,4]);MK=dict(bearing='o',fan='s',gearbox='^',slider='D',valve='v')
for d,g in t.groupby('dom'): b.scatter(g.rms_db/g.rms_null95,g.gap,marker=MK[d],s=34,color=BL if d in('bearing','fan','gearbox') else 'white',edgecolor=BL,lw=1,zorder=3,label=d.capitalize())
b.axvline(1,color=INK2,lw=.9,ls='--');b.text(1.15,.74,'Chance limit',fontsize=7.5,color=INK2);b.set_ylim(-.05,.8);b.set_xlim(0,8.3);b.set_xlabel('Spectral difference / chance limit');b.set_ylabel('Gap in false-alarm rate');b.grid(color=GRID,lw=.6);b.set_axisbelow(True);b.legend(fontsize=7.5,loc='lower right',handletextpad=.2,borderaxespad=.2)
f.legend([plt.Line2D([],[],color=BL,lw=1.4),plt.Line2D([],[],color=OR,lw=1)],['Test normals − training normals','Test anomalies − test normals'],ncol=2,loc='upper center',bbox_to_anchor=(.335,-.04),fontsize=8,columnspacing=1.2);f.text(.085,.97,'(a)',fontweight='bold');f.text(.6,.97,'(b)',fontweight='bold');save(f,'fig5_spectral_difference')
