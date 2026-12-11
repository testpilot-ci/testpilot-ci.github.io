"""Draws the picture for a post that has none. It is picked by the post's
name, so the same name always gives the same one.
"""
import hashlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
P = {n: (np.array([int(c[i:i+2], 16) for i in (0, 2, 4)]) / 255.) ** 2.2 for n, c in dict(space='000000', midnight='2c2174', dusk='711e72', violet='7031b9', lights='df7d52', altitude='234680', sky='406eb6', horizon='95b7de', cloud='f1e7d4', sun='ffffff').items()}
SETS = [['space', 'midnight', 'violet', 'dusk', 'lights', 'cloud'], ['space', 'altitude', 'sky', 'horizon', 'cloud', 'lights'], ['midnight', 'violet', 'dusk', 'lights', 'cloud', 'horizon'], ['space', 'midnight', 'altitude', 'sky', 'violet', 'lights'], ['altitude', 'sky', 'horizon', 'cloud', 'lights', 'dusk']]
yy, xx = np.mgrid[0:H, 0:W].astype(float)
X, Y = xx / H, yy / H                       # 0..2 across, 0..1 down
def ramp(names, t):
    c = np.array([P[n] for n in names]); t = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.clip(t.astype(int), 0, len(c) - 2); f = (t - i)[..., None]; f = f * f * (3 - 2 * f)
    return c[i] * (1 - f) + c[i + 1] * f
def noise(r, x, y):                          # smooth value noise, at any size
    g = r.random((64, 64)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); q = lambda a, b: g[b % 64, a % 64]
    return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v
def fbm(r, x, y, n=5):
    return sum(noise(r, x * 2 ** k, y * 2 ** k) / 2 ** (k + 1) for k in range(n))
def horizon(r):                              # the edge of the Earth, and its thin air
    names = SETS[r.integers(len(SETS))]; R = r.uniform(1.6, 3); a = r.uniform(-.5, .5); cx = 1 + a * R; cy = r.uniform(.58, .75) + np.sqrt(max(R * R - (a * R) ** 2, .1))
    d = np.hypot(X - cx, Y - cy) - R; ang = np.arctan2(Y - cy, X - cx); s = r.uniform(-2.0, -1.1)
    day = np.exp(-((ang - s) / .42) ** 2)
    air = np.exp(-np.abs(d) / (.012 + .05 * day)) * (d > 0) + np.exp(-np.abs(d) / (.01 + .05 * day)) * (d <= 0)
    glow = np.exp(-np.clip(d, 0, None) / (.10 + .26 * day))
    img = ramp(['space'] + names[1:4], glow * .9) * (glow ** 1.3 * (.18 + 1.0 * day) * (d > 0))[..., None]
    img += ramp(names[1:] + ['sun'], air * (.35 + .65 * day)) * (air * (.35 + 1.1 * day))[..., None]
    land = (d < 0) * np.exp(d * 2.6) * (.35 + fbm(r, X * 5, Y * 9) * .5); img += ramp(names[:4], land * (day * .9 + .12))* ((d < 0) * (.25 + day * .7) * np.exp(d * 3))[..., None]
    sx, sy = r.random(260) * W, r.random(260) * H
    for a_, b_ in zip(sx.astype(int), sy.astype(int)):
        if d[b_, a_] > .08: img[b_, a_] += r.uniform(.1, .8) * (1 - glow[b_, a_])
    return img


def glass(r):                                # a sunrise behind fluted glass
    names = SETS[r.integers(len(SETS))]; n = r.integers(16, 30); tilt = r.uniform(-.25, .25)
    u = (X + (Y - .5) * tilt) * n / 2; f = u - np.floor(u)
    x = X + (f - .5) ** 3 * 1.5 * (2 / n) * 9 + (f - .5) * .10
    cx, cy, rr = r.uniform(.5, 1.5), r.uniform(.45, .9), r.uniform(.28, .5)
    disc = np.hypot((x - cx), (Y - cy) * 1.05) / rr
    t = np.exp(-disc ** 2 * .8) * .75 + .32 * fbm(r, x * 1.3, Y * 1.1 + 3, 3) * Y + .25 * Y
    c2 = np.hypot(x - cx - r.uniform(-.7, .7), Y - cy + r.uniform(.1, .5)) / (rr * 1.3)
    img = ramp(names, t * 1.08) + ramp(names[::-1], np.exp(-c2 ** 2) * .5) * (np.exp(-c2 ** 2) * .35)[..., None]
    img *= (.62 + .38 * np.sin(f * np.pi) ** .6)[..., None]; img += (np.exp(-((f - .08) / .035) ** 2) * .10)[..., None] * (img + .03)
    return img


def wind(r):                                 # ribbons or threads that twist
    names = SETS[r.integers(len(SETS))]
    u_ = lambda a, b: r.uniform(a, b)
    gx, gy = u_(.2, 1.8), u_(.5, 1.1)
    img = P[names[1]] * (np.exp(-((X - gx) ** 2 + (Y - gy) ** 2) / .35) * .55)[..., None]
    big = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype("uint8")).resize((W * 2, H * 2))
    pen = ImageDraw.Draw(big, "RGBA")
    silk = r.random() < .5
    n = 260 if silk else 64
    rise, y0, p1, p2, q1, q2 = u_(-.45, .45), u_(.42, .6), *(u_(0, 6.28) for _ in range(4))
    f1, f2, amp, spread = u_(.55, .85), u_(1, 1.5), u_(.12, .2), u_(.22, .36)
    s = np.linspace(-.05, 1.05, 121)
    mid = y0 + rise * (s - .5) + amp * np.sin(f1 * 6.28 * s + p1) + amp * .35 * np.sin(f2 * 6.28 * s + p2)
    wide = spread * (.25 + .75 * np.sqrt(np.sin(s * 2.6 + q2 * .2) ** 2 + .04))
    for u in np.linspace(0, 1, n):
        turn = np.sin(f1 * 4.6 * s + q1 + (u - .5) * .9)      # which side of the ribbon shows
        y = mid + wide * turn * (u - .5) * 2 + .0125 * np.sin(u * 9 + s * 5)
        c = ramp(names[1:], np.array([u * .9 + .05]))[0] ** (1 / 2.2) * 255
        light = .62 + .38 * np.sin(u * 23 + q1) ** 2 if silk else 1
        alpha = 128 if silk else int(90 + 300 * abs(u - .5))
        pen.line(list(zip(s * W * 2, y * H * 2)), fill=(*(int(v * light) for v in c), min(alpha, 255)), width=5 if silk else 3, joint="curve")
    return (np.asarray(big.resize((W, H), Image.LANCZOS)) / 255) ** 2.2


def draw(name):
    seed = hashlib.sha256(name.encode()).digest()
    r = np.random.default_rng(int.from_bytes(seed[:8], "big"))
    img = (horizon, glass, wind)[seed[8] % 3](r)
    img = np.clip(img / (1 + .18 * img), 0, 1) ** (1 / 2.2)
    img += np.random.default_rng(1).normal(0, .012, (H, W, 1))      # hides the bands
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype("uint8"))


def share(picture, title, logo, font):
    """The picture that links show, with the title and logo on it."""
    img = np.asarray(picture.convert("RGB").resize((W, H))) / 255
    img = Image.fromarray((img * (.22 + .6 * np.clip(X / 2, 0, 1))[..., None] * 255).astype("uint8"))
    pen, size = ImageDraw.Draw(img), 104
    while True:
        f = ImageFont.truetype(str(font), size)
        f.set_variation_by_axes([600])
        lines = [""]
        for word in title.split():
            longer = f"{lines[-1]} {word}".strip()
            if pen.textlength(longer, font=f) <= 1010:
                lines[-1] = longer
            else:
                lines.append(word)
        if len(lines) * size * 1.06 <= 350 and max(pen.textlength(x, font=f) for x in lines) <= 1010:
            break
        size -= 4
    for i, line in enumerate(lines):
        pen.text((80, 72 + i * size * 1.06), line, font=f, fill="white")
    mark = Image.open(logo).convert("RGBA")
    mark = mark.crop(mark.getchannel("A").getbbox())
    mark = mark.resize((250, 250 * mark.height // mark.width), Image.LANCZOS)
    img.paste(mark, (80, H - 72 - mark.height), mark)
    return img
