import numpy as np, sys
src=open('tex.py').read().split("def wood(")[0]; sys.argv=['x','tex2']; exec(src)
H=W=512
a=blur((H,W),40,40);b=blur((H,W),3,26);g=blur((H,W),.8,.8)
t=1+.03*a+.02*b+.03*g
save('Sand',np.array([.86,.77,.58])[None,None]*t[...,None],.5*b+.12*g,np.full((H,W),.96),.6)
