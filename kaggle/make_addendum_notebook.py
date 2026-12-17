"""Build push_addendum/pm15_addendum.ipynb (Kaggle CPU, no internet, no GPU) from ../code/pm15.py and ../code/pm15b.py. Plan: ../ADDENDUM_PLAN.md"""
import os, json, nbformat as nbf
H = os.path.dirname(os.path.abspath(__file__)); D = f"{H}/push_addendum"; rd = lambda f: open(f"{H}/../code/{f}", encoding="utf-8").read()
nb = nbf.v4.new_notebook(); C = nb.cells
C.append(nbf.v4.new_markdown_cell("# PM-15: additional post-hoc analysis (A1 to A6)\nPlan: `ADDENDUM_PLAN.md` (13 Dec 2026). Uses the saved features of the finished PM-15 run. CPU, no training, no audio download."))
C.append(nbf.v4.new_code_cell("import os\nos.makedirs('/kaggle/working/code', exist_ok=True); os.makedirs('/kaggle/working/addendum', exist_ok=True)"))
for f in ("pm15.py", "pm15b.py"):
    C.append(nbf.v4.new_code_cell(f"%%writefile /kaggle/working/code/{f}\n" + rd(f)))
C.append(nbf.v4.new_code_cell("""import glob, subprocess, sys
S = "/kaggle/working/code/pm15b.py"
hit = glob.glob("/kaggle/input/**/results/cache/fan_logmel.npy", recursive=True); print(hit)
assert hit, "saved features not found in the input"
cache = os.path.dirname(hit[0]); ana = os.path.join(os.path.dirname(cache), "analysis"); print(os.listdir(ana), os.cpu_count(), "CPUs")
subprocess.run([sys.executable, S, "--selftest"], check=True)"""))
C.append(nbf.v4.new_code_cell("""p = subprocess.Popen([sys.executable, S, cache, ana, "/kaggle/working/addendum"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="", flush=True)
assert p.wait() == 0, "run failed"
import pandas as pd
for k in ("check", "a1", "a1_spread", "a2", "a3", "a4", "a5"):
    print("\\n==", k); print(pd.read_csv(f"/kaggle/working/addendum/{k}.csv").round(3).to_string())"""))
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.validate(nb); nbf.write(nb, f"{D}/pm15_addendum.ipynb")
json.dump(dict(id="jobinvarghese1/pm15-addendum-gap-cause", title="PM15 addendum gap cause", code_file="pm15_addendum.ipynb", language="python", kernel_type="notebook",
               is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=False, keywords=[], dataset_sources=[],
               kernel_sources=["jobinvarghese1/pm15-clips-to-reliable-alarm-s3"], competition_sources=[], model_sources=[]), open(f"{D}/kernel-metadata.json", "w"), indent=1)
print("cells", len(C))
