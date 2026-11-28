"""Lay an app screen onto a blank felt tablet so it looks like it belongs in the scene.

    python3 put_screen2.py <scene.png> <screen.png> <seed x> <seed y> <out.png>

The blank screen is found by flood fill from the seed point; its four corners give a perspective warp; the screen is
pasted only where the blank screen was, so hands in front stay in front. To sit in the felt world it then takes:
the felt texture and light of the blank screen it covers, a soft inner shadow under the bezel, a faint glare, a touch
less saturation and a slight softness."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()

def main(scene, screen, seed, out, thresh=38):
    im = Image.open(scene).convert('RGBA')
    rgb = im.convert('RGB')
    probe = rgb.copy()
    ImageDraw.floodfill(probe, seed, (255, 0, 255), thresh=thresh)
    m = np.all(np.array(probe) == (255, 0, 255), axis=2)
    ys, xs = np.nonzero(m)
    s, d = xs + ys, xs - ys
    quad = [(xs[s.argmin()], ys[s.argmin()]), (xs[d.argmax()], ys[d.argmax()]),
            (xs[s.argmax()], ys[s.argmax()]), (xs[d.argmin()], ys[d.argmin()])]
    scr = Image.open(screen).convert('RGB')
    W, H = im.size
    src = [(0, 0), (scr.width, 0), (scr.width, scr.height), (0, scr.height)]
    warped = scr.transform((W, H), Image.PERSPECTIVE, coeffs(quad, src), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.8))
    w = np.array(warped).astype(float)
    # felt texture and light of the blank screen
    lum = np.array(rgb.convert('L')).astype(float)
    med = np.median(lum[m])
    tex = np.clip(0.80 + 0.20 * lum / med, 0.72, 1.08)
    # inner shadow under the bezel
    mk = Image.fromarray((m * 255).astype('uint8'))
    inner = np.array(mk.filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
    shade = 0.74 + 0.26 * np.clip((inner - 0.5) * 2.2, 0, 1)
    # faint glare from the top left of the screen
    (x0, y0), (x1, y1) = quad[0], quad[2]
    yy, xx = np.mgrid[0:H, 0:W]
    t = ((xx - x0) + (yy - y0)) / max(1, (x1 - x0) + (y1 - y0))
    glare = np.clip(0.55 - t, 0, 0.55) / 0.55 * 0.13
    grey = w.mean(axis=2, keepdims=True)
    w = 0.88 * w + 0.12 * grey
    w = w * (tex * shade)[..., None]
    w = w + (255 - w) * glare[..., None]
    warped = Image.fromarray(np.clip(w, 0, 255).astype('uint8')).convert('RGBA')
    alpha = mk.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    im.paste(warped, (0, 0), alpha)
    im.save(out)
    print('screen', int(m.sum()), 'px, corners', [(int(a), int(b)) for a, b in quad])

if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], (int(a[3]), int(a[4])), a[5])
