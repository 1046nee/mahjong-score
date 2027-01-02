# 1コマだけ、前後と大きくちがうコマを探す（描き損じ）
import sys,glob,numpy as np
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/f*.png')); A=[np.asarray(Image.open(f).convert('RGB').resize((36,64)),float) for f in F]; d=lambda a,b:np.sort(np.abs(a-b).mean(2).ravel())[-460:].mean()
for i in range(1,len(F)-1):
    p,q,r=d(A[i],A[i-1]),d(A[i],A[i+1]),d(A[i-1],A[i+1])
    if min(p,q)>6 and min(p,q)>1.6*r: print(F[i][-9:-4],round(p,1),round(q,1),round(r,1))
