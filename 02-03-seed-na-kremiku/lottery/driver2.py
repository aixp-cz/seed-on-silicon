import sys, subprocess, os
H = os.path.dirname(os.path.abspath(__file__))
d, jobs, tb, nb, a_from, a_to, ta = sys.argv[1:8]
subprocess.run([sys.executable, f'{H}/sweep.py', d, tb, f'1-{nb}', '--jobs', jobs])
subprocess.run([sys.executable, f'{H}/sweep.py', d, ta, f'{a_from}-{a_to}', '--jobs', jobs])
