"""Numbers for the paper from the additional analysis A1-A6 (plan: ../ADDENDUM_PLAN.md). Also compares version 2 with the incomplete version 1.
Run: python code/addendum_numbers.py > manuscript/extra_numbers_addendum.txt"""
import os,json,numpy as np,pandas as pd
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=lambda k,d='addendum':pd.read_csv(f'{H}/results/{d}/{k}.csv',dtype={'sec':str})
print('done',json.load(open(f'{H}/results/addendum/done.json')))
for k in('check','a1','a1_spread','a2','a3','a3_bands','a4','a5','a6'):
    n=R(k);o=R(k,'addendum_v1_incomplete');c=[x for x in o.columns if x in n.columns and pd.api.types.is_numeric_dtype(o[x])];m=n[n.role=='primary'].reset_index(drop=True)
    print('v1 = v2, primary',k,len(m)==len(o) and float(np.abs(m[c].values-o[c].values).max()) if len(m)==len(o) else 'ROWS DIFFER')
G=pd.read_csv(H+'/results/analysis/curves_split.csv',dtype={'sec':str});G=G[(G.n==512)&(G.det!='ae')].assign(gap=lambda x:x.far_dep-x.far_pool50)
print('largest difference to the main run',R('check').max_diff.max())
for role in('primary','replication'):
    P=lambda k:R(k)[R(k).role==role];print('\n##',role);g=G[G.role==role]
    a=P('a1').merge(P('a1_spread')[['dom','sec','det','ratio']]);f=a[a.fwd_gap>.10].copy();f['read']=np.where(f.rev_gap>.10,'mutual',np.where(f.rev_gap<=.05,'narrower','unclear'))
    print('A1 pairs',len(a),'forward gap > 0.10:',len(f),f.read.value_counts().to_dict());print(f[['dom','sec','det','fwd_gap','rev_gap','ratio','read']].round(3).to_string(index=False))
    b=a[(a.fwd_gap<=.10)&(a.rev_gap>.10)];print('reversed gap only:',len(b));print(b[['dom','sec','det','fwd_gap','rev_gap','ratio']].round(3).to_string(index=False))
    if len(f): print('spread ratio test/train, pairs with gap: median %.3f; STAT %.3f to %.3f; PANNs and CLAP %.3f to %.3f'%(f.ratio.median(),f[f.det=='stat'].ratio.min(),f[f.det=='stat'].ratio.max(),f[f.det!='stat'].ratio.min(),f[f.det!='stat'].ratio.max()))
    c=P('a2');print('A2 sections with a training clip that has a match >= 0.95:',c[c.train_clips_with_copy_95>0][['dom','sec','train_clips_with_copy_95','train_clips_with_copy_99','test_clips_with_copy_95']].values.tolist(),'| highest in sections',c.best_train_max.round(3).tolist())
    print('A2 median best match, training %.3f to %.3f'%(c.best_train_median.min(),c.best_train_median.max()))
    t=P('a3').merge(g.groupby(['dom','sec']).gap.mean().reset_index());t['ratio']=t.rms_db/t.rms_null95;t['to_fault']=t.rms_db/t.fault_rms_db;print(t[['dom','sec','test_clips','gap','level_db','level_null95','rms_db','rms_null95','ratio','fault_rms_db','to_fault','rms_q10_db','rms_q90_db']].round(3).to_string(index=False))
    print('A3 Spearman gap vs size %.3f, gap vs ratio %.3f'%(t[['gap','rms_db']].corr('spearman').iloc[0,1],t[['gap','ratio']].corr('spearman').iloc[0,1]))
    v=P('a4').pivot_table(index=['dom','sec'],columns='variant',values='gap');h=v[v['all']>.10]
    if len(h): m=h.mean();print('A4 STAT sections with gap > 0.10:',len(h));print(pd.DataFrame(dict(mean_gap=m,fall=1-m/m['all'])).round(3).to_string())
    x=P('a5').merge(g[['dom','sec','det','gap']]);x['large']=x.gap>.10;print(x.groupby(['det','large'])[['auc_test','auc_unused']].mean().round(3).to_string());print(x.groupby('det')[['auc_test','auc_unused']].mean().round(3).to_string())
    s=P('a6').merge(g[['dom','sec','det','gap']]);s=s[s.gap>.10];print('A6 lowest and highest rate per condition, pairs with gap > 0.10');print(s.groupby(['dom','sec','det']).far.agg(['min','max','count']).round(2).to_string())
print('\n## largest band difference, test normals minus training normals');b=R('a3_bands');b=b[b.role=='primary'];hz=700*(10**((2595*np.log10(1+8000/700)*np.arange(1,129)/129)/2595)-1)
for (d,s),q in b.groupby(['dom','sec']): i=q.diff_db.abs().idxmax();print(d,s,'%.1f dB at %.2f kHz'%(q.diff_db[i],hz[int(q.band[i])]/1000),'| share of bands with lower level in the test clips %.2f'%(q.diff_db<0).mean())
