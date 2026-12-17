"""Hillshade of Guinea in the site's map projection, from Terrarium elevation tiles (z9)."""
import math, pathlib, site, sys
sys.path[:0] = [str(pathlib.Path(__file__).with_name("pylib")), site.getusersitepackages()]
import numpy as np
from PIL import Image, ImageFilter

D = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); Z = 9; N = 2 ** Z
xs = sorted({int(p.stem.split('_')[1]) for p in D.glob('t_*.png')}); ys = sorted({int(p.stem.split('_')[2]) for p in D.glob('t_*.png')})
M = np.zeros((len(ys) * 256, len(xs) * 256), np.float32)
for i, y in enumerate(ys):
    for j, x in enumerate(xs):
        a = np.asarray(Image.open(D / f't_{x}_{y}.png').convert('RGB'), np.float32)
        M[i*256:(i+1)*256, j*256:(j+1)*256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
M = np.maximum(M, 0)
LON0, LAT1 = -15.25, 12.85; COS = math.cos(math.radians(10)); K = 1000 / ((-7.45 - LON0) * COS)
W, H = 1000, (12.85 - 7.05) * K; OW = 2400; OH = round(OW * H / W)
lon = LON0 + (np.arange(OW) / OW * W) / (COS * K); lat = LAT1 - (np.arange(OH) / OH * H) / K
gx = (lon + 180) / 360 * N * 256 - xs[0] * 256
r = np.radians(lat); gy = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * N * 256 - ys[0] * 256
GX, GY = np.meshgrid(gx, gy)
E = M[np.clip(GY.astype(int), 0, M.shape[0]-1), np.clip(GX.astype(int), 0, M.shape[1]-1)]
E = (E + np.roll(E, 1, 0) + np.roll(E, -1, 0) + np.roll(E, 1, 1) + np.roll(E, -1, 1)) / 5  # light smoothing
px_m = (7.8 / OW) * 111320 * COS
dy, dx = np.gradient(E, px_m)
slope = np.arctan(2.5 * np.hypot(dx, dy)); aspect = np.arctan2(-dx, dy)
az, alt = math.radians(315), math.radians(40)
hs = np.clip(np.cos(alt) * np.cos(slope) + np.sin(alt) * np.sin(slope) * np.cos(az - aspect - math.pi / 2), 0, 1)
img = np.clip(128 + (hs - math.sin(alt)) * 420, 0, 255).astype(np.uint8)
Image.fromarray(img, 'L').save(OUT, 'JPEG', quality=62, optimize=True, progressive=True)
print(OW, OH, OUT.stat().st_size // 1024, 'KB, max elevation', int(M.max()), 'm, map H', round(H, 1))
