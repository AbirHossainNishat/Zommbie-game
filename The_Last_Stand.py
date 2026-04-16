"""
LAST STAND — PyOpenGL Port
Requires: pip install PyOpenGL PyOpenGL_accelerate glfw numpy
Run: python last_stand.py
"""

import glfw
from OpenGL.GL import *
import math, random, time, sys
import numpy as npa

# ─────────────────────────────────────────────
#  WINDOW / GLOBAL STATE
# ─────────────────────────────────────────────
W, H = 800, 600

player = {"x": 400.0, "y": 300.0, "health": 100.0, "kills": 0,
          "lastDx": 0.0, "lastDy": -1.0}
zombies  = []
bullets  = []
hp_pack  = {"active": False, "x": 0.0, "y": 0.0, "dx": 0.0, "dy": 0.0}

last_shoot_time  = 0.0
last_frame       = 0.0
game_start_time  = 0.0
last_hp_spawn    = 0.0
game_started     = False
menu_mode        = False
game_over        = False
continuous_mode  = False
current_level    = 1

# background star field — three layers for parallax depth
random.seed(7)
STARS_FAR  = [(random.uniform(0,W), random.uniform(H//3,H), random.uniform(0.2,0.5), random.uniform(0.5,2.0)) for _ in range(120)]
STARS_MID  = [(random.uniform(0,W), random.uniform(H//3,H), random.uniform(0.4,0.8), random.uniform(1.0,4.0)) for _ in range(60)]
STARS_NEAR = [(random.uniform(0,W), random.uniform(H//3+30,H), random.uniform(0.6,1.0), random.uniform(2.0,5.0)) for _ in range(18)]

# city skyline — two layers (far + near) for parallax
random.seed(42)
CITY_FAR = []
_x = 0
while _x < W+60:
    _bw = random.randint(22,55); _bh = random.randint(55,145)
    CITY_FAR.append((_x, _bh, _bw)); _x += _bw + random.randint(1,5)

CITY_NEAR = []
_x = -10
while _x < W+80:
    _bw = random.randint(30,80); _bh = random.randint(28,85)
    CITY_NEAR.append((_x, _bh, _bw)); _x += _bw + random.randint(2,10)

# pre-bake window on/off so they don't flicker every frame
random.seed(11)
FAR_WINS  = {(bx,bh,bw): {(wx,wy): random.random() for wy in range(8,bh-4,12) for wx in range(4,bw-4,9)} for bx,bh,bw in CITY_FAR}
NEAR_WINS = {(bx,bh,bw): {(wx,wy): random.random() for wy in range(8,bh-4,14) for wx in range(5,bw-5,11)} for bx,bh,bw in CITY_NEAR}

# fog cloud base shapes
random.seed(99)
FOG_CLOUDS = [(random.uniform(-60,W+60), random.uniform(H//3-20, H//3+60),
               random.uniform(90,230), random.uniform(28,60),
               random.uniform(0, math.pi*2)) for _ in range(9)]

# floating embers
random.seed(55)
EMBERS = [(random.uniform(0,W), random.uniform(20, H//2+60),
           random.uniform(-6,6), random.uniform(3,18),
           random.uniform(0, math.pi*2)) for _ in range(45)]


# ─────────────────────────────────────────────
#  ORTHO HELPERS
# ─────────────────────────────────────────────
def set_ortho():
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    glOrtho(0, W, 0, H, -1, 1)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()


# ─────────────────────────────────────────────
#  BACKGROUND GRAPHICS
# ─────────────────────────────────────────────
def _grad_quad(x0,y0,x1,y1, c_bot, c_top):
    glBegin(GL_QUADS)
    glColor3f(*c_bot); glVertex2f(x0,y0); glVertex2f(x1,y0)
    glColor3f(*c_top); glVertex2f(x1,y1); glVertex2f(x0,y1)
    glEnd()

def _grad_quad4(x0,y0,x1,y1, bl,br,tr,tl):
    glBegin(GL_QUADS)
    glColor3f(*bl); glVertex2f(x0,y0)
    glColor3f(*br); glVertex2f(x1,y0)
    glColor3f(*tr); glVertex2f(x1,y1)
    glColor3f(*tl); glVertex2f(x0,y1)
    glEnd()

def _circle_fan(cx, cy, r, segs=40):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segs+1):
        a = i*2*math.pi/segs
        glVertex2f(cx+math.cos(a)*r, cy+math.sin(a)*r)
    glEnd()

def draw_background(t):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    horizon = H // 3 + 10
    _grad_quad(0, horizon+120, W, H,     (0.00,0.00,0.04), (0.00,0.00,0.02))
    ao = 0.06 + 0.03*math.sin(t*0.4)
    _grad_quad4(0, horizon, W, horizon+120,
                (0.10+ao, 0.01, 0.06+ao*0.5),
                (0.08+ao, 0.01, 0.05+ao*0.5),
                (0.02,    0.01, 0.06),
                (0.02,    0.01, 0.06))

    for i in range(5):
        phase  = t*0.18 + i*1.3
        wave_y = horizon + 40 + 35*math.sin(phase)
        width  = 180 + 80*math.sin(t*0.11 + i*0.9)
        cx     = (W*0.15 + i*(W*0.18) + 20*math.sin(t*0.07+i)) % (W+100) - 50
        colors = [
            (0.0, 0.6, 0.5),
            (0.5, 0.0, 0.7),
            (0.0, 0.4, 0.8),
            (0.7, 0.1, 0.3),
            (0.1, 0.7, 0.3),
        ]
        r,g,b = colors[i % len(colors)]
        alpha = 0.06 + 0.04*math.sin(t*0.3+i*0.7)
        for layer in range(5,0,-1):
            a_layer = alpha * (layer/5.0)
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
        rr = 28*moon_pulse + ring*8
        alpha = 0.025*(10-ring+1)*0.5*(0.8+0.2*math.sin(t*0.5))
        glColor4f(0.9, 0.08+ring*0.01, 0.02, alpha)
        _circle_fan(moon_x, moon_y, rr, 48)
    segs = 48
    glBegin(GL_TRIANGLE_FAN)
    glColor3f(1.0, 0.25, 0.08)
    glVertex2f(moon_x, moon_y)
    for i in range(segs+1):
        a = i*2*math.pi/segs
        glColor3f(0.65, 0.05, 0.02)
        glVertex2f(moon_x+math.cos(a)*28*moon_pulse,
                   moon_y+math.sin(a)*28*moon_pulse)
    glEnd()
    for cx2, cy2, cr, da in [(651,496,5,0.25),(667,480,3.5,0.20),(645,483,4,0.22)]:
        glColor4f(0.35,0.02,0.01, da)
        _circle_fan(cx2, cy2, cr, 16)

    base_y = H//3
    for bx, bh, bw in CITY_FAR:
        top = base_y + bh
        _grad_quad4(bx, base_y, bx+bw, top,
                    (0.05,0.02,0.10), (0.06,0.02,0.12),
                    (0.08,0.03,0.16), (0.07,0.03,0.14))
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
                    (0.03,0.01,0.05), (0.03,0.01,0.05),
                    (0.05,0.02,0.09), (0.04,0.02,0.08))
        wins = NEAR_WINS.get((bx,bh,bw), {})
        for (wx,wy), rnd in wins.items():
            if rnd < 0.20:
                flicker = 0.8 + 0.2*math.sin(t*2.5+rnd*15)
                if rnd < 0.07:
                    glColor4f(0.2, 0.9, 1.0, flicker*0.7)
                elif rnd < 0.14:
                    glColor4f(1.0, 0.2, 0.5, flicker*0.7)
                else:
                    glColor4f(1.0, 0.85, 0.3, flicker*0.8)
                glRectf(bx+wx, base_y+wy, bx+wx+5, base_y+wy+5)

    _grad_quad(0, 0, W, base_y, (0.04,0.03,0.05), (0.08,0.05,0.09))

    for i, (bx, bh, bw) in enumerate(CITY_FAR[::3]):
        cx_r = bx + bw//2
        refl_h = min(bh * 0.35, base_y - 5)
        alpha = 0.07 + 0.03*math.sin(t*0.5+i)
        glColor4f(0.5, 0.2, 0.9, alpha)
        glBegin(GL_QUADS)
        glVertex2f(cx_r-bw//3, base_y)
        glVertex2f(cx_r+bw//3, base_y)
        glVertex2f(cx_r+bw//4, base_y-refl_h)
        glVertex2f(cx_r-bw//4, base_y-refl_h)
        glEnd()

    streak_wobble = 4*math.sin(t*2.1)
    glBegin(GL_QUADS)
    glColor4f(0.9, 0.15, 0.05, 0.12)
    glVertex2f(moon_x - 18 + streak_wobble, base_y)
    glVertex2f(moon_x + 18 + streak_wobble, base_y)
    glColor4f(0.9, 0.15, 0.05, 0.0)
    glVertex2f(moon_x + 30, 10)
    glVertex2f(moon_x - 30, 10)
    glEnd()

    for lx in range(0, W, 44):
        alpha = 0.35 + 0.12*math.sin(t*1.2 + lx*0.05)
        glColor4f(0.55, 0.45, 0.25, alpha)
        glRectf(lx, base_y-1.5, lx+22, base_y+1.5)
        glColor4f(0.8, 0.7, 0.3, alpha*0.3)
        glRectf(lx-1, base_y-3, lx+23, base_y+3)

    glColor4f(0.18, 0.14, 0.20, 0.6)
    glRectf(0, base_y-1, W, base_y+1)

    for i, (fcx, fcy, fw, fh, fphase) in enumerate(FOG_CLOUDS):
        drift = fcx + math.sin(t*0.07 + fphase)*15
        foggy = 0.04 + 0.025*math.sin(t*0.13 + fphase)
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
        ex2 = (ex + edx * t * 0.3) % W
        ey2 = ey + math.sin(t * 0.4 + ephase) * 8
        life = 0.5 + 0.5*math.sin(t*espd*0.15 + ephase)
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
    pulse = 0.5 + 0.5*math.sin(t*1.8)
    base_y = H//3

    step = 48
    for gx in range(0, W+1, step):
        wave_alpha = (0.08 + 0.05*pulse) * (0.5 + 0.5*math.sin(t*1.1 + gx*0.03))
        glColor4f(0.9, 0.1, 0.3, wave_alpha)
        glBegin(GL_LINES); glVertex2f(gx, 0); glVertex2f(gx, base_y); glEnd()
        glColor4f(1.0, 0.2, 0.4, wave_alpha*0.3)
        glBegin(GL_LINES); glVertex2f(gx-1, 0); glVertex2f(gx-1, base_y); glEnd()
        glBegin(GL_LINES); glVertex2f(gx+1, 0); glVertex2f(gx+1, base_y); glEnd()

    for gy in range(0, base_y+1, step):
        wave_alpha = (0.06 + 0.04*pulse) * (0.5 + 0.5*math.sin(t*0.9 + gy*0.05))
        glColor4f(0.6, 0.0, 0.9, wave_alpha)
        glBegin(GL_LINES); glVertex2f(0, gy); glVertex2f(W, gy); glEnd()
        glColor4f(0.7, 0.1, 1.0, wave_alpha*0.25)
        glBegin(GL_LINES); glVertex2f(0, gy-1); glVertex2f(W, gy-1); glEnd()
        glBegin(GL_LINES); glVertex2f(0, gy+1); glVertex2f(W, gy+1); glEnd()

    for gx in range(0, W+1, step):
        for gy in range(0, base_y+1, step):
            node_pulse = 0.5 + 0.5*math.sin(t*2.5 + gx*0.04 + gy*0.06)
            glColor4f(1.0, 0.3, 0.6, node_pulse*0.35)
            _circle_fan(gx, gy, 2.5 + node_pulse*1.5, 8)

    glDisable(GL_BLEND)


# ─────────────────────────────────────────────
#  PARTICLE / EFFECTS
# ─────────────────────────────────────────────
particles = []

def spawn_particles(x, y, count=12, color=(1,0.3,0)):
    for _ in range(count):
        a = random.uniform(0, 2*math.pi)
        spd = random.uniform(40, 160)
        particles.append({"x":x,"y":y,"dx":math.cos(a)*spd,"dy":math.sin(a)*spd,
                          "life":0.5,"maxlife":0.5,
                          "r":color[0],"g":color[1],"b":color[2]})

def update_draw_particles(dt):
    dead = []
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    for p in particles:
        p["x"] += p["dx"]*dt; p["y"] += p["dy"]*dt
        p["life"] -= dt; p["dx"] *= 0.9; p["dy"] *= 0.9
        if p["life"] <= 0:
            dead.append(p); continue
        alpha = p["life"] / p["maxlife"]
        glColor4f(p["r"], p["g"], p["b"], alpha)
        s = 4 * alpha
        glRectf(p["x"]-s, p["y"]-s, p["x"]+s, p["y"]+s)
    glDisable(GL_BLEND)
    for d in dead:
        particles.remove(d)


# ─────────────────────────────────────────────
#  VECTOR FONT
# ─────────────────────────────────────────────
def draw_line_thick(x1, y1, x2, y2, thick):
    dx, dy = x2-x1, y2-y1
    length = math.hypot(dx, dy)
    if length == 0: return
    ux = (dx/length)*(thick/2); uy = (dy/length)*(thick/2)
    glBegin(GL_QUADS)
    glVertex2f(x1-uy, y1+ux); glVertex2f(x2-uy, y2+ux)
    glVertex2f(x2+uy, y2-ux); glVertex2f(x1+uy, y1-ux)
    glEnd()

def draw_letter(c, x, y, s):
    w = 20*s; h = 30*s; t = 4*s; m = h/2; mw = w/2
    c = c.upper()
    L = draw_line_thick
    if c=='A': L(x,y,x+mw,y+h,t); L(x+w,y,x+mw,y+h,t); L(x+mw/2,y+m,x+w-mw/2,y+m,t)
    elif c=='B': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+h,t)
    elif c=='C': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c=='D': L(x,y,x,y+h,t); L(x,y+h,x+w*.7,y+h,t); L(x+w*.7,y+h,x+w,y+m,t); L(x+w,y+m,x+w*.7,y,t); L(x,y,x+w*.7,y,t)
    elif c=='E': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w*.7,y+m,t); L(x,y,x+w,y,t)
    elif c=='F': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w*.7,y+m,t)
    elif c=='G': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+m,t); L(x+mw,y+m,x+w,y+m,t)
    elif c=='H': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
    elif c=='I': L(x+mw,y,x+mw,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c=='J': L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t); L(x,y,x,y+m,t)
    elif c=='K': L(x,y,x,y+h,t); L(x,y+m,x+w,y+h,t); L(x,y+m,x+w,y,t)
    elif c=='L': L(x,y,x,y+h,t); L(x,y,x+w,y,t)
    elif c=='M': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+h,x+mw,y+m,t); L(x+w,y+h,x+mw,y+m,t)
    elif c=='N': L(x,y,x,y+h,t); L(x,y+h,x+w,y,t); L(x+w,y,x+w,y+h,t)
    elif c=='O': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c=='P': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y+h,x+w,y+m,t); L(x,y+m,x+w,y+m,t)
    elif c=='Q': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t); L(x+mw,y+m,x+w,y-s*5,t)
    elif c=='R': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y+h,x+w,y+m,t); L(x,y+m,x+w,y+m,t); L(x+mw,y+m,x+w,y,t)
    elif c=='S': L(x,y+h,x+w,y+h,t); L(x,y+h,x,y+m,t); L(x,y+m,x+w,y+m,t); L(x+w,y+m,x+w,y,t); L(x,y,x+w,y,t)
    elif c=='T': L(x,y+h,x+w,y+h,t); L(x+mw,y,x+mw,y+h,t)
    elif c=='U': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c=='V': L(x,y+h,x+mw,y,t); L(x+w,y+h,x+mw,y,t)
    elif c=='W': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+mw,y+m,t); L(x+w,y,x+mw,y+m,t)
    elif c=='X': L(x,y,x+w,y+h,t); L(x+w,y,x,y+h,t)
    elif c=='Y': L(x,y+h,x+mw,y+m,t); L(x+w,y+h,x+mw,y+m,t); L(x+mw,y,x+mw,y+m,t)
    elif c=='Z': L(x,y+h,x+w,y+h,t); L(x+w,y+h,x,y,t); L(x,y,x+w,y,t)
    elif c.isdigit():
        if c=='0': L(x,y,x+w,y,t); L(x,y+h,x+w,y+h,t); L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t)
        elif c=='1': L(x+w,y,x+w,y+h,t)
        elif c=='2': L(x,y+h,x+w,y+h,t); L(x+w,y+m,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x,y+m,t); L(x,y,x+w,y,t)
        elif c=='3': L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x+w,y,t)
        elif c=='4': L(x,y+m,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
        elif c=='5': L(x,y+h,x+w,y+h,t); L(x,y+m,x,y+h,t); L(x,y+m,x+w,y+m,t); L(x+w,y,x+w,y+m,t); L(x,y,x+w,y,t)
        elif c=='6': L(x,y,x,y+h,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+m,t); L(x,y+m,x+w,y+m,t); L(x,y+h,x+w,y+h,t)
        elif c=='7': L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t)
        elif c=='8': L(x,y,x+w,y,t); L(x,y+h,x+w,y+h,t); L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
        elif c=='9': L(x,y+m,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)


def _draw_string_raw(text, x, y, size):
    """Draw string at position without setting color (caller sets it)."""
    cx = x
    for ch in text:
        if ch == ' ': cx += 25*size; continue
        draw_letter(ch, cx, y, size)
        cx += 32*size


def render_string(text, x, y, size, r, g, b):
    """Render text with a solid dark outline for readability over any background."""
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    # Draw thick black shadow in 8 directions
    shadow_offsets = [(-2,-2),(0,-2),(2,-2),(-2,0),(2,0),(-2,2),(0,2),(2,2)]
    glColor4f(0.0, 0.0, 0.0, 0.85)
    for ox, oy in shadow_offsets:
        _draw_string_raw(text, x + ox, y + oy, size)
    # Draw main text on top
    glColor3f(r, g, b)
    _draw_string_raw(text, x, y, size)
    glDisable(GL_BLEND)


def render_string_centered(text, cy, size, r, g, b):
    total_w = sum(25*size if c==' ' else 32*size for c in text)
    render_string(text, (W - total_w)//2, cy, size, r, g, b)


# ─────────────────────────────────────────────
#  DRAWING HELPERS
# ─────────────────────────────────────────────
def draw_circle(cx, cy, r, segments=30):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments+1):
        a = i * 2 * math.pi / segments
        glVertex2f(cx + math.cos(a)*r, cy + math.sin(a)*r)
    glEnd()

def draw_heart(cx, cy, scale):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1.0, 0.2, 0.3, 0.25)
    glBegin(GL_POLYGON)
    for t in [i*0.2 for i in range(32)]:
        x = 16*math.sin(t)**3
        y = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        glVertex2f(cx+x*scale*1.4, cy+y*scale*1.4)
    glEnd()
    glColor3f(1.0, 0.15, 0.25)
    glBegin(GL_POLYGON)
    for t in [i*0.2 for i in range(32)]:
        x = 16*math.sin(t)**3
        y = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        glVertex2f(cx+x*scale, cy+y*scale)
    glEnd()
    glDisable(GL_BLEND)

def draw_ellipse(cx, cy, rx, ry, segments=24):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments+1):
        a = i * 2 * math.pi / segments
        glVertex2f(cx + math.cos(a)*rx, cy + math.sin(a)*ry)
    glEnd()

def draw_ellipse_outline(cx, cy, rx, ry, segments=24):
    glBegin(GL_LINE_LOOP)
    for i in range(segments):
        a = i * 2 * math.pi / segments
        glVertex2f(cx + math.cos(a)*rx, cy + math.sin(a)*ry)
    glEnd()

def draw_rounded_rect(x, y, w, h, r=3, segs=8):
    glBegin(GL_POLYGON)
    for corner_x, corner_y, start_a in [
        (x+r,   y+h-r, math.pi/2),
        (x+w-r, y+h-r, 0),
        (x+w-r, y+r,   -math.pi/2),
        (x+r,   y+r,   math.pi),
    ]:
        for i in range(segs+1):
            a = start_a + i*(math.pi/2)/segs
            glVertex2f(corner_x + math.cos(a)*r, corner_y + math.sin(a)*r)
    glEnd()

def draw_human_player(px, py, gdx, gdy, t):
    SKIN   = (0.95, 0.78, 0.60)
    VEST   = (0.25, 0.40, 0.20)
    PANTS  = (0.20, 0.22, 0.30)
    BOOT   = (0.15, 0.12, 0.10)
    HELMET = (0.22, 0.28, 0.18)
    GUN_C  = (0.18, 0.18, 0.18)

    moving = (gdx != 0 or gdy != 0)
    walk_freq = 8.0
    bob   =  math.sin(t * walk_freq) * (3.0 if moving else 0)
    lstep =  math.sin(t * walk_freq) * (5.0 if moving else 0)
    rstep = -math.sin(t * walk_freq) * (5.0 if moving else 0)

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.3, 0.8, 0.3, 0.10 + 0.04*math.sin(t*3))
    draw_circle(px, py + bob, 26, 24)
    glDisable(GL_BLEND)

    glColor3f(*BOOT)
    draw_rounded_rect(px - 9, py - 28 + lstep, 7, 5, 2)
    draw_rounded_rect(px + 2,  py - 28 + rstep, 7, 5, 2)

    glColor3f(*PANTS)
    draw_line_thick(px - 5, py - 8 + bob, px - 6, py - 22 + lstep, 5.5)
    draw_line_thick(px + 5, py - 8 + bob, px + 6, py - 22 + rstep, 5.5)
    glColor3f(0.28, 0.30, 0.40)
    draw_circle(px - 6, py - 20 + lstep, 3, 10)
    draw_circle(px + 6, py - 20 + rstep, 3, 10)

    glColor3f(*VEST)
    draw_rounded_rect(px - 8, py - 8 + bob, 16, 18, 3)
    glColor3f(0.30, 0.46, 0.24)
    glRectf(px - 3, py - 6 + bob, px + 3, py + 8 + bob)
    glColor3f(0.18, 0.28, 0.14)
    glRectf(px - 7, py + 2 + bob, px - 4, py + 7 + bob)
    glRectf(px + 4, py + 2 + bob, px + 7, py + 7 + bob)

    glColor3f(*SKIN)
    draw_rounded_rect(px - 2, py + 8 + bob, 4, 5, 1)

    glColor3f(*SKIN)
    draw_ellipse(px, py + 19 + bob, 7, 8, 24)
    draw_ellipse(px - 7, py + 19 + bob, 2, 3, 12)
    draw_ellipse(px + 7, py + 19 + bob, 2, 3, 12)

    glColor3f(0.95, 0.95, 0.95)
    draw_ellipse(px - 3, py + 20 + bob, 2.0, 1.5, 12)
    draw_ellipse(px + 3, py + 20 + bob, 2.0, 1.5, 12)
    glColor3f(0.1, 0.3, 0.9)
    draw_circle(px - 3, py + 20 + bob, 1.0, 8)
    draw_circle(px + 3, py + 20 + bob, 1.0, 8)
    glColor3f(0, 0, 0)
    draw_circle(px - 3, py + 20 + bob, 0.5, 6)
    draw_circle(px + 3, py + 20 + bob, 0.5, 6)

    glColor3f(0.80, 0.62, 0.46)
    glBegin(GL_TRIANGLES)
    glVertex2f(px, py+17+bob); glVertex2f(px-1.5, py+16+bob); glVertex2f(px+1.5, py+16+bob)
    glEnd()

    glColor3f(0.60, 0.38, 0.30)
    draw_line_thick(px-2.5, py+14.5+bob, px+2.5, py+14.5+bob, 1.2)

    glColor3f(*HELMET)
    glBegin(GL_POLYGON)
    for i in range(13):
        a = math.pi + i * math.pi / 12
        glVertex2f(px + math.cos(a)*8.5, py + 19 + bob + math.sin(a)*9)
    glVertex2f(px + 8.5, py + 17 + bob)
    glVertex2f(px - 8.5, py + 17 + bob)
    glEnd()
    glColor3f(0.18, 0.23, 0.15)
    glRectf(px - 9, py + 16 + bob, px + 9, py + 18 + bob)
    glColor3f(0.30, 0.25, 0.18)
    draw_line_thick(px - 7, py + 17 + bob, px - 5, py + 13 + bob, 1.5)
    draw_line_thick(px + 7, py + 17 + bob, px + 5, py + 13 + bob, 1.5)

    arm_len1, arm_len2 = 9.0, 9.0
    perp_x = -gdy * 4;  perp_y = gdx * 4
    elbow_x = px + gdx * arm_len1 + perp_x
    elbow_y = py + 4 + bob + gdy * arm_len1 + perp_y
    hand_x  = elbow_x + gdx * arm_len2
    hand_y  = elbow_y + gdy * arm_len2

    glColor3f(*VEST)
    draw_line_thick(px + gdx*2, py + 4 + bob, elbow_x, elbow_y, 5)
    glColor3f(*SKIN)
    draw_line_thick(elbow_x, elbow_y, hand_x, hand_y, 4)
    glColor3f(0.22, 0.36, 0.18)
    draw_circle(elbow_x, elbow_y, 3, 10)

    back_gdx = -gdx * 0.4;  back_gdy = -gdy * 0.4 - 0.6
    blen = math.hypot(back_gdx, back_gdy)
    if blen > 0: back_gdx /= blen; back_gdy /= blen
    belbow_x = px + back_gdx * 8
    belbow_y = py + 2 + bob + back_gdy * 8
    bhand_x  = belbow_x + back_gdx * 7
    bhand_y  = belbow_y + back_gdy * 7
    glColor3f(0.20, 0.33, 0.16)
    draw_line_thick(px + back_gdx*2, py + 3 + bob, belbow_x, belbow_y, 4.5)
    glColor3f(*SKIN)
    draw_line_thick(belbow_x, belbow_y, bhand_x, bhand_y, 3.5)

    glColor3f(*GUN_C)
    draw_line_thick(hand_x, hand_y, hand_x + gdx*12, hand_y + gdy*12, 4.5)
    mag_x = hand_x + gdx*5 - gdy*4
    mag_y = hand_y + gdy*5 + gdx*4
    draw_line_thick(hand_x + gdx*5, hand_y + gdy*5, mag_x, mag_y, 3)
    glColor3f(0.40, 0.40, 0.42)
    draw_line_thick(hand_x + gdx*8, hand_y + gdy*8,
                    hand_x + gdx*14, hand_y + gdy*14, 2.5)
    glColor3f(0.28, 0.20, 0.15)
    draw_line_thick(hand_x + gdx*3, hand_y + gdy*3,
                    hand_x + gdx*3 - gdy*5, hand_y + gdy*3 + gdx*5, 3)

    if last_shoot_time and (time.time()-last_shoot_time) < 0.07:
        mx = hand_x + gdx*16;  my = hand_y + gdy*16
        glColor3f(1.0, 0.95, 0.4)
        draw_circle(mx, my, 6, 8)
        glColor3f(1.0, 0.6, 0.1)
        draw_circle(mx, my, 3, 6)
        glColor3f(1.0, 1.0, 0.5)
        for i in range(6):
            ra = i * math.pi / 3 + t*20
            draw_line_thick(mx, my, mx+math.cos(ra)*10, my+math.sin(ra)*10, 1.2)


def draw_zombie(zx, zy, t):
    phase = (zx * 0.031 + zy * 0.017)
    shamble = math.sin(t * 6.5 + phase)
    sway    = math.sin(t * 3.2 + phase) * 3.5
    head_tilt = math.sin(t * 2.1 + phase) * 6
    lurch_y = abs(math.sin(t * 6.5 + phase)) * 2.5

    FLESH    = (0.38, 0.30, 0.20)
    FLESH2   = (0.28, 0.22, 0.14)
    BONE     = (0.82, 0.80, 0.68)
    BLOOD    = (0.55, 0.04, 0.02)
    BLOOD2   = (0.80, 0.08, 0.04)
    ROT      = (0.22, 0.28, 0.10)
    CLOTH    = (0.18, 0.14, 0.10)
    EYE_GLOW = (1.00, 0.12, 0.00)

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    for ring in range(5, 0, -1):
        r_size = 22 + ring * 7
        r_alpha = (0.12 - ring*0.018) * (0.6 + 0.4*math.sin(t*2.5 + phase + ring))
        glColor4f(0.7, 0.0, 0.0, r_alpha)
        draw_circle(zx + sway*0.3, zy + lurch_y, r_size, 20)

    glColor4f(0.15, 0.30, 0.05, 0.25 + 0.1*math.sin(t*1.8+phase))
    draw_ellipse(zx+sway*0.3, zy-26+lurch_y, 11, 4, 16)

    glDisable(GL_BLEND)

    lstep_z =  shamble * 5
    rstep_z = -shamble * 5

    glColor3f(*FLESH2)
    glBegin(GL_POLYGON)
    for i, (ox,oy) in enumerate([(-5,0),(-8,1),(-9,3),(-6,5),(0,5),(3,3),(2,0)]):
        glVertex2f(zx+sway*0.4 - 4 + ox, zy - 26 + lurch_y + lstep_z + oy)
    glEnd()
    glColor3f(*BONE)
    for toe_x in [-8, -5, -2]:
        draw_line_thick(zx+sway*0.4-4+toe_x+1, zy-26+lurch_y+lstep_z+4,
                        zx+sway*0.4-4+toe_x-1, zy-26+lurch_y+lstep_z+7, 1.5)

    glColor3f(*FLESH2)
    glBegin(GL_POLYGON)
    for ox,oy in [(-2,0),(1,0),(4,2),(5,4),(2,5),(-2,4),(-3,2)]:
        glVertex2f(zx+sway*0.4+4+ox, zy-26+lurch_y+rstep_z+oy)
    glEnd()
    glColor3f(*BONE)
    for toe_x in [5, 8, 11]:
        draw_line_thick(zx+sway*0.4+4+toe_x-8, zy-26+lurch_y+rstep_z+4,
                        zx+sway*0.4+4+toe_x-10, zy-26+lurch_y+rstep_z+7, 1.5)

    glColor3f(*FLESH)
    draw_line_thick(zx+sway*0.5-3, zy-8+lurch_y, zx+sway*0.4-4, zy-24+lurch_y+lstep_z, 6)
    draw_line_thick(zx+sway*0.5+3, zy-8+lurch_y, zx+sway*0.4+5, zy-24+lurch_y+rstep_z, 6)

    glColor3f(*BONE)
    draw_line_thick(zx+sway*0.45-3, zy-12+lurch_y, zx+sway*0.4-3, zy-22+lurch_y+lstep_z, 2.5)
    glColor3f(*BLOOD)
    draw_line_thick(zx+sway*0.5+4, zy-10+lurch_y, zx+sway*0.45+5, zy-18+lurch_y+rstep_z, 2)

    glColor3f(*CLOTH)
    for rag_y in [zy-10, zy-16]:
        glBegin(GL_TRIANGLES)
        glVertex2f(zx+sway*0.5-8, rag_y+lurch_y)
        glVertex2f(zx+sway*0.5-3, rag_y+lurch_y+3)
        glVertex2f(zx+sway*0.5-10, rag_y+lurch_y+5)
        glEnd()

    glColor3f(*FLESH)
    glBegin(GL_POLYGON)
    glVertex2f(zx+sway-9, zy-8+lurch_y)
    glVertex2f(zx+sway+9, zy-8+lurch_y)
    glVertex2f(zx+sway+7, zy+8+lurch_y)
    glVertex2f(zx+sway-7, zy+8+lurch_y)
    glEnd()

    glColor3f(*ROT)
    draw_ellipse(zx+sway-3, zy+2+lurch_y, 3, 2.5, 8)
    draw_ellipse(zx+sway+4, zy-3+lurch_y, 2, 2, 8)

    glColor3f(*BONE)
    for rib in range(3):
        ry = zy - 2 + rib*4 + lurch_y
        glBegin(GL_LINE_STRIP)
        for i in range(8):
            a = math.pi*0.1 + i*math.pi*0.12
            glVertex2f(zx+sway+2+math.cos(a)*7, ry+math.sin(a)*3)
        glEnd()

    glColor3f(*CLOTH)
    glBegin(GL_POLYGON)
    glVertex2f(zx+sway-9, zy-8+lurch_y)
    glVertex2f(zx+sway+9, zy-8+lurch_y)
    glVertex2f(zx+sway+8, zy-1+lurch_y)
    glVertex2f(zx+sway+5, zy+3+lurch_y)
    glVertex2f(zx+sway-6, zy+2+lurch_y)
    glVertex2f(zx+sway-8, zy-1+lurch_y)
    glEnd()
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(*BLOOD2, 0.6)
    draw_ellipse(zx+sway, zy+1+lurch_y, 4, 3, 10)
    glDisable(GL_BLEND)

    glColor3f(*FLESH2)
    draw_line_thick(zx+sway, zy+8+lurch_y, zx+sway+head_tilt*0.3, zy+13+lurch_y, 5)

    hx = zx + sway + head_tilt*0.4
    hy = zy + 20 + lurch_y

    glColor3f(*FLESH)
    draw_ellipse(hx, hy, 8, 9.5, 20)
    glColor3f(*FLESH2)
    draw_circle(hx-6, hy+3, 3.5, 10)
    draw_circle(hx+5, hy+5, 2.5, 8)
    glColor3f(*ROT)
    draw_ellipse(hx+4, hy-2, 3, 2, 8)

    glColor3f(*BONE)
    draw_line_thick(hx+3, hy-4, hx+8, hy-1, 2)

    eye_pulse = 0.7 + 0.3*math.sin(t*8 + phase)
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.85)
    draw_ellipse(hx-3.5, hy+1, 3, 2.5, 12)
    draw_ellipse(hx+3.5, hy+1, 3, 2.5, 12)
    glColor4f(*EYE_GLOW, 0.35*eye_pulse)
    draw_ellipse(hx-3.5, hy+1, 5, 4, 12)
    draw_ellipse(hx+3.5, hy+1, 5, 4, 12)
    glDisable(GL_BLEND)
    glColor3f(*EYE_GLOW)
    draw_ellipse(hx-3.5, hy+1, 2.2, 1.8, 10)
    draw_ellipse(hx+3.5, hy+1, 2.2, 1.8, 10)
    glColor3f(0.8, 0.6, 0.0)
    draw_ellipse(hx-3.5, hy+1, 0.7, 1.4, 8)
    draw_ellipse(hx+3.5, hy+1, 0.7, 1.4, 8)

    mouth_open = 2.5 + 1.5*abs(math.sin(t*3.5+phase))
    glColor3f(0.08, 0.02, 0.02)
    draw_ellipse(hx, hy-4, 5, mouth_open+0.5, 12)
    glColor3f(*BONE)
    for i, tx in enumerate([-3.5, -1.5, 0.5, 2.5]):
        tooth_h = 2.0 if i % 2 == 0 else 2.8
        glBegin(GL_TRIANGLES)
        glVertex2f(hx+tx,     hy-3)
        glVertex2f(hx+tx+1.5, hy-3)
        glVertex2f(hx+tx+0.75, hy-3-tooth_h)
        glEnd()
    for tx in [-2.5, 0.5, 2.0]:
        glBegin(GL_TRIANGLES)
        glVertex2f(hx+tx,    hy-3-mouth_open*1.3)
        glVertex2f(hx+tx+2,  hy-3-mouth_open*1.3)
        glVertex2f(hx+tx+1,  hy-3-mouth_open*1.3+2.2)
        glEnd()
    glColor3f(*BLOOD2)
    drip_len = 3 + 2*abs(math.sin(t*2.2+phase))
    draw_line_thick(hx-1, hy-3-mouth_open, hx-1, hy-3-mouth_open-drip_len, 1.5)
    draw_line_thick(hx+2, hy-3-mouth_open, hx+2.5, hy-3-mouth_open-drip_len*0.7, 1)

    glColor3f(0.15, 0.10, 0.08)
    draw_ellipse(hx-1.5, hy-1.5, 1.2, 0.9, 8)
    draw_ellipse(hx+1.5, hy-1.5, 1.2, 0.9, 8)

    glColor3f(0.12, 0.10, 0.08)
    for i in range(7):
        hstrand_x = hx - 6 + i*2 + math.sin(t+i*1.3)*1.5
        glBegin(GL_TRIANGLES)
        glVertex2f(hstrand_x, hy+8)
        glVertex2f(hstrand_x+2, hy+8)
        glVertex2f(hstrand_x+1+math.sin(t*2+i), hy+8+4+i%3*2)
        glEnd()

    reach = math.sin(t*4.5 + phase) * 4

    lshoulder_x = zx+sway-7; lshoulder_y = zy+6+lurch_y
    lelbow_x = lshoulder_x - 10 + reach; lelbow_y = lshoulder_y - 4
    lhand_x  = lelbow_x - 8;             lhand_y  = lelbow_y + reach*0.5

    glColor3f(*FLESH)
    draw_line_thick(lshoulder_x, lshoulder_y, lelbow_x, lelbow_y, 5.5)
    glColor3f(*BONE)
    draw_circle(lelbow_x, lelbow_y, 3.5, 8)
    glColor3f(*FLESH2)
    draw_line_thick(lelbow_x, lelbow_y, lhand_x, lhand_y, 4.5)

    glColor3f(*BONE)
    for i, (cx_off, cy_off) in enumerate([(-2,4),(-0.5,5),(1,4.5),(2.5,3.5)]):
        claw_len = 4 + i%2*2
        draw_line_thick(lhand_x+cx_off, lhand_y+cy_off,
                        lhand_x+cx_off-(1+i*0.3), lhand_y+cy_off+claw_len, 1.5)
    glColor3f(*BLOOD)
    draw_line_thick(lhand_x-1, lhand_y+6, lhand_x-2.5, lhand_y+10, 1)

    rshoulder_x = zx+sway+7; rshoulder_y = zy+6+lurch_y
    relbow_x = rshoulder_x+9-reach*0.5; relbow_y = rshoulder_y+3+abs(reach)*0.5
    rhand_x  = relbow_x+7;              rhand_y  = relbow_y+reach

    glColor3f(*FLESH)
    draw_line_thick(rshoulder_x, rshoulder_y, relbow_x, relbow_y, 5.5)
    glColor3f(*BONE)
    draw_circle(relbow_x, relbow_y, 3, 8)
    glColor3f(*FLESH2)
    draw_line_thick(relbow_x, relbow_y, rhand_x, rhand_y, 4.5)

    glColor3f(*BONE)
    for i, (cx_off, cy_off) in enumerate([(0,4),(1.5,5),(3,4.5),(4.5,3)]):
        claw_len = 3.5 + i%2*2.5
        draw_line_thick(rhand_x+cx_off, rhand_y+cy_off,
                        rhand_x+cx_off+(0.5+i*0.4), rhand_y+cy_off+claw_len, 1.5)
    glColor3f(*BLOOD2)
    draw_line_thick(rhand_x+3, rhand_y+5, rhand_x+3.5, rhand_y+9, 1.2)
    draw_line_thick(rhand_x+1, rhand_y+6, rhand_x+0.5, rhand_y+8.5, 1)

    glColor3f(*BLOOD)
    draw_ellipse(zx+sway+1, zy+2+lurch_y, 2.5, 2, 8)
    glColor3f(0.05, 0.01, 0.01)
    draw_ellipse(zx+sway+1, zy+2+lurch_y, 1.5, 1.2, 8)

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(*EYE_GLOW, 0.12*eye_pulse)
    for ray in range(5):
        ra = -math.pi/2 + (ray-2)*0.25
        rlen = 12 + 4*math.sin(t*5+ray+phase)
        draw_line_thick(hx-3.5, hy+1, hx-3.5+math.cos(ra)*rlen, hy+1+math.sin(ra)*rlen, 1.0)
        draw_line_thick(hx+3.5, hy+1, hx+3.5+math.cos(ra)*rlen, hy+1+math.sin(ra)*rlen, 1.0)
    glDisable(GL_BLEND)


def draw_bullet(bx, by):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1.0, 1.0, 0.0, 0.3)
    draw_circle(bx, by, 7, 10)
    glDisable(GL_BLEND)
    glColor3f(1.0, 0.95, 0.0)
    glRectf(bx-3, by-3, bx+3, by+3)


def draw_hp_bar(health):
    # Semi-transparent dark background panel behind the whole HUD area
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.0, 0.0, 0.0, 0.55)
    glRectf(8, 478, 230, 574)
    glDisable(GL_BLEND)

    # Bar background
    glColor3f(0.2, 0.05, 0.05); glRectf(15, 540, 215, 558)
    fill = health / 100.0
    r = 1.0-fill*0.5; g = fill*0.9; b = 0.1
    glColor3f(r, g, b); glRectf(15, 540, 15+200*fill, 558)
    glColor3f(0.6, 0.6, 0.6)
    glBegin(GL_LINE_LOOP)
    glVertex2f(15,540); glVertex2f(215,540); glVertex2f(215,558); glVertex2f(15,558)
    glEnd()


def draw_controls_bg():
    """Dark pill behind the controls hint at bottom."""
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


# ─────────────────────────────────────────────
#  GAME LOGIC
# ─────────────────────────────────────────────
def spawn_hp():
    global hp_pack
    side = random.randint(0,3); spd = 150.0
    if   side==0: hp_pack = {"active":True,"x":-50,"y":random.uniform(50,550),"dx":spd,"dy":0}
    elif side==1: hp_pack = {"active":True,"x":850,"y":random.uniform(50,550),"dx":-spd,"dy":0}
    elif side==2: hp_pack = {"active":True,"x":random.uniform(50,750),"y":650,"dx":0,"dy":-spd}
    else:         hp_pack = {"active":True,"x":random.uniform(50,750),"y":-50,"dx":0,"dy":spd}

def spawn_zombie():
    angle = random.uniform(0, 2*math.pi)
    spd = {1:90,2:130,3:175}[current_level] + random.randint(0,20)
    zombies.append({"x":400+math.cos(angle)*480,"y":300+math.sin(angle)*480,"speed":spd})

def update_level():
    target = {1:5,2:7,3:10}[current_level]
    while len(zombies) < target: spawn_zombie()
    while len(zombies) > target: zombies.pop()
    for z in zombies: z["speed"] = {1:90,2:130,3:175}[current_level]

def reset_game(level, continuous):
    global player, zombies, bullets, hp_pack, last_hp_spawn
    global current_level, continuous_mode, game_over, menu_mode, game_start_time
    player = {"x":400,"y":300,"health":100,"kills":0,"lastDx":0,"lastDy":-1}
    zombies.clear(); bullets.clear(); particles.clear()
    hp_pack = {"active":False}
    last_hp_spawn = time.time()
    current_level = level; continuous_mode = continuous
    game_start_time = time.time()
    update_level()
    game_over = False; menu_mode = False


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    global last_frame, last_shoot_time, last_hp_spawn
    global game_started, menu_mode, game_over, continuous_mode, current_level
    global player, zombies, bullets, hp_pack

    if not glfw.init(): sys.exit("GLFW init failed")
    glfw.window_hint(glfw.RESIZABLE, False)
    win = glfw.create_window(W, H, "LAST STAND", None, None)
    glfw.make_context_current(win)
    glfw.swap_interval(1)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    prev_keys = {}

    last_frame = time.time()
    t_global   = 0.0

    while not glfw.window_should_close(win):
        now = time.time()
        dt  = now - last_frame; last_frame = now
        t_global += dt

        glfw.poll_events()

        cur_keys = {}
        for k in [glfw.KEY_ENTER, glfw.KEY_1, glfw.KEY_2, glfw.KEY_3,
                  glfw.KEY_C, glfw.KEY_E, glfw.KEY_M, glfw.KEY_ESCAPE]:
            cur_keys[k] = glfw.get_key(win, k) == glfw.PRESS

        def pressed(k): return cur_keys.get(k) and not prev_keys.get(k)

        glViewport(0, 0, W, H)
        set_ortho()
        glClearColor(0,0,0,1); glClear(GL_COLOR_BUFFER_BIT)

        # ── TITLE SCREEN ───────────────────────────────
        if not game_started:
            draw_menu_bg(t_global)
            flick = 1.0 if math.sin(t_global*7)<0.85 else 0.4
            render_string_centered("LAST STAND", 370, 1.8, flick, 0.1*flick, 0.1*flick)
            blink = abs(math.sin(t_global*2))
            render_string_centered("PRESS ENTER", 260, 0.6, blink, blink, blink)
            render_string_centered("SURVIVE THE APOCALYPSE", 220, 0.38, 0.9, 0.5, 0.1)
            if pressed(glfw.KEY_ENTER): menu_mode = True; game_started = True

        # ── MENU ───────────────────────────────────────
        elif menu_mode:
            draw_menu_bg(t_global)
            render_string_centered("SELECT LEVEL", 490, 1.1, 0.2, 0.9, 1.0)
            render_string_centered("PRESS 1  LEVEL 1  EASY",     420, 0.55, 0.5, 1, 0.5)
            render_string_centered("PRESS 2  LEVEL 2  NORMAL",   375, 0.55, 1, 0.9, 0.3)
            render_string_centered("PRESS 3  LEVEL 3  HARD",     330, 0.55, 1, 0.35, 0.15)
            render_string_centered("PRESS C  CONTINUOUS MODE",   275, 0.48, 1, 1, 0.1)
            render_string_centered("PRESS E  EXIT",              210, 0.55, 1, 0.25, 0.25)
            if pressed(glfw.KEY_1): reset_game(1, False)
            if pressed(glfw.KEY_2): reset_game(2, False)
            if pressed(glfw.KEY_3): reset_game(3, False)
            if pressed(glfw.KEY_C): reset_game(1, True)
            if pressed(glfw.KEY_E) or pressed(glfw.KEY_ESCAPE): break

        # ── GAME OVER ──────────────────────────────────
        elif game_over:
            draw_menu_bg(t_global)
            flick = 1.0 if math.sin(t_global*9)<0.9 else 0.2
            render_string_centered("GAME OVER", 360, 1.5, flick, 0, 0)
            render_string_centered("KILLS " + str(player["kills"]), 295, 0.8, 1, 1, 1)
            render_string_centered("PRESS M FOR MENU", 240, 0.5, 0.9, 0.9, 0.9)
            update_draw_particles(dt)
            if pressed(glfw.KEY_M): menu_mode = True

        # ── GAMEPLAY ───────────────────────────────────
        else:
            if continuous_mode:
                elapsed = now - game_start_time
                cycle = int(elapsed / 60) % 3
                new_level = cycle + 1
                if new_level != current_level:
                    current_level = new_level; update_level()

            if now - last_hp_spawn >= 30.0:
                spawn_hp(); last_hp_spawn = now

            draw_background(t_global)
            draw_arena_grid(t_global)

            spd = 340.0 * dt
            moved = False
            if glfw.get_key(win, glfw.KEY_UP)    == glfw.PRESS: player["y"]+=spd; player["lastDy"]=1;  player["lastDx"]=0; moved=True
            if glfw.get_key(win, glfw.KEY_DOWN)  == glfw.PRESS: player["y"]-=spd; player["lastDy"]=-1; player["lastDx"]=0; moved=True
            if glfw.get_key(win, glfw.KEY_LEFT)  == glfw.PRESS: player["x"]-=spd; player["lastDx"]=-1; player["lastDy"]=0; moved=True
            if glfw.get_key(win, glfw.KEY_RIGHT) == glfw.PRESS: player["x"]+=spd; player["lastDx"]=1;  player["lastDy"]=0; moved=True
            player["x"] = max(15, min(785, player["x"]))
            player["y"] = max(20, min(580, player["y"]))

            if glfw.get_key(win, glfw.KEY_SPACE) == glfw.PRESS and now-last_shoot_time > 0.13:
                bullets.append({"x":player["x"],"y":player["y"]+2,
                                 "dx":player["lastDx"],"dy":player["lastDy"]})
                last_shoot_time = now

            if hp_pack.get("active"):
                hp_pack["x"] += hp_pack["dx"]*dt
                hp_pack["y"] += hp_pack["dy"]*dt
                pulse = 0.85 + 0.12*math.sin(t_global*5)
                draw_heart(hp_pack["x"], hp_pack["y"], pulse)
                dx = player["x"]-hp_pack["x"]; dy = player["y"]-hp_pack["y"]
                if math.hypot(dx,dy) < 30:
                    player["health"] = min(100, player["health"]+30)
                    hp_pack["active"] = False
                    spawn_particles(hp_pack["x"],hp_pack["y"],16,(0.2,1,0.4))
                if hp_pack["x"]<-100 or hp_pack["x"]>900 or hp_pack["y"]<-100 or hp_pack["y"]>700:
                    hp_pack["active"] = False

            draw_human_player(player["x"], player["y"],
                              player["lastDx"], player["lastDy"], t_global)

            for z in zombies:
                dx = player["x"]-z["x"]; dy = player["y"]-z["y"]
                d = math.hypot(dx, dy)
                if d > 0:
                    z["x"] += (dx/d)*z["speed"]*dt
                    z["y"] += (dy/d)*z["speed"]*dt
                draw_zombie(z["x"], z["y"], t_global)
                if d < 28:
                    player["health"] -= 70*dt

            dead_bullets = []
            for b in bullets:
                b["x"] += b["dx"]*800*dt
                b["y"] += b["dy"]*800*dt
                hit = False
                for z in zombies:
                    if abs(b["x"]-z["x"])<20 and abs(b["y"]-z["y"])<20:
                        spawn_particles(z["x"], z["y"], 18, (0.7,0.05,0.02))
                        a = random.uniform(0,2*math.pi)
                        z["x"]=400+math.cos(a)*500; z["y"]=300+math.sin(a)*500
                        player["kills"]+=1; hit=True; break
                if hit or b["x"]<0 or b["x"]>800 or b["y"]<0 or b["y"]>600:
                    dead_bullets.append(b)
                else:
                    draw_bullet(b["x"], b["y"])
            for b in dead_bullets: bullets.remove(b)

            update_draw_particles(dt)

            # ── HUD — draw dark backing panel, then bright text
            draw_hp_bar(max(0, player["health"]))
            # HP label — bright green-white, with shadow outline
            render_string("HP", 20, 562, 0.38, 1.0, 0.95, 0.95)
            # Level — bright cyan
            render_string("LEVEL "+str(current_level), 20, 515, 0.55, 0.3, 1.0, 0.4)
            # Kills — bright white/yellow
            render_string("KILLS "+str(player["kills"]), 20, 485, 0.48, 1.0, 1.0, 0.3)
            if continuous_mode:
                render_string("AUTO", 680, 572, 0.38, 1, 1, 0.1)
            # Controls hint — draw dark backing, then dim white text
            draw_controls_bg()
            render_string("ARROWS MOVE  SPACE SHOOT", 220, 10, 0.32, 0.85, 0.85, 0.85)

            if player["health"] <= 0:
                game_over = True
                spawn_particles(player["x"], player["y"], 30, (1,0.1,0))

        prev_keys = dict(cur_keys)
        glfw.swap_buffers(win)

    glfw.terminate()


if __name__ == "__main__":
    main()
