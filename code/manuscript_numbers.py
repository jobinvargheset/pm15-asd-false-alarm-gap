"""Numbers quoted in manuscript/Manuscript_draft.md that are not in results/analysis/*.csv. Post hoc unless stated.
Aggregates the saved Kaggle rows only (no training). Run: python code/manuscript_numbers.py > manuscript/extra_numbers.txt"""
import os,sys,glob,math,numpy as np,pandas as pd
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H+'/code')
from pm15 import wilcoxon_exact,holm,boot_ci,conformal_thr
D=pd.concat([pd.read_csv(f,dtype={'sec':str}) for f in sorted(glob.glob(H+'/results/runs/*.csv.gz'))])
D=D[D.arm=='main'];D['toy']=D.dom.str.startswith('Toy');DET=['stat','ae','panns','clap'];B=[32,64,128,256,512]
G=D.groupby(['toy','dom','sec','det','rule','n'])[['far_dep','far_pool50','far_poolall','far_tgt','tpr_src','tpr_tgt','auc_src']].mean().reset_index();G['gap']=G.far_dep-G.far_pool50
P=G[~G.toy];S=P[P.rule=='split']
def test(Q):
    r=[wilcoxon_exact(Q[Q.det==d].gap.values,'greater')[0] for d in DET];return r,holm(r)
print('## Gap by number of clips (split conformal), primary sections')
for n in B:
    Q=S[S.n==n];p,h=test(Q)
    for d,a,b in zip(DET,p,h):
        x=Q[Q.det==d].gap.values;lo,hi=boot_ci(x);print(f'n {n} {d}: test {Q[Q.det==d].far_dep.mean():.3f} pool {Q[Q.det==d].far_pool50.mean():.3f} gap {x.mean():.3f} [{lo:.3f}, {hi:.3f}] median {np.median(x):.3f} p {a:.6f} holm {b:.6f}')
print('\n## Change of the gap from 32 to 512 clips')
for d in DET:
    w=S[S.det==d].pivot_table(index=['dom','sec'],columns='n',values='gap');x=(w[512]-w[32]).values;lo,hi=boot_ci(x);print(f'{d}: {x.mean():.3f} [{lo:.3f}, {hi:.3f}], larger at 512 in {(x>0).sum()} of 15')
print('\n## Gap at 512 under the other threshold rules')
for r in ['split05','gamma','quantile','loo']:
    Q=P[(P.rule==r)&(P.n==512)];dd=[d for d in DET if (Q.det==d).any()];p=[wilcoxon_exact(Q[Q.det==d].gap.values,'greater')[0] for d in dd];h=holm(p)
    for d,a,b in zip(dd,p,h):
        q=Q[Q.det==d];lo,hi=boot_ci(q.gap.values);print(f'{r} {d}: test {q.far_dep.mean():.3f} pool {q.far_pool50.mean():.3f} gap {q.gap.mean():.3f} [{lo:.3f}, {hi:.3f}] median {q.gap.median():.3f} p {a:.6f} holm {b:.6f}')
Q=S[S.n==512]
print('\n## Sign test on the 15 gaps at 512 (one-sided), no symmetry assumption')
p=[]
for d in DET:
    x=Q[Q.det==d].gap.values;k=(x>0).sum();p.append(sum(math.comb(15,i) for i in range(k,16))/2**15)
for d,a,b in zip(DET,p,holm(p)):print(f'{d}: positive {(Q[Q.det==d].gap>0).sum()} p {a:.3f} holm {b:.3f} skewness {Q[Q.det==d].gap.skew():.1f}')
print('\n## Machine-type means at 512')
T=Q.groupby(['dom','det'])[['far_dep','far_pool50','gap','tpr_src','auc_src']].mean()
for (a,b),r in T.iterrows():print(f'{a} {b}: test {r.far_dep:.3f} pool {r.far_pool50:.3f} gap {r.gap:.3f} tpr {r.tpr_src:.3f} auc {r.auc_src:.3f}')
for d in DET:print(d,'types with positive mean gap',int((T.xs(d,level=1).gap>0).sum()),'of 5')
print('\n## Leave one machine type out (512)')
for t in sorted(Q.dom.unique()):
    p,h=test(Q[Q.dom!=t]);print(t,'holm',' '.join(f'{d} {x:.3f}' for d,x in zip(DET,h)),'| mean gap',' '.join(f'{d} {Q[(Q.dom!=t)&(Q.det==d)].gap.mean():.3f}' for d in DET))
print('\n## Detection minus false alarms on test clips at 512; sections with gap > 0.10; shifted set')
for d in DET:
    q=Q[Q.det==d];print(f'{d}: tpr {q.tpr_src.mean():.3f} far {q.far_dep.mean():.3f} diff {(q.tpr_src-q.far_dep).mean():.3f}; gap>0.10 in {(q.gap>.1).sum()}; shifted far {q.far_tgt.mean():.3f} tpr {q.tpr_tgt.mean():.3f}; all unused pool clips {q.far_poolall.mean():.3f}; auc {q.auc_src.mean():.3f}')
for t in ('bearing',):
    for d in DET:
        q=Q[(Q.dom==t)&(Q.det==d)];print(t,d,'diff %.3f'%(q.tpr_src-q.far_dep).mean())
bal=Q[Q.gap<=.1];print('pairs with gap <= 0.10:',len(bal),'mean test far %.3f'%bal.far_dep.mean(),'; gap > 0.10:',(Q.gap>.1).sum(),'mean %.3f'%Q[Q.gap>.1].far_dep.mean())
print('pairs with AUC(512) < 0.60:',(Q.auc_src<.6).sum(),'of',len(Q))
print('\n## Highest and lowest section gap'); 
for d in DET:
    q=Q[Q.det==d].sort_values('gap');print(d,'min %.3f %s %s max %.3f %s %s'%(q.gap.iloc[0],q.dom.iloc[0],q.sec.iloc[0],q.gap.iloc[-1],q.dom.iloc[-1],q.sec.iloc[-1]))
print('\n## Gap expected by chance for exchangeable clips at 512 (50 fixed test clips, 200 draws), 4000 simulated sections')
g=np.random.default_rng(20261213)
for kind,nd in (('kNN, 200 draws',200),('AE, 20 draws',20)):
    x=[]
    for _ in range(4000):
        pool,te=g.random(990),g.random(50);a=[]
        for _ in range(nd):
            p=g.permutation(pool);t=conformal_thr(p[:512][1::2],.1);a.append((te>t).mean()-(p[512:562]>t).mean())
        x.append(np.mean(a))
    x=np.array(x);q=(x>.1).mean()
    print(f'{kind}: mean {x.mean():.4f} sd {x.std():.3f} 97.5 % {np.quantile(x,.975):.3f} P(gap > 0.10) {100*q:.1f} % largest {x.max():.3f}; P(at least k of 15 sections above 0.10): '+', '.join(f'k={k} {sum(math.comb(15,i)*q**i*(1-q)**(15-i) for i in range(k,16)):.1e}' for k in (4,6,7)))
    print('  size of the one-sided signed-rank test on 15 exchangeable sections at level 0.05: %.3f'%np.mean([wilcoxon_exact(g.choice(x,15),'greater')[0]<=.05 for _ in range(4000)]))
print('\n## Share of draws at 512 with test-clip FAR <= 0.20 and same-pool FAR <= 0.20; pairs never alarm-reliable')
W=D[(~D.toy)&(D.rule=='split')&(D.n==512)]
for d in DET:
    w=W[W.det==d];print(f'{d}: test {(w.far_dep<=.2+1e-9).mean():.3f} pool {(w.far_pool50<=.2+1e-9).mean():.3f}')
