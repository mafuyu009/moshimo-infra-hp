#!/usr/bin/env python3
"""サムネとアイコンのためだけの絵。目の高さが4本でそろうように、カメラを置き直す。使い方は shoot.py と同じ。
  python shoot3.py OUT cov_toast | cov_ice | cov_can | icon_toast"""
import sys
from shoot2 import *
from shoot import main, SHOTS, Kitchen, Night, close


def bread(K, z, flow=.74):
    """正面を向いたトースト。顔の上をバターが流れる"""
    room(K); table(K); T = toast(K); liquid("melt", *sh.melt(flow), K.melt, T); daylight()
    T.matrix_world = Matrix.Translation((0, -1.1, z)) @ Matrix.Rotation(rad(4), 4, "Y") @ Matrix.Rotation(rad(-4), 4, "X"); return T
def cov_toast(K): return dict(eye=(.0, -8.2, 4.05), aim=(.0, -1.1, 3.86), lens=92, f=1.8, foc=(0, -1.2, 3.4), X=bread(K, 3.42))
def icon_toast(K): return dict(eye=(.0, -8.2, 3.65), aim=(.0, -1.1, 3.40), lens=128, f=1.8, foc=(0, -1.2, 3.4), X=bread(K, 3.42))
def cov_can(K): lawn(K); e = beer(K, opened=True); q = froth(K, "foam", e); froth_step(q, .51); noon(); return dict(eye=(.0, -7.4, 1.98), aim=(0, 0, 1.062), lens=140, f=3.2, foc=(0, -.33, .8), X=q)

def cov_ice(K): return {**close(K), "eye": (-.018, -7.4, 1.80), "aim": (-.018, 0, 1.42), "lens": 140}


SHOTS.update(cov_ice=dict(kit=Night, build=cov_ice, step=None, n=1, clear=True), cov_toast=dict(kit=Kitchen, build=cov_toast, step=None, n=1), icon_toast=dict(kit=Kitchen, build=icon_toast, step=None, n=1, res=(1080, 1080)), cov_can=dict(kit=Picnic, build=cov_can, step=None, n=1))
if __name__ == "__main__": main()
