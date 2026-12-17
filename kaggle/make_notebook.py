"""Build pm15_kaggle.ipynb (Kaggle CPU session, no GPU) from ../code/pm15.py.
Run: python make_notebook.py            full run (QUICK = False)
     python make_notebook.py --quick    same notebook with QUICK = True (code check only)
Rebuild after editing the script."""
import os, sys, nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
QUICK = "--quick" in sys.argv
pm15 = open(os.path.join(HERE, "..", "code", "pm15.py"), encoding="utf-8").read()
nb = nbf.v4.new_notebook(); C = nb.cells
C.append(nbf.v4.new_markdown_cell("""# PM-15: how many normal clips does a new machine need before its sound alarm is reliable? (MIMII DG)

Pre-specified analysis plan: `PREREGISTRATION.md` (fixed 12 Dec 2026). **Settings:** Accelerator **None (CPU)**, Internet **On**. No dataset input is needed:
the audio comes from Zenodo (MD5 checked, about 6.2 GB, deleted after feature extraction).

`QUICK = True` is a check of the code on one machine type with tiny budgets. Its output is never a result.

Run all cells (Save Version → Save & Run All). If a session stops early, add this notebook's own output as an input and run again: finished features and jobs are skipped."""))
C.append(nbf.v4.new_code_cell(f"QUICK = {QUICK}"))
C.append(nbf.v4.new_code_cell("""!pip install -q tabulate
import os, sys, time, json, glob, zipfile, subprocess
RES = "results_quick" if QUICK else "results"; OUT = f"/kaggle/working/{RES}"; WORK = "/tmp/pm15work"
os.environ.update(PM15_T0=str(time.time()), PM15_QUICK="1" if QUICK else "0", PM15_OUT=OUT, PM15_WORK=WORK)   # the 11 h guard counts from here
os.makedirs(f"{OUT}/runs", exist_ok=True)
import numpy, scipy, pandas, sklearn, torch, transformers
VER = {m.__name__: m.__version__ for m in (numpy, scipy, pandas, sklearn, torch, transformers)}
json.dump(dict(VER, cpus=os.cpu_count()), open(f"{OUT}/versions.json", "w")); print(VER, "| CPUs", os.cpu_count())"""))
C.append(nbf.v4.new_code_cell("%%writefile /kaggle/working/pm15.py\n" + pm15))
C.append(nbf.v4.new_code_cell("""SCRIPT = "/kaggle/working/pm15.py"; os.chdir("/kaggle/working")
subprocess.run([sys.executable, SCRIPT, "--selftest"], check=True)"""))
C.append(nbf.v4.new_code_cell("""# Resume from an attached earlier output (if any), then downloads and features. The longest stage: see HOW_TO_RUN.md
# A failure here is reported, no jobs start, and the finished features stay in the output for a resume session.
PREP_OK = subprocess.run([sys.executable, SCRIPT, "--prepare"]).returncode == 0
if not PREP_OK:
    print("PREPARE FAILED: see the traceback above. No jobs are started; finished features stay in the output for a resume.")
MAN = json.load(open(f"{OUT}/data_manifest.json")) if os.path.exists(f"{OUT}/data_manifest.json") else {}
for d, v in MAN.items():
    print(d, v["clips"], "clips |", len(v["source_train_conditions"]), "section x condition groups:", dict(list(v["source_train_conditions"].items())[:6]))"""))
C.append(nbf.v4.new_markdown_cell("Check: 3,600 clips per machine type (full run; 3,599 for bearing, see DEVIATIONS.md D1). The conditions should look like machine settings, not like running numbers. If not, stop: analysis S3 would be meaningless."))
C.append(nbf.v4.new_code_cell("""env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
N = max(1, min(4, os.cpu_count() or 1))
procs = [subprocess.Popen([sys.executable, SCRIPT, "--worker", str(k)], env=env,
                          stdout=open(f"{OUT}/stdout_w{k}.txt", "a"), stderr=subprocess.STDOUT) for k in range(N if PREP_OK else 0)]
jobs = json.load(open(f"{OUT}/jobs.json")) if PREP_OK else []; last = 0
while any(p.poll() is None for p in procs):
    time.sleep(10)
    if time.time() - last > 300:
        last = time.time(); print(time.strftime("%H:%M"), f"jobs {len(glob.glob(f'{OUT}/runs/*.json'))}/{len(jobs)}", flush=True)
print("".join(open(f"{OUT}/run_log.txt", encoding="utf-8").readlines()[-12:]))
print("worker exit codes:", [p.returncode for p in procs])
print("FAILED jobs:", [os.path.basename(f) for f in glob.glob(f"{WORK}/claims/*.failed")] or "none")
print("finished", len(glob.glob(f"{OUT}/runs/*.json")), "of", len(jobs), "jobs")"""))
C.append(nbf.v4.new_code_cell("""# The zip holds everything except the 2 GB feature cache, which stays in the output for a resume session
def make_zip():
    with zipfile.ZipFile(f"/kaggle/working/{RES}_pm15.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in glob.glob(f"{OUT}/**/*", recursive=True):
            if os.path.isfile(p) and not p.startswith(f"{OUT}/cache/"):
                z.write(p, os.path.relpath(p, "/kaggle/working"))
make_zip()                                           # saved once before the analysis, in case that stage fails
AN_OK = PREP_OK and subprocess.run([sys.executable, SCRIPT, "--analyse"]).returncode == 0; make_zip()
from IPython.display import Markdown, Image, display
if AN_OK:
    display(Markdown(open(f"{OUT}/SUMMARY.md", encoding="utf-8").read()))
print("STAGES: prepare", "ok" if PREP_OK else "FAILED", "| analysis", "ok" if AN_OK else "FAILED or skipped")
for p in sorted(glob.glob(f"{OUT}/figures/*.png")):
    display(Image(p, width=900))
print(f"Download {RES}_pm15.zip from the Output tab and send it back.")"""))
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.metadata["kaggle"] = {"accelerator": "none", "isInternetEnabled": True, "isGpuEnabled": False}
nbf.validate(nb)
nbf.write(nb, os.path.join(HERE, "pm15_kaggle.ipynb"))
print("wrote pm15_kaggle.ipynb with", len(C), "cells, QUICK =", QUICK)
