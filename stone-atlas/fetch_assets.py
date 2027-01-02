"""Fetch the source data for an episode (outline + satellite crop). Usage: fetch_assets.py <assets dir>"""
import json, os, sys, urllib.request
import numpy as np
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
if os.path.exists('/root/.ccr/ca-bundle.crt'): os.environ.setdefault('CURL_CA_BUNDLE', '/root/.ccr/ca-bundle.crt')
import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
from PIL import Image, ImageFilter
A = sys.argv[1]
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson'
d = json.load(urllib.request.urlopen(NE, timeout=60))
f = [f for f in d['features'] if f['properties']['ADM0_A3'] == 'AUS'][0]
json.dump(f['geometry'], open(A + '/AUS.json', 'w'))
# Shark Bay, Western Australia. Copernicus Sentinel-2, 2025-09-27
U = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/49/J/GM/2025/9/S2A_49JGM_20250927_0_L2A/TCI.tif'
with rasterio.open(U) as s:
    x, y = transform('EPSG:4326', s.crs, [113.75], [-26.1]); r, c = s.index(x[0], y[0])
    w = 2600; r = min(max(r - w // 2, 0), s.height - w); c = min(max(c - w // 2, 0), s.width - w)
    a = s.read(window=Window(c + 700, r - 700, 1620, 1440)).transpose(1, 2, 0)
im = Image.fromarray((255 * (a / 255.) ** .85).astype('uint8')); im.resize((1080, 960), Image.LANCZOS).save(A + '/AUS_sat.png')
v = a.astype(float); water = ((v[..., 1] + v[..., 2]) / 2 > v[..., 0] * 1.02) * 255
Image.fromarray(water.astype('uint8')).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(5)).resize((1080, 960)).save(A + '/AUS_mask.png')
