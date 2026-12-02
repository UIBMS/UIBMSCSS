"""Run exactly the selected existing installed Chromium regression scripts."""
import json
import os
import pathlib
import subprocess
import sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
known=json.loads((ROOT/".github/ci/wordpress-validation.json").read_text())["regressions"]
selected=json.loads(os.environ["WP_CI_REGRESSIONS"])
assert isinstance(selected,list) and selected and selected==[x for x in known if x in selected],selected
completed=[]
for name in selected:
    script=ROOT/"tests"/("wordpress-"+name+".py")
    assert script.is_file(),script
    subprocess.run([sys.executable,str(script)],cwd=ROOT,check=True)
    completed.append(name)
    print("PASS CI-003 installed regression",name,flush=True)
assert completed==selected
print("CI-003 installed regression coverage",json.dumps({"selected":selected,"executed":completed,"unselected":[x for x in known if x not in selected]}),flush=True)
