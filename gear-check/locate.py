"""Finds item boxes on the whole screen by their modifier-blue text on a dark panel, so only those get read."""
import cv2
import numpy as np


def box_top(a, cx, y, u):
    """The gold line along the top of the name plate; everything above it is not part of the item."""
    lo = max(0, int(y - 900 * u))
    strip = a[lo:int(y), max(0, int(cx - 300 * u)):int(cx + 300 * u)]
    if strip.size:
        rows = np.nonzero((strip[..., 2] > 85).mean(1) > .85)[0]
        if len(rows):
            # 130 more, in case only the plate's lower line was found; the plate is about 115 high
            return max(0, int(lo + rows[0] - 130 * u))
    return max(0, int(y - 720 * u))


def locate(a):
    """a: the whole game picture as a blue-green-red array. Returns crop rectangles, most likely first: (x0, y0, x1, y1, centre x)."""
    s = max(1, round(a.shape[0] / 1080))  # 4K text strokes survive reading every second pixel
    H, W = a.shape[:2]
    a = np.ascontiguousarray(a[::s, ::s, :3])
    u = a.shape[0] / 2160  # all sizes below are in 4K pixels
    b, g, r = cv2.split(a)
    m = cv2.inRange(b, 166, 255) & cv2.inRange(r, 81, 255) & cv2.inRange(cv2.subtract(b, r), 66, 149) & cv2.inRange(cv2.absdiff(r, g), 0, 15)
    f = 2
    h, w = a.shape[0] // f * f, a.shape[1] // f * f
    d = (cv2.dilate(m, np.ones((f, f), np.uint8), anchor=(0, 0))[:h:f, :w:f] > 0).astype(np.uint8)
    dark = cv2.max(cv2.max(b, g), r)[:h:f, :w:f] < 70
    k = lambda px: max(1, round(px * u / f))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(d, np.ones((k(70), k(60)), np.uint8)))
    out = []
    for i in range(1, n):
        x, y, cw, ch, _ = st[i]
        q = (lab[y:y + ch, x:x + cw] == i) & (d[y:y + ch, x:x + cw] > 0)
        c = int(q.sum())
        ys, xs = np.nonzero(q)
        if c < k(40) * k(24) * .3 or np.ptp(xs) < k(90):
            continue
        x0, x1, y0, y1 = x + xs.min(), x + xs.max() + 1, y + ys.min(), y + ys.max() + 1
        dk = dark[y0:y1, x0:x1].mean()  # a glowing portal has no black behind it
        if dk < .35:
            continue
        rows = [(xs[ys == v].min() + xs[ys == v].max()) / 2 for v in np.unique(ys)]
        cx = x + float(np.median(rows))
        z = f * s
        # one or two rows may be a magic item's own name, which is blue too: its modifiers are further down
        below = 900 if (y1 - y0) * f < 130 * u else 200
        half = max(560 * u, (x1 - x0) * f / 2 + 150 * u) * s
        out.append((c * dk ** 2, (max(0, int(cx * z - half)), box_top(a, cx * f, y0 * f, u) * s,
                                  min(W, int(cx * z + half)), min(H, int(y1 * z + below * u * s)), cx * z)))
    return [o[1] for o in sorted(out, key=lambda o: -o[0])]
