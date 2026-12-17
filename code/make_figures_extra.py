"""Extra figures for Draft 3 of PM-15, drawn from the saved Kaggle results only (no new computation of results).
fig_detectors: the four detectors and the alarm (schematic of the code in pm15.py)
fig_draws:     false-alarm rate in every draw at 512 clips, STAT-kNN (results/runs)
fig_gap3d:     3D bars of the gap at 512 clips, every section and detector (results/analysis/curves_split.csv)
fig_bands:     band-wise spectral difference, test minus training normals, all 15 sections (results/addendum/a3_bands.csv)
Run: python code/make_figures_extra.py"""
import os, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = H + '/results/'; F = H + '/manuscript/figures/'
INK, INK2, GRID = '#1a1a1a', '#5f5f5f', '#e4e4e4'; BL, OR, AQ = '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7,
                     'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'pdf.fonttype': 42, 'legend.frameon': False})
def save(f, n): f.savefig(F + n + '.png', dpi=300, bbox_inches='tight'); f.savefig(F + n + '.pdf', bbox_inches='tight'); plt.close(f)
C = pd.read_csv(R + 'analysis/curves_split.csv', dtype={'sec': str}); P = C[C.role == 'primary']
lab = lambda d, s: f'{d.capitalize()} {s}'
# section order: gap of STAT-kNN at 512 clips, largest first
g = P[(P.det == 'stat') & (P.n == 512)].assign(gap=lambda x: x.far_dep - x.far_pool50).sort_values('gap', ascending=False)
ORDER = list(zip(g.dom, g.sec)); GAP = dict(zip(ORDER, g.gap))

# ---------------------------------------------------------------- detectors and alarm
f, a = plt.subplots(figsize=(7.1, 4.1)); a.set_xlim(0, 112); a.set_ylim(0, 62); a.axis('off')
def box(x, y, w, h, t, fc='white', ec=INK2, fs=7.6, b=False):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1', fc=fc, ec=ec, lw=1))
    a.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=fs, fontweight='bold' if b else 'normal', linespacing=1.3)
def arr(p, q): a.annotate('', q, p, arrowprops=dict(arrowstyle='-|>', color=INK2, lw=1, shrinkA=0, shrinkB=0))
box(0, 23, 13, 16, '10-s clip\n16 kHz\nmono', '#f3f3f3', b=True)
rows = [(49, 'Log-mel\n128 bands × 313\nframes, dB', 'Mean and SD\nper band\n256 values', 'STAT-kNN', BL),
        (34, 'Log-mel\n128 bands × 313\nframes, dB', '5-frame windows,\n640 values; dense\nautoencoder (8-unit\nbottleneck)', 'AE', OR),
        (19, 'PANNs CNN14\n(frozen,\nAudioSet)', 'Embedding\n2,048 values', 'PANNs-kNN', AQ),
        (4, 'Resample 48 kHz\nCLAP audio\nencoder (frozen)', 'Embedding\n512 values', 'CLAP-kNN', '#8e6bd8')]
for y, t1, t2, nm, c in rows:
    box(19, y, 21, 11, t1); box(45, y, 20, 11, t2)
    sc = 'Mean squared\nreconstruction\nerror, Eq. (4)' if nm == 'AE' else 'Cosine distance\nto nearest fitting\nclip, Eq. (3)'
    box(70, y, 19, 11, sc, ec=c); a.text(19, y + 11.8, nm, fontsize=7.6, fontweight='bold', color=c)
    arr((13, 31), (19, y + 5.5)); arr((40, y + 5.5), (45, y + 5.5)); arr((65, y + 5.5), (70, y + 5.5)); arr((89, y + 5.5), (94, 31))
box(94, 22, 18, 18, 'Score s(x)\nthreshold τ,\nEq. (5)\nalarm if\ns(x) > τ', '#dcebfd', BL, b=True)
save(f, 'fig_detectors')

# ---------------------------------------------------------------- every draw at 512 clips (STAT-kNN)
D = []
for fn in glob.glob(R + 'runs/knn__*.csv.gz'):
    x = pd.read_csv(fn, dtype={'sec': str}); D.append(x[(x.det == 'stat') & (x.arm == 'main') & (x.rule == 'split') & (x.n == 512)])
D = pd.concat(D)
f, a = plt.subplots(figsize=(7.1, 3.3)); rng = np.random.default_rng(0)
for i, (d, s) in enumerate(ORDER):
    x = D[(D.dom == d) & (D.sec == s)]
    for v, dx, c in ((x.far_pool50, -0.18, '#9a9a9a'), (x.far_dep, 0.18, BL)):
        a.scatter(i + dx + rng.uniform(-.1, .1, len(v)), v, s=3, color=c, alpha=.35, lw=0)
        a.plot([i + dx - .16, i + dx + .16], [v.median()] * 2, color=INK, lw=1.2)
    share = (x.far_dep <= 0.20).mean(); a.text(i, 1.02, f'{share:.0%}', ha='center', fontsize=6.3, color=INK2, rotation=90, va='bottom')
a.axhline(.20, color=OR, lw=1, ls='--'); a.axhline(.10, color=INK2, lw=.7, ls=':')
a.text(14.6, .205, 'limit 0.20', color=OR, fontsize=7, ha='right', va='bottom'); a.text(14.6, .105, 'target 0.10', color=INK2, fontsize=7, ha='right', va='bottom')
a.set_xticks(range(15)); a.set_xticklabels([lab(d, s) for d, s in ORDER], rotation=45, ha='right'); a.set_xlim(-.6, 14.6)
a.set_ylim(0, 1.0); a.set_ylabel('False-alarm rate in one draw'); a.grid(axis='y', color=GRID, lw=.5)
a.scatter([], [], s=12, color='#9a9a9a', label='Same-pool control (unused training clips)'); a.scatter([], [], s=12, color=BL, label='Released test clips')
a.legend(loc='upper right', bbox_to_anchor=(1, .93), fontsize=7.5)
save(f, 'fig_draws')

# ---------------------------------------------------------------- 3D surfaces (STAT-kNN)
# 3D bars: gap at 512 clips (test minus same-pool false-alarm rate) for every section and detector
DETS = [('stat', 'STAT-kNN', BL), ('ae', 'AE', OR), ('panns', 'PANNs-kNN', AQ), ('clap', 'CLAP-kNN', '#8e6bd8')]
X5 = P[P.n == 512].assign(gap=lambda x: x.far_dep - x.far_pool50)
OR3 = ORDER[::-1]                                                                     # largest gaps at the back
f = plt.figure(figsize=(7.1, 5.0)); a = f.add_subplot(projection='3d'); GAP3 = {}
for j, (det, nm, c) in enumerate(DETS):
    for i, (d, s) in enumerate(OR3):
        v = float(X5[(X5.det == det) & (X5.dom == d) & (X5.sec == s)].gap.iloc[0]); GAP3[(det, d, s)] = v
        a.bar3d(j - .22, i - .3, min(v, 0), .44, .6, abs(v), color=c, alpha=.9, shade=True, edgecolor='white', lw=.3)
a.set_xticks(range(4)); a.set_xticklabels([n for _, n, _ in DETS], fontsize=7.5, rotation=-15, ha='left', va='center')
a.set_yticks(range(15)); a.set_yticklabels([lab(*o) for o in OR3], fontsize=6.5, ha='left', va='center')
a.set_zlim(-.1, 1); a.set_zticks([0, .25, .5, .75, 1]); a.tick_params(axis='z', labelsize=7.5)
a.set_zlabel('Gap at 512 clips (test minus control)', fontsize=8, labelpad=4)
a.view_init(24, -38); a.set_box_aspect((.75, 1.6, .85))
f.subplots_adjust(left=0, right=1, bottom=0, top=1)
save(f, 'fig_gap3d')
print('3D gaps > 0.3:', {k: round(v, 2) for k, v in GAP3.items() if v > .3})

# ---------------------------------------------------------------- band-wise spectral difference, all sections
A3 = pd.read_csv(R + 'addendum/a3_bands.csv', dtype={'sec': str}); A3 = A3[A3.role == 'primary']
M = np.array([A3[(A3.dom == d) & (A3.sec == s)].sort_values('band').diff_db.values for d, s in ORDER])
f, a = plt.subplots(figsize=(7.1, 3.4)); v = np.nanmax(np.abs(M))
im = a.imshow(M, aspect='auto', cmap='RdBu_r', vmin=-v, vmax=v, interpolation='nearest')
a.set_yticks(range(15)); a.set_yticklabels([f'{lab(d, s)}  ({GAP[(d, s)]:+.2f})' for d, s in ORDER], fontsize=7)
a.set_xlabel('Mel band (1 = lowest frequency, 128 = highest, up to 8 kHz)'); a.set_xticks([0, 31, 63, 95, 127]); a.set_xticklabels([1, 32, 64, 96, 128])
for s in a.spines.values(): s.set_visible(False)
c = f.colorbar(im, ax=a, fraction=.035, pad=.02); c.set_label('Test minus training normals (dB)', fontsize=7.5); c.ax.tick_params(labelsize=7)
save(f, 'fig_bands')
print('sections', [lab(*o) for o in ORDER]); print('max |diff| dB', round(float(v), 2))
print('share of draws <= 0.20 (test):', D.assign(ok=D.far_dep <= .2).groupby(['dom', 'sec']).ok.mean().round(2).to_dict())
