"""Run from pick-results with PYTHONPATH=.. and python -B."""
import bench_pick as b
from itertools import product
import csv
from concurrent.futures import ProcessPoolExecutor

def run(case):
    shift, r, mu, x, y, wait = case
    row = b.trial(('block', r, 5, mu, x+shift, y, .15, wait, 0))
    return shift,x,*row

if __name__ == '__main__':
    cases = product([0,2,3,5,7], [145,195], [.45,.9], [-5,0,5], [-4,4], [1,1.5,2,3,4.5])
    with ProcessPoolExecutor(3) as pool, open('block.csv','w') as f:
        writer=csv.writer(f)
        writer.writerow(['shift_mm','error_mm']+next(csv.reader(open('wait-4.5.csv'))))
        writer.writerows(pool.map(run,cases,chunksize=4))
