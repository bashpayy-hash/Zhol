"""Put a rendered app screen on a felt device in a scene: find the blank screen by flood fill from a seed point,
take its four corners, warp the screen image onto them and paste it only where the blank screen was (so mittens and
hands in front of the screen stay in front)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def coeffs(dst, src):
    # perspective coefficients mapping output (dst quad) to input (src quad), for Image.transform
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()

def main(scene, screen, seed, out, thresh=38, alpha=0.96):
    im = Image.open(scene).convert('RGBA')
    rgb = im.convert('RGB')
    probe = rgb.copy()
    ImageDraw.floodfill(probe, seed, (255, 0, 255), thresh=thresh)
    m = np.all(np.array(probe) == (255, 0, 255), axis=2)
    ys, xs = np.nonzero(m)
    s, d = xs + ys, xs - ys
    quad = [(xs[s.argmin()], ys[s.argmin()]), (xs[d.argmax()], ys[d.argmax()]),
            (xs[s.argmax()], ys[s.argmax()]), (xs[d.argmin()], ys[d.argmin()])]   # TL, TR, BR, BL
    print('screen pixels', m.sum(), 'corners', quad)
    scr = Image.open(screen).convert('RGBA')
    W, H = im.size
    src = [(0, 0), (scr.width, 0), (scr.width, scr.height), (0, scr.height)]
    warped = scr.transform((W, H), Image.PERSPECTIVE, coeffs(quad, src), Image.BICUBIC)
    mask = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    mask = Image.fromarray((np.array(mask) * alpha).astype('uint8'))
    im.paste(warped, (0, 0), mask)
    im.save(out)

if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], (int(a[3]), int(a[4])), a[5])
