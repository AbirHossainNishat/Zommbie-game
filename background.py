 

import math
import random
from OpenGL.GL import *

W, H = 800, 600

# ── Pre-generated static scene data ──────────────────────────────────────────

random.seed(7)
STARS_FAR  = [(random.uniform(0,W), random.uniform(H//3,H), random.uniform(0.2,0.5), random.uniform(0.5,2.0))  for _ in range(120)]
STARS_MID  = [(random.uniform(0,W), random.uniform(H//3,H), random.uniform(0.4,0.8), random.uniform(1.0,4.0))  for _ in range(60)]
STARS_NEAR = [(random.uniform(0,W), random.uniform(H//3+30,H), random.uniform(0.6,1.0), random.uniform(2.0,5.0)) for _ in range(18)]

random.seed(42)
CITY_FAR = []
_x = 0
while _x < W + 60:
    _bw = random.randint(22, 55); _bh = random.randint(55, 145)
    CITY_FAR.append((_x, _bh, _bw)); _x += _bw + random.randint(1, 5)

CITY_NEAR = []
_x = -10
while _x < W + 80:
    _bw = random.randint(30, 80); _bh = random.randint(28, 85)
    CITY_NEAR.append((_x, _bh, _bw)); _x += _bw + random.randint(2, 10)

random.seed(11)
FAR_WINS  = {(bx,bh,bw): {(wx,wy): random.random() for wy in range(8,bh-4,12) for wx in range(4,bw-4,9)}  for bx,bh,bw in CITY_FAR}
NEAR_WINS = {(bx,bh,bw): {(wx,wy): random.random() for wy in range(8,bh-4,14) for wx in range(5,bw-5,11)} for bx,bh,bw in CITY_NEAR}

random.seed(99)
FOG_CLOUDS = [(random.uniform(-60,W+60), random.uniform(H//3-20,H//3+60),
               random.uniform(90,230), random.uniform(28,60),
               random.uniform(0, math.pi*2)) for _ in range(9)]

random.seed(55)
EMBERS = [(random.uniform(0,W), random.uniform(20,H//2+60),
           random.uniform(-6,6), random.uniform(3,18),
           random.uniform(0, math.pi*2)) for _ in range(45)]

# ── Particle system ───────────────────────────────────────────────────────────

particles = []


def spawn_particles(x, y, count=12, color=(1, 0.3, 0)):
    for _ in range(count):
        a   = random.uniform(0, 2 * math.pi)
        spd = random.uniform(40, 160)
        particles.append({
            "x": x, "y": y,
            "dx": math.cos(a) * spd, "dy": math.sin(a) * spd,
            "life": 0.5, "maxlife": 0.5,
            "r": color[0], "g": color[1], "b": color[2],
        })


def update_draw_particles(dt):
    dead = []
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    for p in particles:
        p["x"] += p["dx"] * dt; p["y"] += p["dy"] * dt
        p["life"] -= dt; p["dx"] *= 0.9;  p["dy"] *= 0.9
        if p["life"] <= 0:
            dead.append(p); continue
        alpha = p["life"] / p["maxlife"]
        glColor4f(p["r"], p["g"], p["b"], alpha)
        s = 4 * alpha
        glRectf(p["x"]-s, p["y"]-s, p["x"]+s, p["y"]+s)
    glDisable(GL_BLEND)
    for d in dead:
        particles.remove(d)


# ── Internal drawing helpers ──────────────────────────────────────────────────

def _grad_quad(x0, y0, x1, y1, c_bot, c_top):
    glBegin(GL_QUADS)
    glColor3f(*c_bot); glVertex2f(x0, y0); glVertex2f(x1, y0)
    glColor3f(*c_top); glVertex2f(x1, y1); glVertex2f(x0, y1)
    glEnd()


def _grad_quad4(x0, y0, x1, y1, bl, br, tr, tl):
    glBegin(GL_QUADS)
    glColor3f(*bl); glVertex2f(x0, y0)
    glColor3f(*br); glVertex2f(x1, y0)
    glColor3f(*tr); glVertex2f(x1, y1)
    glColor3f(*tl); glVertex2f(x0, y1)
    glEnd()


def _circle_fan(cx, cy, r, segs=40):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segs + 1):
        a = i * 2 * math.pi / segs
        glVertex2f(cx + math.cos(a) * r, cy + math.sin(a) * r)
    glEnd()


# ── Public drawing routines ───────────────────────────────────────────────────

def draw_background(t):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    horizon = H // 3 + 10
    _grad_quad(0, horizon+120, W, H, (0.00,0.00,0.04), (0.00,0.00,0.02))
    ao = 0.06 + 0.03*math.sin(t*0.4)
    _grad_quad4(0, horizon, W, horizon+120,
                (0.10+ao,0.01,0.06+ao*0.5),(0.08+ao,0.01,0.05+ao*0.5),
                (0.02,0.01,0.06),(0.02,0.01,0.06))

    for i in range(5):
        phase  = t*0.18 + i*1.3
        wave_y = horizon + 40 + 35*math.sin(phase)
        width  = 180 + 80*math.sin(t*0.11 + i*0.9)
        cx     = (W*0.15 + i*(W*0.18) + 20*math.sin(t*0.07+i)) % (W+100) - 50
        colors = [(0.0,0.6,0.5),(0.5,0.0,0.7),(0.0,0.4,0.8),(0.7,0.1,0.3),(0.1,0.7,0.3)]
        r,g,b  = colors[i % len(colors)]
        alpha  = 0.06 + 0.04*math.sin(t*0.3+i*0.7)
        for layer in range(5, 0, -1):
            a_layer = alpha*(layer/5.0)
            glColor4f(r, g, b, a_layer)
            glBegin(GL_TRIANGLE_FAN)
            glVertex2f(cx, wave_y)
            for j in range(41):
                ang = j*2*math.pi/40
                glVertex2f(cx+math.cos(ang)*width*(layer/5.0),
                           wave_y+math.sin(ang)*(30+10*layer)*(layer/5.0))
            glEnd()

    glDisable(GL_BLEND)
    for sx, sy, br, sp in STARS_FAR:
        tw = br*(0.65+0.35*math.sin(t*sp+sx*0.1))
        glPointSize(1.0); glColor3f(tw*0.6, tw*0.55, tw)
        glBegin(GL_POINTS); glVertex2f(sx, sy); glEnd()

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    for sx, sy, br, sp in STARS_MID:
        tw = br*(0.7+0.3*math.sin(t*sp+sy*0.15))
        glColor4f(tw, tw*0.9, tw*1.1, 0.9)
        glPointSize(1.8)
        glBegin(GL_POINTS); glVertex2f(sx, sy); glEnd()

    for sx, sy, br, sp in STARS_NEAR:
        tw = br*(0.6+0.4*math.sin(t*sp+sx*0.2))
        glColor4f(1.0, 0.95, 0.8, tw)
        sz = 2.5
        glBegin(GL_LINES)
        glVertex2f(sx-sz, sy); glVertex2f(sx+sz, sy)
        glVertex2f(sx, sy-sz); glVertex2f(sx, sy+sz)
        glEnd()
    glPointSize(1.0)

    moon_x, moon_y = 655, 488
    moon_pulse = 1.0 + 0.015*math.sin(t*0.8)
    for ring in range(10, 0, -1):
        rr    = 28*moon_pulse + ring*8
        alpha = 0.025*(10-ring+1)*0.5*(0.8+0.2*math.sin(t*0.5))
        glColor4f(0.9, 0.08+ring*0.01, 0.02, alpha)
        _circle_fan(moon_x, moon_y, rr, 48)
    segs = 48
    glBegin(GL_TRIANGLE_FAN)
    glColor3f(1.0, 0.25, 0.08); glVertex2f(moon_x, moon_y)
    for i in range(segs+1):
        a = i*2*math.pi/segs
        glColor3f(0.65, 0.05, 0.02)
        glVertex2f(moon_x+math.cos(a)*28*moon_pulse, moon_y+math.sin(a)*28*moon_pulse)
    glEnd()
    for cx2, cy2, cr, da in [(651,496,5,0.25),(667,480,3.5,0.20),(645,483,4,0.22)]:
        glColor4f(0.35,0.02,0.01, da); _circle_fan(cx2, cy2, cr, 16)

    base_y = H // 3
    for bx, bh, bw in CITY_FAR:
        top = base_y + bh
        _grad_quad4(bx, base_y, bx+bw, top,
                    (0.05,0.02,0.10),(0.06,0.02,0.12),(0.08,0.03,0.16),(0.07,0.03,0.14))
        if bh > 110 and bw > 30:
            glColor3f(0.09,0.04,0.17)
            glRectf(bx+bw//2-1, top, bx+bw//2+1, top+18)
            glColor4f(1.0, 0.2, 0.1, 0.7+0.3*math.sin(t*2+bx))
            _circle_fan(bx+bw//2, top+18, 2.5, 8)
        wins = FAR_WINS.get((bx,bh,bw), {})
        for (wx,wy), rnd in wins.items():
            if rnd < 0.28:
                flicker = 0.85 + 0.15*math.sin(t*3.0+rnd*20)
                glColor4f(1.0, 0.88+rnd*0.12, 0.3+rnd*0.3, flicker*0.9)
                glRectf(bx+wx, base_y+wy, bx+wx+4, base_y+wy+4)
        glColor4f(0.5, 0.1, 0.9, 0.07+0.04*math.sin(t*0.6+bx))
        glRectf(bx-1, top-2, bx+bw+1, top+3)

    for bx, bh, bw in CITY_NEAR:
        top = base_y + bh
        _grad_quad4(bx, base_y, bx+bw, top,
                    (0.03,0.01,0.05),(0.03,0.01,0.05),(0.05,0.02,0.09),(0.04,0.02,0.08))
        wins = NEAR_WINS.get((bx,bh,bw), {})
        for (wx,wy), rnd in wins.items():
            if rnd < 0.20:
                flicker = 0.8 + 0.2*math.sin(t*2.5+rnd*15)
                if   rnd < 0.07: glColor4f(0.2, 0.9, 1.0, flicker*0.7)
                elif rnd < 0.14: glColor4f(1.0, 0.2, 0.5, flicker*0.7)
                else:            glColor4f(1.0, 0.85,0.3, flicker*0.8)
                glRectf(bx+wx, base_y+wy, bx+wx+5, base_y+wy+5)

    _grad_quad(0, 0, W, base_y, (0.04,0.03,0.05), (0.08,0.05,0.09))

    for i, (bx, bh, bw) in enumerate(CITY_FAR[::3]):
        cx_r   = bx + bw//2
        refl_h = min(bh*0.35, base_y-5)
        alpha  = 0.07 + 0.03*math.sin(t*0.5+i)
        glColor4f(0.5, 0.2, 0.9, alpha)
        glBegin(GL_QUADS)
        glVertex2f(cx_r-bw//3, base_y); glVertex2f(cx_r+bw//3, base_y)
        glVertex2f(cx_r+bw//4, base_y-refl_h); glVertex2f(cx_r-bw//4, base_y-refl_h)
        glEnd()

    streak_wobble = 4*math.sin(t*2.1)
    glBegin(GL_QUADS)
    glColor4f(0.9, 0.15, 0.05, 0.12)
    glVertex2f(moon_x-18+streak_wobble, base_y); glVertex2f(moon_x+18+streak_wobble, base_y)
    glColor4f(0.9, 0.15, 0.05, 0.0)
    glVertex2f(moon_x+30, 10); glVertex2f(moon_x-30, 10)
    glEnd()

    for lx in range(0, W, 44):
        alpha = 0.35 + 0.12*math.sin(t*1.2+lx*0.05)
        glColor4f(0.55, 0.45, 0.25, alpha)
        glRectf(lx, base_y-1.5, lx+22, base_y+1.5)
        glColor4f(0.8, 0.7, 0.3, alpha*0.3)
        glRectf(lx-1, base_y-3, lx+23, base_y+3)

    glColor4f(0.18, 0.14, 0.20, 0.6)
    glRectf(0, base_y-1, W, base_y+1)

    for i, (fcx, fcy, fw, fh, fphase) in enumerate(FOG_CLOUDS):
        drift = fcx + math.sin(t*0.07+fphase)*15
        foggy = 0.04 + 0.025*math.sin(t*0.13+fphase)
        for layer in range(4, 0, -1):
            a = foggy*(layer/4.0)
            glColor4f(0.55, 0.18, 0.35, a)
            glBegin(GL_TRIANGLE_FAN)
            glVertex2f(drift, fcy)
            for j in range(33):
                ang = j*2*math.pi/32
                glVertex2f(drift+math.cos(ang)*fw*(layer/4.0),
                           fcy+math.sin(ang)*fh*(layer/4.0))
            glEnd()

    for i, (ex, ey, edx, espd, ephase) in enumerate(EMBERS):
        ex2  = (ex + edx*t*0.3) % W
        ey2  = ey + math.sin(t*0.4+ephase)*8
        life = 0.5 + 0.5*math.sin(t*espd*0.15+ephase)
        size = 1.5 + life*2
        glColor4f(1.0, 0.4+life*0.4, 0.05, life*0.7)
        _circle_fan(ex2, ey2, size, 6)

    for edge_a, ex0,ey0,ex1,ey1, dir_x,dir_y in [
        (0.60, 0,0, W,55,    0,1),
        (0.45, 0,H-60, W,H,  0,-1),
        (0.35, 0,0, 50,H,    1,0),
        (0.35, W-50,0, W,H, -1,0),
    ]:
        glBegin(GL_QUADS)
        glColor4f(0,0,0, edge_a); glVertex2f(ex0,ey0); glVertex2f(ex1,ey0)
        glColor4f(0,0,0, 0.0);    glVertex2f(ex1,ey1); glVertex2f(ex0,ey1)
        glEnd()

    glDisable(GL_BLEND)


def draw_arena_grid(t):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    pulse  = 0.5 + 0.5*math.sin(t*1.8)
    base_y = H // 3
    step   = 48

    for gx in range(0, W+1, step):
        wave_alpha = (0.08+0.05*pulse)*(0.5+0.5*math.sin(t*1.1+gx*0.03))
        glColor4f(0.9, 0.1, 0.3, wave_alpha)
        glBegin(GL_LINES); glVertex2f(gx,0); glVertex2f(gx,base_y); glEnd()
        glColor4f(1.0, 0.2, 0.4, wave_alpha*0.3)
        glBegin(GL_LINES); glVertex2f(gx-1,0); glVertex2f(gx-1,base_y); glEnd()
        glBegin(GL_LINES); glVertex2f(gx+1,0); glVertex2f(gx+1,base_y); glEnd()

    for gy in range(0, base_y+1, step):
        wave_alpha = (0.06+0.04*pulse)*(0.5+0.5*math.sin(t*0.9+gy*0.05))
        glColor4f(0.6, 0.0, 0.9, wave_alpha)
        glBegin(GL_LINES); glVertex2f(0,gy); glVertex2f(W,gy); glEnd()
        glColor4f(0.7, 0.1, 1.0, wave_alpha*0.25)
        glBegin(GL_LINES); glVertex2f(0,gy-1); glVertex2f(W,gy-1); glEnd()
        glBegin(GL_LINES); glVertex2f(0,gy+1); glVertex2f(W,gy+1); glEnd()

    for gx in range(0, W+1, step):
        for gy in range(0, base_y+1, step):
            node_pulse = 0.5 + 0.5*math.sin(t*2.5+gx*0.04+gy*0.06)
            glColor4f(1.0, 0.3, 0.6, node_pulse*0.35)
            glBegin(GL_TRIANGLE_FAN)
            glVertex2f(gx, gy)
            for i in range(9):
                a = i*2*math.pi/8
                glVertex2f(gx+math.cos(a)*(2.5+node_pulse*1.5),
                           gy+math.sin(a)*(2.5+node_pulse*1.5))
            glEnd()

    glDisable(GL_BLEND)


def draw_hp_bar(health):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.55)
    glRectf(8, 478, 230, 574)
    glDisable(GL_BLEND)

    glColor3f(0.2, 0.05, 0.05); glRectf(15, 540, 215, 558)
    fill = health / 100.0
    r = 1.0-fill*0.5; g = fill*0.9; b = 0.1
    glColor3f(r, g, b); glRectf(15, 540, 15+200*fill, 558)
    glColor3f(0.6, 0.6, 0.6)
    glBegin(GL_LINE_LOOP)
    glVertex2f(15,540); glVertex2f(215,540); glVertex2f(215,558); glVertex2f(15,558)
    glEnd()


def draw_controls_bg():
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.50)
    glRectf(212, 4, 590, 24)
    glDisable(GL_BLEND)


def draw_menu_bg(t):
    draw_background(t)
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    pulse = 0.04 + 0.025*math.sin(t*0.7)
    glColor4f(0.6, 0.0, 0.05, pulse)
    glRectf(0, 0, W, H)
    glDisable(GL_BLEND)
