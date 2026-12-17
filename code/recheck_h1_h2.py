"""Independent recomputation of PM-15 H1 and H2 from results/runs (shares no code with pm15.py), and two post-hoc
checks: gap per section and H2 without each machine type. Run: python recheck_h1_h2.py ../results"""
import pandas as pd,numpy as np,glob,sys,collections
R=sys.argv[1].rstrip('/')+'/';fs=sorted(glob.glob(R+'runs/*.csv.gz'));print(len(fs))
D=pd.concat([pd.read_csv(f,dtype={'sec':str}) for f in fs]);D['role']=np.where(D.dom.str.startswith('Toy'),'rep','pri')
M=D[(D.arm=='main')&(D.rule=='split')];B=[8,16,32,64,128,256,512]
print('rows',len(D),'nan auc',D.auc_src.isna().sum(),'dups',M.duplicated(['dom','sec','det','n','seed','draw']).sum())
print('draws per cell',M.groupby(['det','dom','sec','n']).size().groupby('det').agg(['min','max','count']).to_dict())
def first(ok):
    i=7
    for k in range(6,-1,-1):
        if ok[k]: i=k
        else: break
    return i
def wil(d,alt):
    d=np.round(np.asarray(d,float),12);d=d[d!=0];n=len(d);r=pd.Series(abs(d)).rank().values;w=r[d>0].sum()
    # exact by DP over doubled ranks
    c=collections.Counter({0:1})
    for x in (2*r).astype(int):
        e=collections.Counter()
        for k,v in c.items(): e[k]+=v;e[k+x]+=v
        c=e
    t=2**n;W=round(2*w);hi=sum(v for k,v in c.items() if k>=W)/t;lo=sum(v for k,v in c.items() if k<=W)/t
    return n,(hi if alt=='g' else min(1,2*min(hi,lo)))
def holm(p):
    o=np.argsort(p);m=len(p);q=np.zeros(m);c=0
    for i,k in enumerate(o): c=max(c,(m-i)*p[k]);q[k]=min(1,c)
    return q
rows=[]
for (ro,d,s,det),g in M.groupby(['role','dom','sec','det']):
    g=g.copy();g['ok']=(g.usable==1)&(g.far_dep<=.2+1e-9);a=g.groupby('n').agg(ok=('ok','mean'),auc=('auc_src','mean'),tpr=('tpr_src','mean'),fd=('far_dep','mean'),fp=('far_pool50','mean')).loc[B]
    al=(a.ok>=.9-1e-9).values;rk=((a.auc>=a.auc[512]-.02-1e-12)&(a.auc>=.6)).values
    rows.append(dict(role=ro,dom=d,sec=s,det=det,ia=first(al),ir=first(rk),iff=first(al&(a.tpr>=.5).values),gap=a.fd[512]-a.fp[512],fd=a.fd[512],auc=a.auc[512]))
Q=pd.DataFrame(rows);Q['d']=Q.ia-Q.ir
o=pd.read_csv(R+'analysis/requirements.csv',dtype={'sec':str});j=Q.merge(o,on=['dom','sec','det'])
print('mismatch vs script: alarm',(j.ia!=j.i_alarm).sum(),'rank',(j.ir!=j.i_rank).sum(),'full',(j.iff!=j.i_full).sum(),'gap',abs(j.gap-j.far_gap).max())
P=Q[Q.role=='pri'];dets=['stat','ae','panns','clap']
for nm,col,alt in(('H1','d','t'),('H2','gap','g')):
    r=[wil(P[P.det==x][col],alt) for x in dets];h=holm([x[1] for x in r])
    for x,a,b in zip(dets,r,h):print(nm,x,'n',a[0],'mean %.4f median %.4f p %.6f holm %.5f'%(P[P.det==x][col].mean(),P[P.det==x][col].median(),a[1],b))
print('ia==ir==7 ties',P[(P.ia==7)&(P.ir==7)].groupby('det').size().to_dict(),'AUC<.6',P[P.auc<.6].groupby('det').size().to_dict(), 'never alarm',(P.ia==7).groupby(P.det).sum().to_dict(),'alarm at 32',(P.ia==2).groupby(P.det).sum().to_dict())
print(Q.pivot_table(index=['dom','sec'],columns='det',values='gap').round(3).to_string())
print('gap by type',P.pivot_table(index='dom',columns='det',values='gap').round(3).to_string())
print('gap > .1',(P.gap>.1).groupby(P.det).sum().to_dict())
# leave-one-type-out H2
for t in P.dom.unique():
    e=P[P.dom!=t];print('H2 without',t,[round(x,4) for x in holm([wil(e[e.det==x].gap,'g')[1] for x in dets])])
