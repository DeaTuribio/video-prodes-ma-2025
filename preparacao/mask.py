import numpy as np
from PIL import Image, ImageFilter
im=np.array(Image.open('../dados/figura3_artigo.png').convert('RGB')).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
cream=(R>232)&(G>215)&(G<245)&(B>180)&(B<210)
red=(R>150)&(G<90)&(B<90)
h,w=R.shape
yy,xx=np.mgrid[0:h,0:w]
valid=(xx>22)&(xx<598)&(yy>22)&(yy<726)
valid&=~((xx<262)&(yy<250))   # inset
valid&=~((xx>318)&(yy>572))   # legend
m=(cream|red)&valid
# also dark boundary lines inside biome: close later
mi=Image.fromarray((m*255).astype(np.uint8))
mi=mi.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
mi.save('../dados/mask_small.png')
redm=red&valid
Image.fromarray((redm*255).astype(np.uint8)).save('../dados/red_small.png')
print(m.sum(), redm.sum())
