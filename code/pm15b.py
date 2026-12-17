"""PM-15, additional post-hoc analysis A1-A6 on the saved features. Design: ../ADDENDUM_PLAN.md (13 Dec 2026).
Run: python pm15b.py --selftest ; python pm15b.py CACHE_DIR ANALYSIS_DIR OUT_DIR   (needs pm15.py in the same folder; CPU)"""
import os, sys, json, time
import numpy as np
import pandas as pd
import pm15 as P

DET = {"stat": ("stat", True), "panns": ("emb_panns", False), "clap": ("emb_clap", False)}
N_REV, N_TOP, N_NULL = 40, 32, 200
T0 = time.time()


def say(*a):
    print(f"[{(time.time() - T0) / 60:5.1f} min]", *a, flush=True)


# ---------------------------------------------------------------- pair correlation over time offsets
def best_corr(X, max_lag):
    """X: clips x bands x frames, band means removed. Highest normalised correlation of every pair over |lag| <= max_lag."""
    n, b, T = X.shape; L = 1
    while L < 2 * T:
        L *= 2
    F = np.fft.rfft(X, L, axis=2).astype(np.complex64)
    E = np.concatenate([np.zeros((n, 1)), np.cumsum((X.astype(np.float64) ** 2).sum(1), 1)], 1)       # energy of frames [0, t)
    lag = np.arange(0, max_lag + 1); out = np.full((n, n), -1.0, np.float32)
    for i in range(n - 1):
        c = np.fft.irfft((F[i][None] * np.conj(F[i + 1:])).sum(1), L, axis=1)                          # c[l] = sum_t xi[t+l] xj[t]
        Ej = E[i + 1:]
        pos = c[:, lag] / np.sqrt((E[i, T] - E[i, lag])[None] * Ej[:, T - lag] + 1e-9)
        neg = c[:, -lag] / np.sqrt(E[i, T - lag][None] * (Ej[:, [T]] - Ej[:, lag]) + 1e-9)
        out[i, i + 1:] = out[i + 1:, i] = np.maximum(pos.max(1), neg.max(1))
    return out


def groups_of(adj):
    """Connected components of a boolean adjacency matrix."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    return connected_components(csr_matrix(adj), directed=False)[1]


# ---------------------------------------------------------------- alarms
def alarm(sp, enrol, sets):
    near = sp.dist(enrol[0::2]).min(1); t = P.conformal_thr(near[sp.at(enrol[1::2])], P.ALPHA)
    return near, {k: float((near[sp.at(v)] > t).mean()) for k, v in sets.items()}, t


def draws(dom, sec, pool):
    for s in P.SEEDS:
        for j in range(P.DRAWS["knn"]):
            yield s, j, P.draw(dom, sec, s, j, pool)


def gap512(sp, dom, sec, S, keep=None):
    """Mean rates at 512 clips. keep: optional subset of the training clips (if fewer than 562 are left, the budget shrinks to all but 50 of them)."""
    R = []
    for s, j, (en, rest) in draws(dom, sec, S["pool"] if keep is None else keep):
        n = 512 if keep is None else min(512, (len(keep) - 50) // 2 * 2)
        al = np.r_[en, rest]; R.append(alarm(sp, al[:n], dict(dep=S["dep"], pool=al[max(n, 512):][:50] if keep is None else al[n:n + 50]))[1])
    return pd.DataFrame(R).mean()


# ---------------------------------------------------------------- one section
def section(cache, dom, sec, role, feats, Lm):
    c, S = P.load_section(dom, sec); rows = c.idx.values; at = c.set_index("idx")["attr"]
    base = dict(role=role, dom=dom, sec=sec); out = {k: [] for k in ("a1", "a1_spread", "a2", "a2_gap", "a3", "a3_bands", "a4", "a5", "a6", "check")}
    pool, dep, an = S["pool"], S["dep"], S["an_src"]; cp, cd = at.loc[pool].values, at.loc[dep].values
    both = np.isin(cd, cp); mix = pd.Series(cd[both]).value_counts()                                     # conditions found in both sets (3 of 50 test clips in toy sections 00 have a new one)
    w = np.array([mix.get(a, 0) / (cp == a).sum() for a in cp], float); w /= w.sum()                     # training weights: condition mix of the test set

    # A3 spectra (first, because A4e needs the band ranking)
    lo = int(rows.min()); assert (rows == np.arange(lo, lo + len(rows))).all()
    L = Lm[lo:lo + len(rows)].astype(np.float32)                                                         # clips x 128 x 313, dB
    q10, q90 = np.percentile(L, 10, axis=2), np.percentile(L, 90, axis=2); mean, sd = L.mean(2), L.std(2)
    ip, idt, ia = pool - lo, dep - lo, an - lo; it3 = idt[both]
    wm = lambda A: (A[ip] * w[:, None]).sum(0)
    band = {k: A[it3].mean(0) - wm(A) for k, A in (("mean", mean), ("q10", q10), ("q90", q90), ("sd", sd))}
    fault = mean[ia].mean(0) - mean[idt].mean(0); rms = lambda v: float(np.sqrt((v ** 2).mean()))
    rng = P.rng_for(dom, sec, "null"); null = []
    for _ in range(N_NULL):
        pick = np.concatenate([rng.choice(ip[cp == a], k, replace=False) for a, k in mix.items()])
        v = mean[pick].mean(0) - wm(mean); null.append((abs(v.mean()), rms(v), rms(v - v.mean())))
    nq = np.percentile(null, 95, axis=0); m = band["mean"]
    out["a3"].append(dict(base, test_clips=len(it3), level_db=float(m.mean()), level_null95=nq[0], rms_db=rms(m), rms_null95=nq[1], rms_shape_db=rms(m - m.mean()), rms_shape_null95=nq[2],
                          rms_q10_db=rms(band["q10"]), rms_q90_db=rms(band["q90"]), rms_sd_db=rms(band["sd"]), fault_level_db=float(fault.mean()), fault_rms_db=rms(fault)))
    within = np.sqrt(np.mean([mean[ip[cp == a]].var(0) for a in mix.index], 0)) + 1e-6                   # spread between clips of one condition
    d = m / within
    out["a3_bands"] += [dict(base, band=b, diff_db=float(m[b]), q10_db=float(band["q10"][b]), q90_db=float(band["q90"][b]), sd_db=float(band["sd"][b]),
                             d=float(d[b]), fault_db=float(fault[b])) for b in range(P.N_MELS)]

    # A1, A5, A6 and the check against the main run
    ref = feats["ref"]
    for det, (f, z) in DET.items():
        sp = P.KnnSpace(feats[f], rows, z); fw, rv, big, aucs = [], [], [], []; hit = np.zeros(len(dep))
        for s, j, (en, rest) in draws(dom, sec, pool):
            fw.append(alarm(sp, en[:N_REV], dict(dep=dep, pool=rest[:50]))[1])
            t = P.rng_for(dom, sec, "reverse", s, j).permutation(dep)
            rv.append(alarm(sp, t[:N_REV], dict(train=rest[:50], left=t[N_REV:]))[1])
            near, r, thr = alarm(sp, en[:512], dict(dep=dep, pool=rest[:50])); big.append(r)
            hit += near[sp.at(dep)] > thr; a = near[sp.at(an)]
            aucs.append((P.auc(near[sp.at(dep)], a), P.auc(near[sp.at(rest)], a)))
        fw, rv, big, aucs = pd.DataFrame(fw).mean(), pd.DataFrame(rv).mean(), pd.DataFrame(big).mean(), np.mean(aucs, 0); hit /= 200
        out["a1"].append(dict(base, det=det, fwd_test=fw.dep, fwd_pool=fw.pool, fwd_gap=fw.dep - fw.pool, rev_train=rv.train, rev_left=rv.left, rev_gap=rv.train - rv.left))
        out["a5"].append(dict(base, det=det, auc_test=aucs[0], auc_unused=aucs[1]))
        out["a6"] += [dict(base, det=det, cond=a, clips=int((cd == a).sum()), far=float(hit[cd == a].mean())) for a in pd.unique(cd)]
        o = ref[(ref.dom == dom) & (ref.sec == sec) & (ref.det == det) & (ref.n == 512)].iloc[0]
        e = max(abs(big.dep - o.far_dep), abs(big.pool - o.far_pool50), abs(aucs[0] - o.auc_src)); out["check"].append(dict(base, det=det, max_diff=e))
        assert e < 2e-3, f"{dom} {sec} {det}: does not reproduce the main run ({e:.4f})"
        F = np.asarray(feats[f][rows], np.float32)                                                       # spread within the sets
        if z:
            F = (F - F[ip].mean(0)) / np.maximum(F[ip].std(0), 0.1)
        F = F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9); D = 1 - F @ F.T
        med = lambda i, ci: float(np.median(np.concatenate([D[np.ix_(i[ci == a], i[ci == a])][np.triu_indices((ci == a).sum(), 1)] for a in mix.index if (ci == a).sum() > 1])))
        a_, b_ = med(ip, cp), med(idt, cd); out["a1_spread"].append(dict(base, det=det, train=a_, test=b_, ratio=b_ / a_))

    # A2 near-copies
    al = np.r_[ip, idt]; X = L[al].reshape(len(al), 16, 8, P.N_FRAMES).mean(2); X -= X.mean(2, keepdims=True)
    R = best_corr(X, P.N_FRAMES // 2); np.fill_diagonal(R, -1); k = len(ip); tt, te = R[:k, :k], R[k:, :k]
    r = dict(base, best_train_median=float(np.median(tt.max(1))), best_test_median=float(np.median(te.max(1))), best_train_max=float(tt.max()), best_test_max=float(te.max()))
    for th in (.90, .95, .99):
        r[f"train_clips_with_copy_{int(th * 100)}"] = int((tt >= th).any(1).sum()); r[f"test_clips_with_copy_{int(th * 100)}"] = int((te >= th).any(1).sum())
    out["a2"].append(r)
    if r["train_clips_with_copy_95"]:
        g = groups_of(tt >= .95); keep = pool[np.sort(np.unique(g, return_index=True)[1])]
        if len(keep) >= 120:
            for det, (f, z) in DET.items():
                q = gap512(P.KnnSpace(feats[f], rows, z), dom, sec, S, keep)
                out["a2_gap"].append(dict(base, det=det, kept=len(keep), n=min(512, (len(keep) - 50) // 2 * 2), far_test=q.dep, far_pool=q.pool, gap=q.dep - q.pool))

    # A4 variants of STAT-kNN
    M, V = feats["stat"][:, :128], feats["stat"][:, 128:]; top = np.argsort(-np.abs(d))[:N_TOP]; keepb = np.setdiff1d(np.arange(128), top)
    rb = np.setdiff1d(np.arange(128), P.rng_for(dom, sec, "bands").permutation(128)[:N_TOP])
    for name, A in (("all", np.c_[M, V]), ("level_removed", np.c_[M - M.mean(1, keepdims=True), V]), ("means_only", M), ("sds_only", V),
                    ("without_top32", np.c_[M[:, keepb], V[:, keepb]]), ("without_random32", np.c_[M[:, rb], V[:, rb]])):
        q = gap512(P.KnnSpace(A, rows, True), dom, sec, S); out["a4"].append(dict(base, variant=name, far_test=q.dep, far_pool=q.pool, gap=q.dep - q.pool))
    return out


def selftest():
    g = np.random.default_rng(0); long = g.normal(size=(2, 16, 700)); T = 313
    X = np.stack([long[0, :, 0:T], long[0, :, 100:100 + T], long[1, :, 0:T], long[0, :, 0:T]]).astype(np.float32); X -= X.mean(2, keepdims=True)
    R = best_corr(X, T // 2); print(np.round(R, 3))
    assert R[0, 1] > .97 and R[0, 3] > .999 and R[0, 2] < .2 and R[1, 2] < .2 and abs(R[0, 1] - R[1, 0]) < 1e-6
    assert list(groups_of(np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], bool))) == [0, 0, 1]
    assert P.conformal_thr(np.arange(20.), .1) == 18.0                                                    # 19th smallest of 20
    print("self-test ok")


def main(cache, analysis, outdir):
    os.makedirs(outdir, exist_ok=True); P.CACHE = cache
    ref = pd.read_csv(f"{analysis}/curves_split.csv", dtype={"sec": str}); T = {}
    for dom, (role, *_) in P.DOMAINS.items():
        feats = {f: np.load(f"{cache}/{dom}_{f}.npy") for f in ("stat", "emb_panns", "emb_clap")}; feats["ref"] = ref
        Lm = np.load(f"{cache}/{dom}_logmel.npy", mmap_mode="r")
        for sec in P.SECTIONS:
            for k, v in section(cache, dom, sec, role, feats, Lm).items():
                T.setdefault(k, []).extend(v)
            for k, v in T.items():
                pd.DataFrame(v).to_csv(f"{outdir}/{k}.csv", index=False)
            say(dom, sec, "done")
    json.dump(dict(minutes=(time.time() - T0) / 60, sections=len(T["a3"]), complete=len(T["a3"]) == 21), open(f"{outdir}/done.json", "w"))
    say("ALL DONE")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main(*sys.argv[1:4])
