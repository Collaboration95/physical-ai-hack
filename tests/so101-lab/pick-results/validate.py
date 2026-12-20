from block import *
def check(case):
    shift,r,mu,x,y,mass=case
    return shift,x,*b.trial(('block', r, 5, mu, x+shift, y, .15, 3, mass))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool, open('variation.csv','w') as f:
        writer=csv.writer(f)
        writer.writerow(next(csv.reader(open('block.csv'))))
        writer.writerows(pool.map(check,product([0,2,3],[170,220],[.35,.65],[-6,-3,0,3,6],[-6,6],[15,25,40]),chunksize=4))
