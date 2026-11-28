"""Phase 2: extended searches for the two undecided blinded survivors.
B008: exported strongLucas, all odd n < 4e6. B049: factorBig on 20 000 products of two primes in (1e5, 3e6).
Usage: python3 verification/phase2/extra_probe.py B008 B049   (run from anywhere)
"""
import sys, json, os, subprocess, shutil
JS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra_probe.js')
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));sys.path.insert(0,'verification'); import mutation_study as MS
S={m['id']:m for m in json.load(open('results/phase2/blinded/SEALED_MUTANTS.json'))['mutants']}
for mid in sys.argv[1:]:
    src=MS.materialise([tuple(S[mid]['edit'])])
    print(subprocess.run(['node',JS,MS.SRC,src,mid],capture_output=True,text=True).stdout.strip() or 'err', flush=True)
    shutil.rmtree(src)
