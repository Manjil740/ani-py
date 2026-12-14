"""I LOVE YOU -> swirling glyphs -> a rotating heart and typed love notes.

One clock drives everything. For beat phase p in [0, 1), the impulse
sin(2*pi*p) * exp(-6*p) rises sharply, then settles with a tiny recoil.
Its value is zero at both ends, so the next beat starts without a jump.
Smoothstep eases the title reveal, morph, camera motion and phrase fades.
The bass is simulated mathematically. No sound file or microphone is used.
"""

import math
import os
from functools import lru_cache

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import numpy as np
import pygame as pg


BPM = 72
FPS = 60
GRID_ROWS = 42
HEART_SIZE = 247
ROTATION_SPEED = 0.66
COLORS = [(255, 39, 131), (163, 69, 255), (36, 229, 255)]
FONT = "consolas,firacode,couriernew,menlo,dejavusansmono,monospace"
PHRASES = (
    "Ti amo", "Wo ai ni", "Ami tomake bhalobashi", "Seni seviyorum",
    "Te amo", "Je t'aime", "Ich liebe dich", "Eu te amo", "Maya garchhu",
    "Aishiteru", "Saranghae", "I love you",
)

W, H = SIZE = (1280, 720)
CENTER = np.array([W / 2, H / 2])
MORPH, DROP = 2.8, 5.2
PERIOD = 60 / BPM
GLYPHS = ".:;-=+*xo01X%#@"
TAU = math.tau
HUES = 54
PAD = 10


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def color(hue, light=1.0):
    i = hue % 1 * len(COLORS)
    a, b = np.array(COLORS[int(i)]), np.array(COLORS[(int(i) + 1) % len(COLORS)])
    rgb = (a + (b - a) * (i % 1)) * light + 240 * max(0, light - 1)
    return tuple(np.clip(rgb, 0, 255).astype(int).tolist())


def make_heart():
    # Wrap rows around a sphere. Lift the sides to form lobes and a cleft.
    rows = []
    for lat in np.linspace(-1.55, 1.55, round(1.25 * GRID_ROWS)):
        r = math.cos(lat)
        lon = np.linspace(0, TAU, max(5, round(4.1 * r * GRID_ROWS)), endpoint=False)
        rows.append((r * np.sin(lon), np.full_like(lon, math.sin(lat)), r * np.cos(lon)))
    x, y, z = np.hstack(rows)
    q = x*x + 0.045*z*z + 0.0001
    lift = 1.02 * np.cbrt(q) - 0.42*x*x - 0.23
    points = np.array([x, 0.8*y + lift, 0.62*z])

    # Inverse-transpose of the deformation gives the surface normals.
    d = 0.68 / q**(2/3)
    ny = y / 0.8
    normals = np.array([x - ny*x*(d - 0.84), ny, (z - ny*0.045*z*d) / 0.62])
    normals /= np.linalg.norm(normals, axis=0)
    return points, normals


POINTS, NORMALS = make_heart()


def project(seconds):
    phase = (seconds / PERIOD) % 1
    kick = math.sin(TAU * phase) * math.exp(-6 * phase)
    t = (seconds - 0.3 * (1 - math.exp(-seconds / 0.3))) * ROTATION_SPEED
    yaw = 0.72 * math.sin(t)
    pitch = 0.23 * math.sin(1.48 * t)
    c, s = math.cos(yaw), math.sin(yaw)
    u, v = math.cos(pitch), math.sin(pitch)
    rotation = np.array([[c, 0, s], [v*s, u, -v*c], [-u*s, v, u*c]])
    x, y, z = rotation @ POINTS
    nx, ny, nz = rotation @ NORMALS
    scale = HEART_SIZE * (1 + 0.31 * kick) / (1 - 0.105*z)
    xy = np.column_stack((x * scale, -y * scale))
    facing = nz - 0.105 * (nx*x + ny*y + nz*z)
    shine = np.maximum(0, -0.48*nx + 0.56*ny + 0.675*nz) ** 10
    return xy, facing, shine, phase, kick


def title_map():
    # Sample a bold text mask, then pair columns with the front of the mesh.
    face = pg.font.SysFont("arial,dejavusans,helvetica", 180, bold=True)
    mask = face.render("I LOVE YOU", True, "white")
    mask = mask.subsurface(mask.get_bounding_rect())
    mask = pg.transform.smoothscale(mask, (round(3.25 * GRID_ROWS), round(0.46 * GRID_ROWS)))
    pixels = np.argwhere(pg.surfarray.array_alpha(mask) > 115).astype(float)
    pixels -= (pixels.max(axis=0) + pixels.min(axis=0)) / 2
    pixels *= [1120 / np.ptp(pixels[:, 0]), 185 / np.ptp(pixels[:, 1])]
    xy, facing = project(0)[:2]
    front = np.flatnonzero(facing > 0.02)
    order = front[np.lexsort((xy[front, 1], np.round(xy[front, 0] / 8)))]
    indices = order[np.linspace(0, len(order)-1, len(pixels)).astype(int)]
    return indices, pixels


def glow(glyph):
    # Keep a black border around the small image so the glow fades to zero.
    w, h = glyph.get_size()
    tile = pg.Surface((w+2*PAD, h+2*PAD)).convert()
    tile.blit(glyph, (PAD, PAD))
    tiny = pg.transform.smoothscale(tile, (2 + math.ceil(w/PAD), 2 + math.ceil(h/PAD)))
    tile.blit(pg.transform.smoothscale(tiny, tile.get_size()), (0, 0),
              special_flags=pg.BLEND_RGB_ADD)
    return tile


class Show:
    def __init__(self):
        self.frame = pg.Surface(SIZE).convert()
        self.title, self.letters = title_map()
        self.font = pg.font.SysFont(FONT, 22, bold=True)
        mono = pg.font.SysFont(FONT, round(645 / GRID_ROWS), bold=True)
        self.offset = np.array(mono.size("X")) // 2 + PAD
        self.tiles = np.empty((HUES, 15, len(GLYPHS)), dtype=object)
        for h in range(HUES):
            for level in range(15):
                tint = color(h / HUES, level / 10)
                for j, char in enumerate(GLYPHS):
                    self.tiles[h, level, j] = glow(mono.render(char, True, tint, "black"))

        rng = np.random.default_rng(72)
        self.seeds = rng.random(POINTS.shape[1])
        self.rain = []
        rain_font = pg.font.SysFont(FONT, 14)
        for col in range(68):
            strip = pg.Surface((16, 364)).convert()
            hue = rng.random()
            for j, char in enumerate(rng.choice(list(GLYPHS), 24)):
                tint = color(hue, 0.04 + 0.1*(j/23)**2 + 0.16*(j == 23))
                strip.blit(rain_font.render(char, True, tint, "black"), (0, 15*j))
            self.rain.append((strip, round(col*W/68), rng.uniform(0, H+364), rng.uniform(28, 85)))
        x, y = np.mgrid[-1:1:160j, -1:1:90j]
        mist = np.exp(-3*x*x - 2*y*y)
        rgb = np.stack((4+14*mist, 3+4*mist, 13+23*mist), axis=2)
        self.sky = pg.transform.smoothscale(pg.surfarray.make_surface(rgb.astype("uint8")), SIZE)

    def draw(self, xy, hue, light, chars):
        # Additive blits give bright edges where neighboring glyphs overlap.
        levels = np.clip(np.rint(light * 10), 0, 14).astype(int)
        tiles = self.tiles[np.int32(hue * HUES) % HUES, levels, chars]
        points = np.rint(xy + CENTER - self.offset).astype(int)
        self.frame.blits(((tile, p, None, pg.BLEND_RGB_ADD)
                          for tile, p in zip(tiles.tolist(), points.tolist())), False)

    def background(self, t):
        self.frame.blit(self.sky, (0, 0))
        for strip, x, start, speed in self.rain:
            y = round((start + t*speed) % (H+364)) - 364
            self.frame.blit(strip, (x, y), special_flags=pg.BLEND_RGB_ADD)

    def heart(self, t):
        age = max(0, t - DROP)
        xy, facing, shine, phase, kick = project(age)
        radius = np.linalg.norm(xy, axis=1) / HEART_SIZE
        wave = np.exp(-90 * (radius + 0.22 - 1.68 * phase)**2)
        hue = 0.50 * radius + 0.075 * age + 0.08 * shine
        light = 0.31 + 0.41*facing + 0.52*shine + 0.39*wave + 0.32*kick
        light *= ease(facing / 0.34)
        chars = np.clip(3 + 7*facing + 4*shine + 4*self.seeds, 0, len(GLYPHS)-1).astype(int)
        if t < DROP:
            ids, start = self.title, self.letters
            delay = self.seeds[ids]
            m = ease(((t - MORPH) / (DROP - MORPH) - 0.22*delay) / 0.78)
            bend = np.sin(math.pi * m)
            dest = xy[ids]
            arc = np.column_stack((-start[:, 1], start[:, 0])) * 0.29
            xy[ids] = start + (dest - start)*m[:, None] + arc*bend[:, None]
            reveal = ease((t - 0.48 - start[:, 0]*0.00075 - 0.28*delay) / 0.55)
            neon = 0.90 + 0.23*delay + 0.18*np.cos(0.012 * start[:, 0] - t*3)
            end = light[ids]
            light *= ease((t - MORPH - 0.75) / (DROP - MORPH - 0.75))
            light[ids] = (1-m)*neon*reveal + m*end
            hue[ids] = (1-m)*(0.11 + 0.00023*start[:, 0] + 0.07*math.sin(t)) + m*hue[ids]
            chars[ids] = np.rint((1-m)*(9 + 5*delay) + m*chars[ids]).astype(int)
        visible = light > 0.05
        self.draw(xy[visible], hue[visible], light[visible], chars[visible])

    @staticmethod
    @lru_cache(maxsize=4)
    def burst(beat):
        # Take the outermost projected vertex in each angular bin.
        xy = project(beat * PERIOD)[0]
        r = np.linalg.norm(xy, axis=1)
        bins = np.floor(np.arctan2(xy[:, 1], xy[:, 0]) * 96 / TAU).astype(int) % 96
        edge = np.zeros(96)
        np.maximum.at(edge, bins, r)
        p = xy[r == edge[bins]]
        rng = np.random.default_rng(beat)
        n = len(p)
        velocity = p * rng.uniform(0.75, 1.52, (n, 1)) + rng.normal(0, 55, p.shape)
        velocity[:, 1] -= 85
        return p, velocity, rng.uniform(0.58, 1.27, n), rng.integers(0, 9, n)

    def particles(self, age):
        for beat in range(max(0, int((age - 1.3) / PERIOD)), int(age / PERIOD)+1):
            dt = age - beat * PERIOD
            p, velocity, life, chars = self.burst(beat)
            xy = p + velocity*dt + (0, 215 * dt**2)
            # Fade early near the side margins to keep the notes readable.
            light = 1.4 * ease(1 - dt/life) * ease((350 - np.abs(xy[:, 0])) / 62)
            hue = age*0.075 + np.linalg.norm(xy, axis=1)/(2*HEART_SIZE)
            self.draw(xy, hue, light, chars)

    def notes(self, age):
        # Each slot keeps its position until the last character is typed.
        for i in range(max(0, int(age / PERIOD)-5), int(age / PERIOD)+1):
            dt = age - i*PERIOD
            phrase = PHRASES[i % len(PHRASES)]
            duration = min(len(phrase) * 0.084, PERIOD * 2.5)
            count = min(len(phrase), int(len(phrase)*dt/duration))
            text = phrase[:count] + ("_" if count < len(phrase) else "")
            drift = max(0, dt-duration)
            alpha = ease(dt/0.24) * ease((6*PERIOD - dt)/0.85)
            side = 1 if i % 2 else -1
            x = W/2 + side*(432 + 17*math.sin(1.3*drift)*ease(drift))
            y = (190, 545, 370, 200, 555, 385)[i % 6] - 15*drift*ease(drift)
            tint = color((0.02, 0.62, 0.31)[i % 3], 1.22 * alpha)
            label = glow(self.font.render(text, True, tint, "black"))
            left = x - self.font.size(phrase)[0]/2
            self.frame.blit(label, (round(left)-PAD, round(y)-PAD), special_flags=pg.BLEND_RGB_ADD)

    def render(self, t):
        self.background(t)
        self.heart(t)
        if t >= DROP:
            self.particles(t - DROP)
            self.notes(t - DROP)

        return self.frame


def main():
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("I LOVE YOU  /  ASCII Heart")
    w, h = pg.display.get_desktop_sizes()[0]
    scale = min(1, 0.94*w/W, 0.88*h/H)
    window = pg.display.set_mode((round(W*scale), round(H*scale)), pg.RESIZABLE)
    show = Show()
    clock = pg.time.Clock()
    t, paused = 0.0, False
    while True:
        dt = clock.tick(FPS) / 1000
        if not paused:
            t += dt
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    return
                if event.key == pg.K_SPACE:
                    paused = not paused
                if event.key == pg.K_r:
                    t, paused = 0.0, False
        frame = show.frame if paused else show.render(t)
        w, h = window.get_size()
        scale = min(w/W, h/H)
        if (w, h) != SIZE:
            frame = pg.transform.smoothscale(frame, (max(1, round(W*scale)), max(1, round(H*scale))))
            window.fill("black")
        window.blit(frame, frame.get_rect(center=(w//2, h//2)))
        pg.display.flip()


if __name__ == "__main__":
    try:
        main()
    finally:
        pg.quit()
