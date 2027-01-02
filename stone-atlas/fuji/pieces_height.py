"""The terrain in the film's own units: x to the right and y away from where the photo was taken, one unit = 12 km, height 0 = 1000 m."""
import math, sys
import numpy as np
from scipy.ndimage import map_coordinates
dem = np.load('data/dem.npy'); KM, N, WIDE, FOOT, AZ = 32., len(dem), 12., 1000., math.radians(35.7)
def height(x, y):
    x, y = np.asarray(x) * WIDE, np.asarray(y) * WIDE; e, n = -x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) - y * math.cos(AZ)
    return (map_coordinates(dem, [(.5 - n / KM) * N - .5, (e / KM + .5) * N - .5], order=1) - FOOT) / 1000 / WIDE
