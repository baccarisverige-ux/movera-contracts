# v0.18.226 (P1 payment fixes + P1b seller details share this version): runs every scripts/part_v0_18_226_*.py in name order.
import glob, runpy
for f in sorted(glob.glob('scripts/part_v0_18_226_*.py')): runpy.run_path(f, run_name='__main__')
