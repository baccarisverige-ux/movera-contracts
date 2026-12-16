# v0.18.226 (P1 payment fixes + P1b seller details share this version): runs every scripts/part_v0_18_226_*.py in name order.
import glob, os, runpy
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); parts = sorted(glob.glob('scripts/part_v0_18_226_*.py')); assert parts, 'no scripts/part_v0_18_226_*.py'
for f in parts: runpy.run_path(f, run_name='__main__')
