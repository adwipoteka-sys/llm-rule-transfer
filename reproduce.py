from pathlib import Path
import subprocess, sys, json
root=Path(__file__).resolve().parent
for p in ["local_audit.py","replication_1024/compare_replications.py","factorial_2x2/analyze.py"]:
    subprocess.run([sys.executable,str(root/p)],check=True,stdout=subprocess.DEVNULL)
a=json.loads((root/"replication_1024/comparison_summary.json").read_text())
b=json.loads((root/"factorial_2x2/summary.json").read_text())
assert a["overall"]==dict(n=360,old_strict=64,new_strict=64,old_correct=162,new_correct=195,old_length=45,new_length=4)
assert b["n"]==480 and b["total_correct"]==263 and b["unscorable"]==b["length"]==0
assert [b["cells"][k]["correct"] for k in ["00","10","01","11"]]==[69,62,68,64]
print("Verified: 720 paired-cap outputs + 480 factorial outputs = 1,200 archived local outputs.")
