import numpy as np, geopandas as gpd
from PIL import Image
from rasterio import features
from affine import Affine
from shapely.geometry import box
b=gpd.read_file('../dados/biomes_2019_simplified.gpkg'); ma=b[b.name_biome=='Mata Atlântica'].geometry.iloc[0]
ma=ma.intersection(box(-60,-35,-34.5,-4.5))
print('bounds',ma.bounds)
m=np.array(Image.open('../dados/mask_small.png'))>0
ys,xs=np.where(m); print('mask bbox',xs.min(),xs.max(),ys.min(),ys.max())
h,w=m.shape
def iou(p):
    x0,sx,y0,sy=p  # lon = x0 + sx*col ; lat = y0 - sy*row
    tr=Affine(sx,0,x0,0,-sy,y0)
    r=features.rasterize([ma],out_shape=(h,w),transform=tr).astype(bool)
    return (r&m).sum()/(r|m).sum()
minx,miny,maxx,maxy=ma.bounds
sx=(maxx-minx)/(xs.max()-xs.min()); sy=(maxy-miny)/(ys.max()-ys.min())
p=[minx-sx*xs.min(), sx, maxy+sy*ys.min(), sy]
best=iou(p); print('init',p,best)
import itertools
step=[0.2,0.002,0.2,0.002]
for it in range(18):
    improved=False
    for i in range(4):
        for d in (-1,1):
            q=list(p); q[i]+=d*step[i]; v=iou(q)
            if v>best: best,p,improved=v,q,True
    if not improved: step=[s/2 for s in step]
print('final',p,best)
np.save('../dados/affine.npy',np.array(p))
