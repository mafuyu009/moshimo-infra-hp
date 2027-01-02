"""One map for everything: the country is 1 wide, centred on 0, y north."""
import json
import numpy as np
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
def frame(path):
    g = shape(json.load(open(path))); ps = [p for p in g.geoms if p.area > .35 and 112 < p.centroid.x < 154.5 and -44.5 < p.centroid.y < -9]; lon0 = (min(p.bounds[0] for p in ps) + max(p.bounds[2] for p in ps)) / 2
    pr = lambda x, y: ((np.asarray(x) - lon0) * np.cos(np.radians(y)), np.asarray(y)); u = unary_union([Polygon(np.c_[pr(*p.exterior.xy)]) for p in ps]); b = u.bounds; s = 1 / (b[2] - b[0]); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    to = lambda lon, lat: tuple((a - c) * s for a, c in zip(pr(lon, lat), (cx, cy)))
    def back(x, y): lat = np.asarray(y) / s + cy; return (np.asarray(x) / s + cx) / np.cos(np.radians(lat)) + lon0, lat
    land = unary_union([Polygon(np.c_[to(*p.exterior.xy)]) for p in ps]); return land, to, back
