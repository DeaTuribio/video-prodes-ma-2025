import numpy as np, geopandas as gpd
from PIL import Image, ImageDraw
from shapely.geometry import box, Point
from shapely import contains_xy
im=np.array(Image.open('../dados/figura3_artigo.png').convert('RGB')).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
strict=(R-G>45)&(R-B>40)&(R>120)
from scipy.ndimage import maximum_filter, binary_dilation
rd=(R-G).astype(float)
loose=(R>150)&(R-G>18)&(R-B>28)&(G<222)
faint=loose&(rd>=maximum_filter(rd,size=5))&~binary_dilation(strict,iterations=2)
red=strict|faint
x0,sx,y0,sy=np.load('../dados/affine.npy')
ys,xs=np.where(red)
lon=x0+sx*(xs+0.5); lat=y0-sy*(ys+0.5)
b=gpd.read_file('../dados/biomes_2019_simplified.gpkg'); ma=b[b.name_biome=='Mata Atlântica'].geometry.iloc[0]
ma=ma.intersection(box(-60,-35,-34.5,-4.5))
inside=contains_xy(ma.buffer(0.05),lon,lat)
# exclude inset/legend regions
h,w=R.shape
ok=inside&~((xs<262)&(ys<250))&~((xs>318)&(ys>572))
P=np.c_[lon[ok],lat[ok]]
np.save('../dados/defor_pts.npy',P); print(len(P))
gpd.GeoSeries([ma],crs=4674).to_file('../dados/ma.gpkg')
