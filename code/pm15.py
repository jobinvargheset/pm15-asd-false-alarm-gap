"""PM-15: how many normal clips does a new machine need before its sound alarm is reliable?
Design: ../PREREGISTRATION.md (pre-specified analysis plan, fixed 12 Dec 2026, before any run). Author: Jobin Varghese.

Stages (run in this order by the notebook; every stage is resumable):
  --selftest                   checks of the threshold, exact-test and grid-rule functions on toy numbers (seconds)
  --prepare                    per machine type: download zip (MD5 checked), log-mel, STAT, PANNs and CLAP features
  --worker K                   claim and run jobs (one kNN job per section; one AE job per section x seed)
  --analyse                    pre-specified statistics -> SUMMARY.md, tables and figures

Environment: PM15_OUT, PM15_WORK, PM15_INPUT (default /kaggle/input), PM15_QUICK=1 (tiny check, never a result),
PM15_T0 (time-guard origin), PM15_GUARD_H (default 11.0).
"""
import os, io, re, sys, json, glob, math, time, zlib, argparse, traceback, shutil, hashlib, zipfile
import numpy as np
import pandas as pd

QUICK = os.environ.get("PM15_QUICK") == "1"
KAGGLE = os.path.isdir("/kaggle/working")
RES = "results_quick" if QUICK else "results"
OUT = os.environ.get("PM15_OUT") or (f"/kaggle/working/{RES}" if KAGGLE else os.path.abspath(RES))
WORK = os.environ.get("PM15_WORK") or ("/tmp/pm15work" if KAGGLE else os.path.abspath("work"))
INPUT = os.environ.get("PM15_INPUT") or "/kaggle/input"
T0 = float(os.environ.get("PM15_T0", time.time()))
GUARD_H = float(os.environ.get("PM15_GUARD_H", "11.0"))
CACHE = f"{OUT}/cache"

# ---------------------------------------------------------------- fixed design constants (PREREGISTRATION.md)
SR, CLIP = 16000, 160000
N_MELS, N_FFT, HOP = 128, 1024, 512
N_FRAMES = CLIP // HOP + 1                                     # 313
DRAW_SEED = 20261212
BUDGETS = [8, 16, 32] if QUICK else [8, 16, 32, 64, 128, 256, 512]
NMAX = BUDGETS[-1]
N_HOLD = 50                                                    # size of the same-pool control set
SEEDS = [0, 1] if QUICK else list(range(10))
DRAWS = {"knn": 3 if QUICK else 20, "ae": 1 if QUICK else 2}   # draws per seed
ONE_COND_BUDGETS = [8, 16, 32] if QUICK else [8, 16, 32, 64]
AE_STEPS, AE_BS = (30 if QUICK else 2000), 256
ALPHA, FAR_MAX, P_DRAWS = 0.10, 0.20, 0.90
AUC_TOL, AUC_MIN, TPR_MIN = 0.02, 0.60, 0.50
KNN = ["stat", "panns", "clap"]
DETECTORS = ["stat", "ae", "panns", "clap"]
NAMES = {"stat": "STAT-kNN", "ae": "AE", "panns": "PANNs-kNN", "clap": "CLAP-kNN"}
EPS = 1e-9

Z_DG = "https://zenodo.org/records/6529888/files/{}?download=1"          # MIMII DG
Z_DC = "https://zenodo.org/records/6355122/files/{}?download=1"          # DCASE 2022 Task 2 development set
# type -> (role, url, zip name, MD5 published by Zenodo)
DOMAINS = {
    "fan": ("primary", Z_DG, "fan.zip", "a1a9b488934a82426bacc933d87aacde"),
    "gearbox": ("primary", Z_DG, "gearbox.zip", "c165dfef8c404256bd719c6fe1f7036f"),
    "bearing": ("primary", Z_DG, "bearing.zip", "6381a00f9efc0ced779c8ad847e4ff59"),
    "slider": ("primary", Z_DG, "slider.zip", "8c3a5466cf53e54872fd94998a67bfac"),
    "valve": ("primary", Z_DG, "valve.zip", "1da37b2e82942dfba720984541e2ef60"),
    "ToyCar": ("replication", Z_DC, "dev_ToyCar.zip", "1ccca43751353e516ee7d6d55457c705"),
    "ToyTrain": ("replication", Z_DC, "dev_ToyTrain.zip", "17e5b8cae15ccb630a5c533551bc93b5")}
if QUICK:
    DOMAINS = {"fan": DOMAINS["fan"]}
SECTIONS = ["00", "01"] if QUICK else ["00", "01", "02"]
# expected clips per section: (split, domain, label) -> count
EXPECT = {("train", "source", 0): 990, ("train", "target", 0): 10, ("test", "source", 0): 50, ("test", "source", 1): 50,
          ("test", "target", 0): 50, ("test", "target", 1): 50}
# The published bearing.zip (MD5 ok) lacks target training clip 0000 of section 01. Deviation D1; affects S4 only.
EXPECT_EXCEPT = {("bearing", "01", ("train", "target", 0)): 9}
QUICK_TAKE = {("train", "source", 0): NMAX + 60, ("train", "target", 0): 10, ("test", "source", 0): 50,
              ("test", "source", 1): 20, ("test", "target", 0): 20, ("test", "target", 1): 20}


def ensure_dirs():
    for d in (OUT, WORK, CACHE, f"{OUT}/runs", f"{WORK}/claims"):
        os.makedirs(d, exist_ok=True)


def hours():
    return (time.time() - T0) / 3600


def log(*a):
    s = time.strftime("%H:%M:%S") + f" [{hours():.2f}h] " + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(f"{OUT}/run_log.txt", "a", encoding="utf-8") as f:
        f.write(s + "\n")


def save_npy(path, x):
    with open(path + ".tmp", "wb") as f:
        np.save(f, x)
    os.replace(path + ".tmp", path)


# =====================================================================================================
# Data: whole zips from Zenodo, MD5 checked, deleted after feature extraction
# =====================================================================================================
NAME_RE = re.compile(r"/(train|test)/section_(\d\d)_(source|target)_(train|test)_(normal|anomaly)_(\d+)(.*)\.wav$")


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def download(url, path, want):
    import requests
    for k in range(6):
        if os.path.exists(path) and md5_of(path) == want:
            return
        try:   # Zenodo sometimes answers with an HTML page (rate limit)
            with requests.get(url, stream=True, timeout=600) as r:
                if r.status_code != 200 or "html" in r.headers.get("content-type", ""):
                    wait = r.headers.get("Retry-After", "60")
                    log(f"HTTP {r.status_code} for {url}; waiting")
                    time.sleep(float(wait) if wait.isdigit() else 60)
                    continue
                with open(path, "wb") as f:
                    for c in r.iter_content(1 << 22):
                        f.write(c)
        except Exception as e:
            log(f"download attempt {k + 1} failed: {e}"); time.sleep(30)
    if not (os.path.exists(path) and md5_of(path) == want):
        raise IOError(f"could not get a file with the published MD5 from {url}")


def decode_wav(b):
    from scipy.io import wavfile
    sr, x = wavfile.read(io.BytesIO(b))
    assert sr == SR and x.dtype == np.int16, f"unexpected wav format {sr} {x.dtype}"
    if x.ndim == 2:
        x = x[:, 0]
    assert abs(len(x) - CLIP) <= SR, f"clip length {len(x)}"     # 10 s clips; small differences padded or cut
    out = np.zeros(CLIP, np.int16); out[:min(CLIP, len(x))] = x[:CLIP]
    return out


def read_domain(dom):
    """Clip table and audio of one machine type, one block of rows per section. The text after the clip number in the
    file name holds the operating condition (attribute)."""
    role, tmpl, zname, md5 = DOMAINS[dom]
    path = f"{WORK}/{zname}"
    t = time.time(); download(tmpl.format(zname), path, md5)
    log(f"{dom}: {zname} {os.path.getsize(path) / 1e9:.2f} GB, MD5 ok, {(time.time() - t) / 60:.1f} min")
    with zipfile.ZipFile(path) as z:
        rows = []
        for name in z.namelist():
            m = NAME_RE.search("/" + name)
            if m and m.group(2) in SECTIONS:
                rows.append(dict(member=name, section=m.group(2), dd=m.group(3), split=m.group(1),
                                 label=int(m.group(5) == "anomaly"), number=int(m.group(6)), attr=m.group(7).strip("_")))
        assert rows, f"{dom}: no clip names matched the expected pattern in {zname}"
        key = ["section", "split", "dd", "label"]
        df = pd.DataFrame(rows).sort_values(key + ["number", "member"])          # sections must be contiguous (run_ae)
        n = df.groupby(key).size()
        for s in SECTIONS:
            for k, want in EXPECT.items():
                got = int(n.get((s,) + k, 0)); want = EXPECT_EXCEPT.get((dom, s, k), want)
                assert got == want, f"{dom} section {s} {k}: {got} clips, expected {want}"
        if QUICK:
            df = pd.concat([g.head(QUICK_TAKE[k[1:]]) for k, g in df.groupby(key)])
        df = df.reset_index(drop=True); df.insert(0, "idx", np.arange(len(df)))
        X = np.stack([decode_wav(z.read(m)) for m in df.member])
    return df, X, path


# =====================================================================================================
# Log-mel front end and frozen encoders. The functions from mel_fb to load_panns are copied from PM-05
# (pm05_asd.py), where they were checked on real clips.
# =====================================================================================================
def mel_fb(sr=SR, n_fft=N_FFT, n_mels=N_MELS, fmin=0.0, fmax=None):
    fmax = fmax or sr / 2
    hz2mel = lambda f: 2595 * np.log10(1 + f / 700.0); mel2hz = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = mel2hz(np.linspace(hz2mel(fmin), hz2mel(fmax), n_mels + 2))
    freqs = np.linspace(0, sr / 2, n_fft // 2 + 1); fb = np.zeros((n_mels, len(freqs)), np.float32)
    for m in range(n_mels):
        lo, c, hi = pts[m], pts[m + 1], pts[m + 2]
        fb[m] = np.maximum(0, np.minimum((freqs - lo) / (c - lo + 1e-9), (hi - freqs) / (hi - c + 1e-9)))
    return fb


def logmel_batch(x_int16, dev):
    import torch
    x = torch.as_tensor(x_int16, device=dev).float() / 32768.0
    S = torch.stft(x, N_FFT, HOP, window=torch.hann_window(N_FFT, device=dev), center=True, return_complex=True).abs() ** 2
    M = torch.matmul(torch.as_tensor(mel_fb(), device=dev), S)
    return 10 * torch.log10(M + 1e-10)                         # (B, 128, 313)


def cnn14_16k():
    """PANNs CNN14 (Kong et al. 2020), architecture re-written from qiuqiangkong/audioset_tagging_cnn (MIT licence).
    The STFT and mel kernels are loaded from the checkpoint itself (as torchlibrosa stores them), so torchlibrosa is
    not needed."""
    import torch, torch.nn as nn, torch.nn.functional as F

    class ConvBlock(nn.Module):
        def __init__(self, i, o):
            super().__init__()
            self.conv1 = nn.Conv2d(i, o, 3, 1, 1, bias=False); self.conv2 = nn.Conv2d(o, o, 3, 1, 1, bias=False)
            self.bn1 = nn.BatchNorm2d(o); self.bn2 = nn.BatchNorm2d(o)

        def forward(self, x, pool):
            x = F.relu_(self.bn2(self.conv2(F.relu_(self.bn1(self.conv1(x))))))
            return F.avg_pool2d(x, pool)

    class Cnn14(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv_real = nn.Parameter(torch.zeros(257, 1, 512), requires_grad=False)
            self.conv_imag = nn.Parameter(torch.zeros(257, 1, 512), requires_grad=False)
            self.melW = nn.Parameter(torch.zeros(257, 64), requires_grad=False)
            self.bn0 = nn.BatchNorm2d(64)
            ch = [1, 64, 128, 256, 512, 1024, 2048]
            self.blocks = nn.ModuleList([ConvBlock(ch[k], ch[k + 1]) for k in range(6)])
            self.fc1 = nn.Linear(2048, 2048)

        def forward(self, wav):                                # wav (B, T) float in [-1, 1], 16 kHz
            x = F.pad(wav[:, None, :], (256, 256), mode="reflect")
            re_, im = F.conv1d(x, self.conv_real, stride=160), F.conv1d(x, self.conv_imag, stride=160)
            x = (re_ ** 2 + im ** 2).transpose(1, 2)            # (B, frames, 257)
            x = 10 * torch.log10(torch.clamp(x @ self.melW, min=1e-10))[:, None]   # (B,1,frames,64)
            x = self.bn0(x.transpose(1, 3)).transpose(1, 3)
            for k, b in enumerate(self.blocks):
                x = b(x, (2, 2) if k < 5 else (1, 1))
            x = x.mean(3)
            x = x.max(2)[0] + x.mean(2)
            return F.relu_(self.fc1(x))                         # 2048-d embedding (eval mode: no dropout)

    m = Cnn14()
    return m


def load_panns(dev):
    import torch, requests
    p, want = f"{WORK}/Cnn14_16k_mAP=0.438.pth", "362fc5ff18f1d6ad2f6d464b45893f2c"
    url = "https://zenodo.org/records/3987831/files/Cnn14_16k_mAP%3D0.438.pth?download=1"
    for k in range(6):
        if os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == want:
            break
        try:   # Zenodo sometimes answers with an HTML page (rate limit): check type, size and MD5, retry
            with requests.get(url, stream=True, timeout=600) as r:
                ok = r.status_code == 200 and "html" not in r.headers.get("content-type", "")
                if ok:
                    with open(p, "wb") as f:
                        for c in r.iter_content(1 << 22):
                            f.write(c)
                else:
                    log(f"PANNs download: HTTP {r.status_code} {r.headers.get('content-type')}, retrying")
                    time.sleep(float(r.headers.get("Retry-After", 60)))
        except Exception as e:
            log(f"PANNs download failed ({e}), retrying"); time.sleep(30)
    md5 = hashlib.md5(open(p, "rb").read()).hexdigest()
    assert md5 == want, f"PANNs checkpoint MD5 mismatch {md5}"
    sd = torch.load(p, map_location="cpu", weights_only=False)["model"]
    new = {}
    for k, v in sd.items():
        k2 = (k.replace("spectrogram_extractor.stft.conv_real.weight", "conv_real")
               .replace("spectrogram_extractor.stft.conv_imag.weight", "conv_imag")
               .replace("logmel_extractor.melW", "melW"))
        k2 = re.sub(r"^conv_block(\d)\.", lambda m: f"blocks.{int(m.group(1)) - 1}.", k2)
        new[k2] = v
    m = cnn14_16k()
    missing, unexpected = m.load_state_dict(new, strict=False)
    assert not missing, f"PANNs missing keys {missing}"
    assert set(unexpected) <= {"fc_audioset.weight", "fc_audioset.bias"}, f"unexpected {unexpected}"
    log(f"PANNs CNN14-16k loaded (md5 ok)")
    return m.to(dev).eval()


def embed_panns(X):
    import torch
    model = load_panns(torch.device("cpu")); E = []
    with torch.no_grad():
        for a in range(0, len(X), 16):
            E.append(model(torch.as_tensor(X[a:a + 16] / 32768.0, dtype=torch.float32)).numpy())
            if a % 640 == 0:
                log(f"  panns {a}/{len(X)}")
    return np.concatenate(E).astype(np.float32)


def embed_clap(X):
    import torch
    from scipy.signal import resample_poly
    from transformers import ClapProcessor, ClapModel
    rid = "laion/clap-htsat-unfused"
    pr = ClapProcessor.from_pretrained(rid); model = ClapModel.from_pretrained(rid).eval(); E = []
    with torch.no_grad():
        for a in range(0, len(X), 16):
            w = [resample_poly(x / 32768.0, 3, 1).astype(np.float32) for x in X[a:a + 16]]     # 16 -> 48 kHz
            try:
                inp = pr(audio=w, sampling_rate=48000, return_tensors="pt")
            except TypeError:
                inp = pr(audios=w, sampling_rate=48000, return_tensors="pt")
            o = model.get_audio_features(**{k: v for k, v in inp.items() if k in ("input_features", "is_longer")})
            E.append((o.pooler_output if hasattr(o, "pooler_output") else o).numpy())   # transformers >= 5: an object
            if a % 640 == 0:
                log(f"  clap {a}/{len(X)}")
    return np.concatenate(E).astype(np.float32)


PARTS = ["clips.csv", "logmel.npy", "stat.npy", "emb_panns.npy", "emb_clap.npy"]


def have(dom, part):
    return os.path.exists(f"{CACHE}/{dom}_{part}")


def ready(dom):
    return all(have(dom, p) for p in PARTS)


def resume_from_input():
    """Copy features and finished jobs from an attached earlier output. Job json files come last: they mark a job as done."""
    n = 0
    ps = [p for s in ("cache", "runs") for p in glob.glob(f"{INPUT}/**/{RES}/{s}/*", recursive=True)]
    for p in sorted(ps, key=lambda p: p.endswith(".json")):
        dst = f"{OUT}/{os.path.basename(os.path.dirname(p))}/{os.path.basename(p)}"
        if not p.endswith(".tmp") and not os.path.exists(dst):
            shutil.copy(p, dst + ".tmp"); os.replace(dst + ".tmp", dst); n += 1
    for p in glob.glob(f"{INPUT}/**/{RES}/data_manifest.json", recursive=True)[:1]:
        if not os.path.exists(f"{OUT}/data_manifest.json"):
            shutil.copy(p, f"{OUT}/data_manifest.json")
    log(f"files resumed from an attached earlier output: {n}")


def prepare():
    import torch
    resume_from_input()
    mp = f"{OUT}/data_manifest.json"; man = json.load(open(mp)) if os.path.exists(mp) else {}
    for dom in DOMAINS:
        if ready(dom):
            log(f"{dom}: features already there"); continue
        if hours() > GUARD_H - 1.5:
            log(f"{dom}: not started, time guard; resume in a new session"); continue
        df, X, path = read_domain(dom); t = time.time()
        if not have(dom, "logmel.npy"):
            L = np.concatenate([logmel_batch(X[a:a + 64], torch.device("cpu")).numpy().astype(np.float16)
                                for a in range(0, len(X), 64)])
            assert L.shape == (len(X), N_MELS, N_FRAMES) and np.isfinite(L).all(), f"log-mel shape {L.shape}"
            save_npy(f"{CACHE}/{dom}_logmel.npy", L)
        else:
            L = np.load(f"{CACHE}/{dom}_logmel.npy")
        if not have(dom, "stat.npy"):
            parts = []
            for a in range(0, len(L), 256):
                b = L[a:a + 256].astype(np.float32); parts.append(np.concatenate([b.mean(2), b.std(2)], 1))
            save_npy(f"{CACHE}/{dom}_stat.npy", np.concatenate(parts))
        del L
        for name, f in (("emb_panns.npy", embed_panns), ("emb_clap.npy", embed_clap)):
            if not have(dom, name):
                E = f(X); assert E.ndim == 2 and len(E) == len(df) and np.isfinite(E).all(), f"{name}: {E.shape}"
                save_npy(f"{CACHE}/{dom}_{name}", E)
        df.to_csv(f"{CACHE}/{dom}_clips.csv.tmp", index=False)
        os.replace(f"{CACHE}/{dom}_clips.csv.tmp", f"{CACHE}/{dom}_clips.csv")
        conds = df[(df.split == "train") & (df.dd == "source")].groupby(["section", "attr"]).size()
        man[dom] = dict(zip=DOMAINS[dom][2], md5=DOMAINS[dom][3], clips=len(df), role=DOMAINS[dom][0],
                        sha256_int16=hashlib.sha256(X.tobytes()).hexdigest(),
                        source_train_conditions={f"{s}|{a}": int(v) for (s, a), v in conds.items()})
        json.dump(man, open(mp, "w"), indent=1)
        del X; os.remove(path)
        log(f"{dom}: {len(df)} clips, features done in {(time.time() - t) / 60:.1f} min")
    jobs = [dict(id=f"knn__{d}__{s}", kind="knn", dom=d, sec=s, seed=-1) for d in DOMAINS for s in SECTIONS]
    for role in ("primary", "replication"):                      # the confirmatory sections are finished first
        jobs += [dict(id=f"ae__{d}__{s}__s{k}", kind="ae", dom=d, sec=s, seed=k)
                 for k in SEEDS for d in DOMAINS if DOMAINS[d][0] == role for s in SECTIONS]
    json.dump(jobs, open(f"{OUT}/jobs.json", "w"), indent=0)
    log(f"{len(jobs)} jobs; types ready: {[d for d in DOMAINS if ready(d)]}")


# =====================================================================================================
# Draws, thresholds, metrics
# =====================================================================================================
def rng_for(*key):
    return np.random.default_rng([DRAW_SEED] + [zlib.crc32(str(k).encode()) for k in key])


def draw(dom, sec, seed, j, pool):
    """One enrolment: nested pool of NMAX clips, and the clips never used for enrolment in this draw."""
    p = rng_for(dom, sec, "draw", seed, j).permutation(pool)
    return p[:NMAX], p[NMAX:]


def conformal_thr(cal, alpha):
    m = len(cal); k = math.ceil((1 - alpha) * (m + 1) - EPS)
    return float(np.sort(cal)[k - 1]) if k <= m else math.inf


def gamma_thr(cal, alpha):
    """Percentile of a fitted gamma distribution, as in the DCASE baselines (location fixed at 0 for stability)."""
    from scipy import stats
    x = np.maximum(np.asarray(cal, float), 1e-12)
    if len(x) < 2 or x.std() < 1e-12:
        return float(x.max())
    try:
        a, _, sc = stats.gamma.fit(x, floc=0)
        t = float(stats.gamma.ppf(1 - alpha, a, scale=sc))
        return t if np.isfinite(t) else float(np.quantile(x, 1 - alpha))
    except Exception:
        return float(np.quantile(x, 1 - alpha))


def auc(neg, pos):
    d = np.asarray(pos)[:, None] - np.asarray(neg)[None]
    return float((d > 0).mean() + 0.5 * (d == 0).mean())


def pauc(neg, pos):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(np.r_[np.zeros(len(neg)), np.ones(len(pos))], np.r_[neg, pos], max_fpr=0.1))


def ranking_row(sc):
    return dict(auc_src=auc(sc["dep"], sc["an_src"]), auc_tgt=auc(sc["tgt"], sc["an_tgt"]), pauc_src=pauc(sc["dep"], sc["an_src"]))


def metric_row(sc, thr):
    """sc: dict of score arrays for the test sets. An infinite threshold never alarms (usable = 0)."""
    r = dict(usable=int(math.isfinite(thr)))
    for k in ("dep", "pool50", "poolall", "tgt"):
        if k in sc:
            r[f"far_{k}"] = float((sc[k] > thr).mean())
    r["tpr_src"] = float((sc["an_src"] > thr).mean()); r["tpr_tgt"] = float((sc["an_tgt"] > thr).mean())
    return r


def load_section(dom, sec):
    c = pd.read_csv(f"{CACHE}/{dom}_clips.csv", dtype={"section": str, "attr": str}, keep_default_na=False)
    c = c[c.section == sec]

    def g(split, dd, lab):
        return c[(c.split == split) & (c.dd == dd) & (c.label == lab)].idx.values
    return c, dict(pool=g("train", "source", 0), tgt10=g("train", "target", 0), dep=g("test", "source", 0),
                   an_src=g("test", "source", 1), tgt=g("test", "target", 0), an_tgt=g("test", "target", 1))


# =====================================================================================================
# kNN jobs: all budgets, seeds, draws and rules for one section
# =====================================================================================================
class KnnSpace:
    """Cosine distances within one section. STAT features are z-scored on the bank of each draw, embeddings are not."""
    def __init__(self, F, rows, zscore):
        self.pos = {int(i): k for k, i in enumerate(rows)}
        self.F = np.asarray(F[rows], np.float32); self.z = zscore
        if not zscore:
            U = self.F / (np.linalg.norm(self.F, axis=1, keepdims=True) + 1e-9); self.D = 1 - U @ U.T

    def at(self, idx):
        return np.array([self.pos[int(i)] for i in idx])

    def dist(self, bank):
        """Distance of every clip of the section to every bank clip."""
        b = self.at(bank)
        if not self.z:
            return self.D[:, b]
        mu, sd = self.F[b].mean(0), np.maximum(self.F[b].std(0), 0.1)        # floor 0.1 dB: tiny banks
        U = (self.F - mu) / sd; U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9
        return 1 - U @ U[b].T


def knn_eval(sp, clips_n, test, rules):
    """Split rules use clips_n[0::2] as bank and clips_n[1::2] for calibration. Rule 'loo' uses all clips for both; for
    STAT the z-scoring then includes the left-out clip, so 'loo' is only approximately conformal there."""
    out = []
    if any(r != "loo" for r in rules):
        near = sp.dist(clips_n[0::2]).min(1); cal = near[sp.at(clips_n[1::2])]
        sc = {k: near[sp.at(v)] for k, v in test.items()}; base = ranking_row(sc)
        thr = {"split": lambda: conformal_thr(cal, ALPHA), "split05": lambda: conformal_thr(cal, 0.05),
               "gamma": lambda: gamma_thr(cal, ALPHA), "quantile": lambda: float(np.quantile(cal, 1 - ALPHA))}
        out += [dict(rule=r, **base, **metric_row(sc, thr[r]())) for r in rules if r != "loo"]
    if "loo" in rules:
        D = sp.dist(clips_n); own = D[sp.at(clips_n)].copy(); np.fill_diagonal(own, np.inf)
        near = D.min(1); sc = {k: near[sp.at(v)] for k, v in test.items()}
        out.append(dict(rule="loo", **ranking_row(sc), **metric_row(sc, conformal_thr(own.min(1), ALPHA))))
    return out


def run_knn(job):
    dom, sec = job["dom"], job["sec"]; c, S = load_section(dom, sec)
    fixed = {k: S[k] for k in ("dep", "an_src", "tgt", "an_tgt")}; rows = []
    cond = c.set_index("idx")["attr"].loc[S["pool"]]
    # a condition qualifies if it has enough clips for the largest one-condition budget
    vals = [v for v, k in cond.value_counts().sort_index().items() if k >= ONE_COND_BUDGETS[-1]]
    for det in KNN:
        F = np.load(f"{CACHE}/{dom}_{'stat' if det == 'stat' else 'emb_' + det}.npy"); sp = KnnSpace(F, c.idx.values, det == "stat")
        for s in SEEDS:
            for j in range(DRAWS["knn"]):
                pool, rest = draw(dom, sec, s, j, S["pool"])
                test = dict(fixed, pool50=rest[:N_HOLD], poolall=rest)
                for n in BUDGETS:
                    rows += [dict(det=det, arm="main", n=n, seed=s, draw=j, **r)
                             for r in knn_eval(sp, pool[:n], test, ["split", "split05", "gamma", "quantile", "loo"])]
                if vals and cond.nunique() >= 2:                   # S3: clips from a single operating condition
                    g = rng_for(dom, sec, "cond", s, j); v = vals[g.integers(len(vals))]
                    p1 = g.permutation(cond.index.values[cond.values == v])
                    for n in ONE_COND_BUDGETS:
                        rows += [dict(det=det, arm="one_condition", n=n, seed=s, draw=j, **r)
                                 for r in knn_eval(sp, p1[:n], fixed, ["split"])]
                p10 = rng_for(dom, sec, "tgt", s, j).permutation(S["tgt10"])       # S4: 2 and 5 of the 10 target clips
                for n in (2, 5):
                    rows += [dict(det=det, arm="target10", n=n, seed=s, draw=j, **r) for r in knn_eval(sp, p10[:n], fixed, ["loo"])]
        rows += [dict(det=det, arm="target10", n=10, seed=0, draw=0, **r) for r in knn_eval(sp, S["tgt10"], fixed, ["loo"])]
    return rows, dict(n_conditions=int(cond.nunique()), conditions_used=len(vals))


# =====================================================================================================
# Autoencoder jobs (one section x one seed: all budgets, DRAWS['ae'] draws)
# =====================================================================================================
def fit_ae(L, bank, seed):
    import torch, torch.nn as nn
    torch.manual_seed(seed); D = N_MELS * 5

    def blk(i, o):
        return [nn.Linear(i, o), nn.BatchNorm1d(o), nn.ReLU()]
    net = nn.Sequential(*blk(D, 128), *blk(128, 128), *blk(128, 128), *blk(128, 128), *blk(128, 8),
                        *blk(8, 128), *blk(128, 128), *blk(128, 128), *blk(128, 128), nn.Linear(128, D))
    B = L[bank]; mu = B.mean((0, 2)).view(1, N_MELS, 1); sd = B.std((0, 2)).clamp_min(0.1).view(1, N_MELS, 1)
    B = (B - mu) / sd; g = torch.Generator().manual_seed(seed); ar = torch.arange(5)
    opt = torch.optim.Adam(net.parameters(), 1e-3)
    for _ in range(AE_STEPS):
        ci = torch.randint(0, len(B), (AE_BS,), generator=g); o = torch.randint(0, N_FRAMES - 4, (AE_BS,), generator=g)
        x = B[ci[:, None], :, o[:, None] + ar].reshape(AE_BS, D)                        # (batch, 5 frames, 128) flattened
        loss = ((net(x) - x) ** 2).mean(); opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
    net.eval()

    def score(idx):
        out = []
        with torch.no_grad():
            for a in range(0, len(idx), 16):
                b = idx[a:a + 16]
                v = ((L[b] - mu) / sd).unfold(2, 5, 1).permute(0, 2, 3, 1).reshape(-1, D)
                out.append(((net(v) - v) ** 2).mean(1).view(len(b), -1).mean(1).numpy())
        return np.concatenate(out)
    return score, float(loss.detach())


def run_ae(job):
    import torch
    torch.set_num_threads(1)
    dom, sec, s = job["dom"], job["sec"], job["seed"]; c, S = load_section(dom, sec); rows = []; losses = []
    lo = int(c.idx.min()); assert (c.idx.values == np.arange(lo, lo + len(c))).all()       # a section is one block of rows
    L = torch.as_tensor(np.load(f"{CACHE}/{dom}_logmel.npy", mmap_mode="r")[lo:lo + len(c)].astype(np.float32))
    for j in range(DRAWS["ae"]):
        pool, rest = draw(dom, sec, s, j, S["pool"])
        test = {k: S[k] for k in ("dep", "an_src", "tgt", "an_tgt")}; test["pool50"] = rest[:N_HOLD]
        for n in BUDGETS:
            score, l = fit_ae(L, pool[:n][0::2] - lo, int(rng_for(dom, sec, "ae", s, j, n).integers(2 ** 31))); losses.append(l)
            cal = score(pool[:n][1::2] - lo); sc = {k: score(v - lo) for k, v in test.items()}; base = ranking_row(sc)
            for r, t in (("split", conformal_thr(cal, ALPHA)), ("split05", conformal_thr(cal, 0.05)), ("gamma", gamma_thr(cal, ALPHA)),
                         ("quantile", float(np.quantile(cal, 1 - ALPHA)))):
                rows.append(dict(det="ae", arm="main", n=n, seed=s, draw=j, rule=r, **base, **metric_row(sc, t)))
    return rows, dict(final_loss=losses)


def worker(k):
    jobs = json.load(open(f"{OUT}/jobs.json"))
    for j in jobs:
        if os.path.exists(f"{OUT}/runs/{j['id']}.json") or not ready(j["dom"]):
            continue
        if hours() > GUARD_H:
            log(f"worker {k}: time guard reached"); return
        try:
            os.close(os.open(f"{WORK}/claims/{j['id']}", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError:
            continue
        t = time.time()
        try:
            rows, info = run_knn(j) if j["kind"] == "knn" else run_ae(j)
            R = pd.DataFrame(rows); R.insert(0, "sec", j["sec"]); R.insert(0, "dom", j["dom"])
            R.to_csv(f"{OUT}/runs/{j['id']}.csv.gz", index=False)
            # the json is written last: it marks the job as finished
            with open(f"{OUT}/runs/{j['id']}.json.tmp", "w") as f:
                json.dump(dict(j, minutes=(time.time() - t) / 60, rows=len(R), **info), f)
            os.replace(f"{OUT}/runs/{j['id']}.json.tmp", f"{OUT}/runs/{j['id']}.json")
            log(f"DONE {j['id']} {len(R)} rows in {(time.time() - t) / 60:.1f} min")
        except Exception:
            log(f"worker {k} FAILED {j['id']}\n" + traceback.format_exc())
            open(f"{WORK}/claims/{j['id']}.failed", "w").close()
    log(f"worker {k}: nothing left to claim")


# =====================================================================================================
# Statistics (PREREGISTRATION sections 6-8)
# =====================================================================================================
def first_ok(ok):
    """Grid index of the smallest budget from which the criterion holds at every larger budget; len(ok) if never."""
    i = len(ok)
    while i > 0 and ok[i - 1]:
        i -= 1
    return i


def wilcoxon_exact(d, alternative="two-sided"):
    """Exact signed-rank test; zeros dropped, average ranks for ties, null built by enumeration of the sign flips."""
    from scipy.stats import rankdata
    d = np.asarray(d, float); d = d[np.isfinite(d) & (np.abs(d) > 1e-12)]
    if len(d) == 0:
        return 1.0, 0
    r = np.rint(2 * rankdata(np.round(np.abs(d), 10))).astype(int); W = int(r[d > 0].sum())
    f = np.zeros(r.sum() + 1); f[0] = 1.0
    for x in r:
        g = f * 0.5; g[x:] += 0.5 * f[:len(f) - x]; f = g
    up, lo = f[W:].sum(), f[:W + 1].sum()
    p = up if alternative == "greater" else 2 * min(up, lo)
    return float(min(1.0, p)), len(d)


def holm(p):
    p = np.asarray(p, float); m = len(p); order = np.argsort(p); adj = np.empty(m); run = 0
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def boot_ci(x, B=10000, seed=0):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2:
        return np.nan, np.nan
    m = np.random.default_rng(seed).choice(x, (B, len(x))).mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def type_signflip(D):
    """Two-sided exact sign-flip test on the means per machine type (sensitivity only)."""
    v = D.groupby("dom")["d"].mean().values
    if len(v) < 2:
        return np.nan, len(v)
    flips = 1 - 2 * ((np.arange(2 ** len(v))[:, None] >> np.arange(len(v))) & 1)
    return float((np.abs((flips * v).mean(1)) >= abs(v.mean()) - 1e-12).mean()), len(v)


def curves(R, rule="split", far_max=FAR_MAX):
    """Section x detector x budget means over draws. An unusable alarm counts as not reliable and detects nothing."""
    g = R[(R.arm == "main") & (R.rule == rule)].copy()
    g["ok"] = ((g.usable == 1) & (g.far_dep <= far_max + EPS)).astype(float)
    g["ok_pool"] = ((g.usable == 1) & (g.far_pool50 <= far_max + EPS)).astype(float)
    cols = ["ok", "ok_pool", "usable", "far_dep", "far_pool50", "far_poolall", "far_tgt", "tpr_src", "tpr_tgt", "auc_src", "auc_tgt", "pauc_src"]
    return g.groupby(["role", "dom", "sec", "det", "n"])[cols].mean().reset_index()


def requirements(C, auc_tol=AUC_TOL):
    out = []
    for (role, dom, sec, det), g in C.groupby(["role", "dom", "sec", "det"]):
        g = g.set_index("n").reindex(BUDGETS); a = g.auc_src.values
        if np.isnan(a).any():
            continue
        al = g.ok.values >= P_DRAWS - EPS; rk = a >= max(a[-1] - auc_tol, AUC_MIN) - EPS; fu = al & (g.tpr_src.values >= TPR_MIN - EPS)
        ia, ir, iu = first_ok(al), first_ok(rk), first_ok(fu)
        out.append(dict(role=role, dom=dom, sec=sec, det=det, i_alarm=ia, i_rank=ir, i_full=iu, d=ia - ir, auc_max=a[-1],
                        far_gap=g.far_dep.values[-1] - g.far_pool50.values[-1]))
    return pd.DataFrame(out, columns=["role", "dom", "sec", "det", "i_alarm", "i_rank", "i_full", "d", "auc_max", "far_gap"])


def lab(i):
    return str(BUDGETS[int(i)]) if i < len(BUDGETS) else f">{NMAX}"


def test_table(Q, col, alternative):
    out = []
    for det in DETECTORS:
        x = Q[Q.det == det][col].values.astype(float)
        if not len(x):
            continue
        p, nz = wilcoxon_exact(x, alternative); lo, hi = boot_ci(x)
        out.append(dict(detector=NAMES[det], sections=len(x), non_zero=nz, mean=x.mean(), ci_lo=lo, ci_hi=hi,
                        positive=int((x > 0).sum()), negative=int((x < 0).sum()), p=p))
    T = pd.DataFrame(out, columns=["detector", "sections", "non_zero", "mean", "ci_lo", "ci_hi", "positive", "negative", "p"])
    T["p_holm"] = holm(T.p)
    return T


def h1_verdict(T):
    s = T.p_holm < 0.05; up, dn = int((s & (T["mean"] > 0)).sum()), int((s & (T["mean"] < 0)).sum())
    if up >= 3:
        return f"setting the alarm is the bottleneck ({up}/4 detectors)"
    if dn >= 3:
        return f"ranking is the bottleneck ({dn}/4 detectors)"
    return f"depends on the detector (alarm {up}, ranking {dn} of 4)" if up + dn else "no difference shown"


def iid_reference(nsim=2000, seed=1):
    """Exchangeable clips: P(FAR <= limit) by budget (Beta law), and the n_alarm this study would report under that
    null with 50 fixed test clips and the planned number of draws (Monte Carlo)."""
    from scipy.stats import beta
    rows = []
    for n in BUDGETS:
        m = n // 2; k = math.ceil((1 - ALPHA) * (m + 1) - EPS)
        rows.append(dict(n=n, calibration_clips=m, usable=k <= m, mean_far=(m + 1 - k) / (m + 1) if k <= m else np.nan,
                         p_far_ok=float(beta.cdf(FAR_MAX, m + 1 - k, k)) if k <= m else 0.0))
    g = np.random.default_rng(seed); sim = {}; nsim = nsim // 20 if QUICK else nsim
    for kind, nd in (("kNN, 200 draws", 200), ("AE, 20 draws", 20)):
        got = np.zeros(len(BUDGETS) + 1)
        for _ in range(nsim):
            pool, test = g.random(990), np.sort(g.random(50)); ok = np.zeros((nd, len(BUDGETS)))
            for d in range(nd):
                p = g.permutation(pool)[:NMAX]
                for i, n in enumerate(BUDGETS):
                    t = conformal_thr(p[:n][1::2], ALPHA)
                    ok[d, i] = math.isfinite(t) and (50 - np.searchsorted(test, t, "right")) / 50 <= FAR_MAX + EPS
            got[first_ok(ok.mean(0) >= P_DRAWS - EPS)] += 1
        sim[kind] = got / got.sum()
    return pd.DataFrame(rows), pd.DataFrame(sim, index=["n_alarm=" + lab(i) for i in range(len(BUDGETS) + 1)]).T


def md(df, index=False):
    try:
        return df.to_markdown(floatfmt=".4g", index=index)
    except ImportError:
        return "```\n" + df.to_string(index=index) + "\n```"


def load_runs():
    fs = [p[:-5] + ".csv.gz" for p in sorted(glob.glob(f"{OUT}/runs/*.json"))]
    if not fs:
        sys.exit("no finished jobs to analyse")
    R = pd.concat([pd.read_csv(f, dtype={"sec": str}) for f in fs], ignore_index=True)
    R["role"] = R.dom.map({d: v[0] for d, v in DOMAINS.items()})
    for c in ("far_pool50", "far_poolall"):                      # absent when only some job kinds have finished
        if c not in R:
            R[c] = np.nan
    return R, len(fs)


def complete_only(R):
    """Keep only section x detector cells with every planned draw at every budget (AE needs all its seeds)."""
    n = R[(R.arm == "main") & (R.rule == "split")].groupby(["dom", "sec", "det"]).size()
    bad = [k for k, v in n.items() if v != len(SEEDS) * DRAWS["ae" if k[2] == "ae" else "knn"] * len(BUDGETS)]
    if bad:
        R = R[[t not in set(bad) for t in zip(R.dom, R.sec, R.det)]]
    return R, bad


def analyse():
    R, nruns = load_runs(); njobs = len(json.load(open(f"{OUT}/jobs.json"))); R, bad = complete_only(R)
    A = f"{OUT}/analysis"; os.makedirs(A, exist_ok=True); os.makedirs(f"{OUT}/figures", exist_ok=True)
    C = curves(R); Q = requirements(C); C.to_csv(f"{A}/curves_split.csv", index=False)
    for k in ("alarm", "rank", "full"):
        Q[f"n_{k}"] = Q[f"i_{k}"].map(lab)
    Q.to_csv(f"{A}/requirements.csv", index=False); P = Q[Q.role == "primary"]
    need = sum(v[0] == "primary" for v in DOMAINS.values()) * len(SECTIONS)
    full = all((P.det == d).sum() == need for d in DETECTORS) and not QUICK
    L = ["# PM-15 results summary (auto-generated; check numbers against analysis/*.csv)\n"]
    if QUICK:
        L.append("**QUICK MODE: a check of the code, not a result.**\n")
    L.append(f"Jobs finished: {nruns} of {njobs}. Incomplete section x detector cells left out: {len(bad)}.\n")
    if not full:
        L.append("**INCOMPLETE: the primary sections are not finished for all detectors. Do not interpret H1 or H2.**\n")
    na = "not evaluated (incomplete)"
    # ---- H1, H2
    h1 = test_table(P, "d", "two-sided"); h1.to_csv(f"{A}/h1.csv", index=False)
    L.append("## H1 (primary): n_alarm against n_rank, in grid steps (log2); positive = the alarm needs more clips\n" + md(h1)
             + f"\n\nVerdict by the fixed rule: **{h1_verdict(h1) if full else na}**\n")
    h2 = test_table(P, "far_gap", "greater"); h2.to_csv(f"{A}/h2.csv", index=False)
    sup = int(((h2.p_holm < 0.05) & (h2["mean"] > 0)).sum())
    L.append(f"## H2: deployment minus same-pool false-alarm rate at n = {NMAX} (one-sided)\n" + md(h2)
             + f"\n\nSignificant for {sup}/4 detectors; H2 supported if >= 3: **{(sup >= 3) if full else na}**\n")
    # ---- distributions of the required budget and S1
    s1 = []
    for (role, det), g in Q.groupby(["role", "det"]):
        for k, name in (("alarm", "alarm-reliable"), ("rank", "ranking-ready"), ("full", "fully reliable")):
            row = dict(role=role, criterion=name, detector=NAMES[det], sections=len(g))
            row.update({f"n<={b}": float((g[f"i_{k}"] <= i).mean()) for i, b in enumerate(BUDGETS)}); s1.append(row)
    s1 = pd.DataFrame(s1); s1.to_csv(f"{A}/s1_share_of_sections.csv", index=False)
    L.append("## S1: share of sections that meet each criterion with at most n clips\n" + md(s1) + "\n")
    for k, name in (("alarm", "n_alarm"), ("rank", "n_rank"), ("full", "n* (fully reliable)")):
        W = Q.assign(section=Q.dom + " " + Q.sec, detector=Q.det.map(NAMES)).pivot(index="section", columns="detector", values=f"n_{k}")
        L.append(f"## Required clips per section: {name}\n" + md(W.reset_index()) + "\n")
    # ---- mean curves
    cm = C.groupby(["role", "det", "n"])[["usable", "ok", "ok_pool", "far_dep", "far_pool50", "far_tgt", "tpr_src", "tpr_tgt", "auc_src", "auc_tgt"]].mean().reset_index()
    cm.to_csv(f"{A}/curves_mean.csv", index=False)
    L.append("## Mean curves over sections (split conformal, alpha = 0.10; false-alarm rates count an unusable alarm as 0)\n" + md(cm) + "\n")
    # ---- S2
    ref, sim = iid_reference(); ref.to_csv(f"{A}/s2_iid_theory.csv", index=False); sim.to_csv(f"{A}/s2_iid_simulated_n_alarm.csv")
    L.append("## S2: what exchangeable clips would give\n" + md(ref) + "\n\nShare of simulated sections by n_alarm under that null:\n\n" + md(sim, index=True) + "\n")
    # ---- S3: both arms averaged per section first, then compared
    X = R[(R.rule == "split") & R.arm.isin(["main", "one_condition"])]
    M = X.groupby(["role", "dom", "sec", "det", "n", "arm"])[["far_dep", "auc_src"]].mean().reset_index()
    J = M[M.arm == "one_condition"].merge(M[M.arm == "main"], on=["role", "dom", "sec", "det", "n"], suffixes=("_one", "_all"))
    rows = []
    for (role, det, n), g in J.groupby(["role", "det", "n"]):
        df_, da = g.far_dep_one - g.far_dep_all, g.auc_src_one - g.auc_src_all; f, a = boot_ci(df_), boot_ci(da)
        rows.append(dict(role=role, detector=NAMES[det], n=n, sections=len(g), d_far=df_.mean(), far_lo=f[0], far_hi=f[1], d_auc=da.mean(), auc_lo=a[0], auc_hi=a[1]))
    if rows:
        s3 = pd.DataFrame(rows); s3.to_csv(f"{A}/s3_one_condition.csv", index=False)
        L.append("## S3: one operating condition minus all conditions, same n (below n = 32 the alarm is unusable in both)\n" + md(s3) + "\n")
    else:
        L.append("S3: no section has two or more operating conditions in its file names.\n")
    # ---- S4
    t = R[R.arm == "target10"].groupby(["role", "dom", "sec", "det", "n"])[["usable", "far_tgt", "tpr_tgt", "auc_tgt"]].mean().reset_index()
    t = t.groupby(["role", "det", "n"])[["usable", "far_tgt", "tpr_tgt", "auc_tgt"]].mean().reset_index(); t.to_csv(f"{A}/s4_target_clips.csv", index=False)
    L.append("## S4: only target-domain clips as enrolment, tested on the shifted set (leave-one-out threshold)\n" + md(t) +
             "\n\nn = 10 means all target-domain training clips: 10 per section, but 9 in bearing section 01 (DEVIATIONS.md, D1).\n")
    # ---- S5
    from scipy.stats import friedmanchisquare
    for n in sorted({32, NMAX}):
        W = C[(C.role == "primary") & (C.n == n)].pivot_table(index=["dom", "sec"], columns="det", values="auc_src").dropna()
        if W.shape[1] == 4 and len(W) >= 3:
            fr = friedmanchisquare(*[W[c] for c in W]); rk = W.rank(axis=1, ascending=False).mean().rename(NAMES).round(2).to_dict()
            L.append(f"S5, AUC at n = {n}: Friedman p = {fr.pvalue:.3g}; mean ranks (1 = best) {rk}; Nemenyi CD = {2.569 * math.sqrt(20 / (6 * len(W))):.2f}.\n")
    # ---- S6 and the fixed sensitivity list
    S = []

    def add(name, q, col="d", alt="two-sided"):
        T = test_table(q, col, alt)
        if len(T):
            T.insert(0, "analysis", name); S.append(T)
    rep = Q[Q.role == "replication"]
    add("S6 H1, replication sections (toys)", rep); add("S6 H2, replication sections (toys)", rep, "far_gap", "greater")
    add("H1, all sections", Q)
    for tol in (0.01, 0.05):
        add(f"H1, AUC tolerance {tol}", requirements(C[C.role == "primary"], tol))
    RP = R[R.role == "primary"]
    for f in (0.15, 0.25):
        add(f"H1, FAR limit {f}", requirements(curves(RP, far_max=f)))
    add("H1, sections with AUC(max) >= 0.60", P[P.auc_max >= AUC_MIN])
    for rule, f in (("loo", FAR_MAX), ("gamma", FAR_MAX), ("quantile", FAR_MAX), ("split05", 0.10)):
        add(f"H1, threshold rule {rule}, FAR limit {f}", requirements(curves(RP, rule, f)))
    if S:
        S = pd.concat(S, ignore_index=True); S.to_csv(f"{A}/sensitivity.csv", index=False)
        L.append("## S6 and H1 sensitivity (fixed list; Holm within each analysis)\n" + md(S) + "\n")
    cl = [dict(detector=NAMES[d], **dict(zip(("p_two_sided_uncorrected", "types"), type_signflip(Q[Q.det == d])))) for d in DETECTORS if (Q.det == d).any()]
    if cl:
        L.append("Type-level sign flip (cannot reach 0.05 after Holm by design; shown uncorrected)\n\n" + md(pd.DataFrame(cl)) + "\n")
    info = pd.DataFrame([json.load(open(f)) for f in glob.glob(f"{OUT}/runs/*.json")])
    L.append("## Compute (minutes per job)\n" + md(info.groupby("kind")["minutes"].agg(["count", "mean", "max", "sum"]).reset_index()) + "\n")
    open(f"{OUT}/SUMMARY.md", "w", encoding="utf-8").write("\n".join(L)); log("analysis written to SUMMARY.md")
    try:
        figures(C, Q)
    except Exception:
        log("figures failed\n" + traceback.format_exc())


def figures(C, Q):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    col = dict(zip(DETECTORS, ("#0072B2", "#D55E00", "#009E73", "#CC79A7"))); mk = dict(zip(DETECTORS, "osD^")); P = C[C.role == "primary"]

    def n_axis(a):
        a.set_xscale("log", base=2); a.set_xticks(BUDGETS); a.set_xticklabels(BUDGETS); a.set_xlabel("Normal clips n")
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
    for a, c, t in zip(ax, ("auc_src", "ok", "tpr_src"), ("AUC", "Share of draws with a reliable alarm", "Detection rate at the alarm threshold")):
        for d in DETECTORS:
            g = P[P.det == d].groupby("n")[c].mean()
            if len(g):
                a.plot(g.index, g.values, marker=mk[d], color=col[d], label=NAMES[d], lw=1.5, ms=4)
        n_axis(a); a.set_title(t, fontsize=9)
    ax[1].axhline(P_DRAWS, color="0.4", lw=0.8, ls="--"); ax[0].legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(f"{OUT}/figures/fig1_curves.png", dpi=300); plt.close(fig)
    fig, ax = plt.subplots(figsize=(5, 3.6))
    for d in DETECTORS:
        for c, ls in (("far_dep", "-"), ("far_pool50", ":")):
            g = P[(P.det == d) & (P.usable > 0)].groupby("n")[c].mean()
            if len(g):
                ax.plot(g.index, g.values, ls=ls, color=col[d], marker=mk[d], ms=4, lw=1.5, label=NAMES[d] if ls == "-" else None)
    ax.axhline(ALPHA, color="0.4", lw=0.8, ls="--"); n_axis(ax); ax.set_ylabel("False-alarm rate"); ax.legend(fontsize=7, frameon=False)
    ax.set_title("Solid: released test clips. Dotted: unused clips of the same pool", fontsize=8)
    fig.tight_layout(); fig.savefig(f"{OUT}/figures/fig2_false_alarms.png", dpi=300); plt.close(fig)
    q = Q.assign(section=Q.dom + " " + Q.sec); order = list(dict.fromkeys(q.sort_values(["role", "dom", "sec"]).section))
    fig, ax = plt.subplots(1, 3, figsize=(10, 0.28 * len(order) + 1.6), sharey=True)
    for a, k, t in zip(ax, ("rank", "alarm", "full"), ("ranking-ready", "alarm-reliable", "fully reliable")):
        M = q.pivot(index="section", columns="det", values=f"i_{k}").reindex(index=order, columns=DETECTORS).values.astype(float)
        a.imshow(M, cmap="cividis_r", vmin=0, vmax=len(BUDGETS), aspect="auto")
        for i in range(len(order)):
            for j in range(len(DETECTORS)):
                if np.isfinite(M[i, j]):
                    a.text(j, i, lab(M[i, j]), ha="center", va="center", fontsize=6, color="w" if M[i, j] > len(BUDGETS) / 2 else "k")
        a.set_xticks(range(len(DETECTORS))); a.set_xticklabels([NAMES[d] for d in DETECTORS], rotation=35, ha="right", fontsize=7); a.set_title(t, fontsize=9)
    ax[0].set_yticks(range(len(order))); ax[0].set_yticklabels(order, fontsize=7)
    fig.tight_layout(); fig.savefig(f"{OUT}/figures/fig3_required_clips.png", dpi=300); plt.close(fig)


# =====================================================================================================
def selftest():
    from scipy import stats
    x = np.arange(1, 17) / 100.0
    assert conformal_thr(x, 0.1) == x[15] and conformal_thr(x[:8], 0.1) == math.inf and conformal_thr(x[:9], 0.1) == x[8]
    assert first_ok([0, 1, 0, 1, 1]) == 3 and first_ok([1, 1]) == 0 and first_ok([1, 0]) == 2
    g = np.random.default_rng(0); d = g.normal(0.4, 1, 12)
    for alt in ("two-sided", "greater"):
        assert abs(wilcoxon_exact(d, alt)[0] - stats.wilcoxon(d, alternative=alt, method="exact").pvalue) < 1e-9
    assert abs(wilcoxon_exact(np.ones(8))[0] - 2 / 2 ** 8) < 1e-12 and wilcoxon_exact([0, 0]) == (1.0, 0)   # ties, zeros
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert auc([0, 1], [2, 3]) == 1 and auc([1], [1]) == 0.5
    far = [np.mean(g.random(400) > conformal_thr(g.random(64), 0.1)) for _ in range(2000)]
    assert abs(np.mean(far) - 6 / 65) < 0.01                                                              # mean of the Beta law
    sp = KnnSpace(g.normal(size=(40, 6)), np.arange(40), True); near = sp.dist(np.arange(8)).min(1)
    assert np.allclose(near[:8], 0, atol=1e-5) and (near[8:] > 1e-5).all()                                # a bank clip is its own neighbour
    a, b = draw("fan", "00", 0, 0, np.arange(990)), draw("fan", "00", 0, 0, np.arange(990))
    assert (a[0] == b[0]).all() and len(a[0]) == NMAX and not set(a[0]) & set(a[1])                       # repeatable, disjoint
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--worker", type=int); ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    else:
        ensure_dirs()
    if a.prepare:
        prepare()
    if a.worker is not None:
        worker(a.worker)
    if a.analyse:
        analyse()
