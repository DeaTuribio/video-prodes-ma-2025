import numpy as np, geopandas as gpd, math
from shapely.geometry import box

_ma = gpd.read_file('../dados/ma.gpkg').geometry.iloc[0].simplify(0.01)
MA = _ma
PTS = np.load('../dados/defor_pts.npy')
COSL = math.cos(math.radians(-18))

def polys(g):
    return list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]

MA_POLYS = [p for p in polys(MA) if p.area > 0.002]

class View:
    def __init__(self, clon, clat, scale, cx, cy):
        self.clon, self.clat, self.s, self.cx, self.cy = clon, clat, scale, cx, cy
    def xy(self, lon, lat):
        return (self.cx + (lon - self.clon) * COSL * self.s, self.cy - (lat - self.clat) * self.s)
    def lerp(self, o, k):
        return View(*(a + (b - a) * k for a, b in zip(
            (self.clon, self.clat, self.s, self.cx, self.cy), (o.clon, o.clat, o.s, o.cx, o.cy))))

def path_geom(c, view, polylist=None):
    for p in (polylist or MA_POLYS):
        for ring in [p.exterior] + list(p.interiors):
            cs = np.asarray(ring.coords)
            x, y = view.xy(cs[:, 0], cs[:, 1])
            c.move_to(x[0], y[0])
            for a, b in zip(x[1:], y[1:]): c.line_to(a, b)
            c.close_path()

if __name__ == '__main__':
    print(len(MA_POLYS), sum(len(p.exterior.coords) for p in MA_POLYS), MA.bounds, len(PTS))
