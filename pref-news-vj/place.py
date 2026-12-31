"""題材ごとの場所と座標。環境変数 EP（kagawa / nakano / hashima）で選ぶ。データを作る道具と、描画の両方がここを読む。
座標は建物の中心が原点、x が建物の長手方向、z が上。ROT は x 軸が真東から時計回りに何度傾いているか。
"""
import math, os

EP = os.environ.get("EP", "kagawa")
P = {
    # 船の体育館（高松市）: 輪郭の重心は OSM way 88985734。x はおおむね東、y は北
    "kagawa": dict(geo="takamatsu", photo="", lon=134.0637951, lat=34.3451998, rot=5.8, target=(134.04933, 34.34756), self_r=14, fine=1900, far=(1e9, 0), low=8.0, base=5.0,
                   near_half=3800, levels=(1, 9), near_layer="dem5a_png", box=(-2300, -1700, 1900, 2000), sat=dict(ext=[-12600, -9300, 12000, 16000], zone=135, e0=399960, n0=3900000),
                   wide=[-2100, -1500, 1500, 1500], close=[-450, -450, 450, 650]),
    # 中野サンプラザ（東京都中野区）: 位置と向きは PLATEAU の実測の形から。x は南、y は東
    "nakano": dict(geo="nakano", photo="nakano_", lon=139.6646903, lat=35.7075664, rot=87.5912, target=(139.66292, 35.70890), self_r=22, fine=1100, far=(2300, 16), low=1e9, base=0.0,
                   near_half=3800, levels=(20, 46), near_layer="dem5a_png", box=(-2300, -2600, 2300, 4300), sat=dict(ext=[-11000, -11000, 11000, 13000], zone=141, e0=300000, n0=4000020),
                   wide=[-1700, -1500, 1500, 2600], close=[-450, -450, 550, 550]),
    # 軍艦島 30号棟（長崎市 端島）: 位置と向きは OSM の輪郭から。x は南東（見学広場の側）、y は島の長手方向の北東。小さな島なので標高0m=海面を 0 とし、土地は標高の面として立てる
    "hashima": dict(geo="hashima", photo="hashima_", lon=129.73736818, lat=32.62677048, rot=41.0, target=(129.7394591, 32.6287034), self_r=6, fine=1e9, far=(1e9, 0), low=.6, base=0.0,
                    near_half=600, levels=(0, 1), near_layer="dem5b_png", box=(-1600, -1600, 1600, 2600), sat=dict(ext=[-11000, -11000, 11000, 13000], zone=129, e0=499980, n0=3700020),
                    wide=[-700, -500, 900, 1200], close=[-160, -140, 230, 420], isle=True, dense=12000, hill_near=6, mesh=((1, 0, 480), (6, 480, 1e9)), contour=((2.0, .10, .50), (10.0, .55, 1.0)), n_city=90000),
}[EP]
P.update(topic=f"topic_{EP}.json", talk=f"dialogue_{EP}.json", wave=dict(kagawa=1.35, nakano=2.0, hashima=1.0)[EP], loose=dict(kagawa=(1, 1), nakano=(2.0, 2.6), hashima=(1.0, 1.4))[EP])                              # loose: 締めで主役がほどけるときの、粒の動く幅と明るさ（建物が大きいほど上げる）。wave: 波の加速。1より大きいほど、先へ行くほど速い
LON, LAT, ROT, GEO, PHOTO = P["lon"], P["lat"], P["rot"], P["geo"], P["photo"]
KX, KY = 111320 * math.cos(math.radians(LAT)), 110940
C, S = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def local(lon, lat): x, y = (lon - LON) * KX, (lat - LAT) * KY; return C * x - S * y, S * x + C * y
def lonlat(x, y): return LON + (C * x + S * y) / KX, LAT + (-S * x + C * y) / KY
