 
import math
import time
from OpenGL.GL import *

# last_shoot_time is shared with main; we read it via a getter injected at runtime.
_get_last_shoot_time = None


def set_shoot_time_getter(fn):
    """Called by main.py to inject access to last_shoot_time."""
    global _get_last_shoot_time
    _get_last_shoot_time = fn


# ── Internal shared helpers (duplicated locally to avoid circular imports) ────

def _draw_line_thick(x1, y1, x2, y2, thick):
    dx, dy = x2-x1, y2-y1
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux = (dx/length)*(thick/2); uy = (dy/length)*(thick/2)
    glBegin(GL_QUADS)
    glVertex2f(x1-uy, y1+ux); glVertex2f(x2-uy, y2+ux)
    glVertex2f(x2+uy, y2-ux); glVertex2f(x1+uy, y1-ux)
    glEnd()


def _draw_circle(cx, cy, r, segments=30):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments+1):
        a = i*2*math.pi/segments
        glVertex2f(cx+math.cos(a)*r, cy+math.sin(a)*r)
    glEnd()


def _draw_ellipse(cx, cy, rx, ry, segments=24):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments+1):
        a = i*2*math.pi/segments
        glVertex2f(cx+math.cos(a)*rx, cy+math.sin(a)*ry)
    glEnd()


def _draw_rounded_rect(x, y, w, h, r=3, segs=8):
    glBegin(GL_POLYGON)
    for corner_x, corner_y, start_a in [
        (x+r,   y+h-r, math.pi/2),
        (x+w-r, y+h-r, 0),
        (x+w-r, y+r,   -math.pi/2),
        (x+r,   y+r,    math.pi),
    ]:
        for i in range(segs+1):
            a = start_a + i*(math.pi/2)/segs
            glVertex2f(corner_x+math.cos(a)*r, corner_y+math.sin(a)*r)
    glEnd()


# ── Public draw function ──────────────────────────────────────────────────────

def draw_human_player(px, py, gdx, gdy, t):
    SKIN   = (0.95, 0.78, 0.60)
    VEST   = (0.25, 0.40, 0.20)
    PANTS  = (0.20, 0.22, 0.30)
    BOOT   = (0.15, 0.12, 0.10)
    HELMET = (0.22, 0.28, 0.18)
    GUN_C  = (0.18, 0.18, 0.18)

    moving    = (gdx != 0 or gdy != 0)
    walk_freq = 8.0
    bob   =  math.sin(t*walk_freq) * (3.0 if moving else 0)
    lstep =  math.sin(t*walk_freq) * (5.0 if moving else 0)
    rstep = -math.sin(t*walk_freq) * (5.0 if moving else 0)

    L = _draw_line_thick

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.3, 0.8, 0.3, 0.10+0.04*math.sin(t*3))
    _draw_circle(px, py+bob, 26, 24)
    glDisable(GL_BLEND)

    # Boots
    glColor3f(*BOOT)
    _draw_rounded_rect(px-9, py-28+lstep, 7, 5, 2)
    _draw_rounded_rect(px+2, py-28+rstep, 7, 5, 2)

    # Legs
    glColor3f(*PANTS)
    L(px-5, py-8+bob, px-6, py-22+lstep, 5.5)
    L(px+5, py-8+bob, px+6, py-22+rstep, 5.5)
    glColor3f(0.28, 0.30, 0.40)
    _draw_circle(px-6, py-20+lstep, 3, 10)
    _draw_circle(px+6, py-20+rstep, 3, 10)

    # Torso / vest
    glColor3f(*VEST)
    _draw_rounded_rect(px-8, py-8+bob, 16, 18, 3)
    glColor3f(0.30, 0.46, 0.24)
    glRectf(px-3, py-6+bob, px+3, py+8+bob)
    glColor3f(0.18, 0.28, 0.14)
    glRectf(px-7, py+2+bob, px-4, py+7+bob)
    glRectf(px+4, py+2+bob, px+7, py+7+bob)

    # Neck
    glColor3f(*SKIN)
    _draw_rounded_rect(px-2, py+8+bob, 4, 5, 1)

    # Head
    glColor3f(*SKIN)
    _draw_ellipse(px, py+19+bob, 7, 8, 24)
    _draw_ellipse(px-7, py+19+bob, 2, 3, 12)
    _draw_ellipse(px+7, py+19+bob, 2, 3, 12)

    # Eyes
    glColor3f(0.95, 0.95, 0.95)
    _draw_ellipse(px-3, py+20+bob, 2.0, 1.5, 12)
    _draw_ellipse(px+3, py+20+bob, 2.0, 1.5, 12)
    glColor3f(0.1, 0.3, 0.9)
    _draw_circle(px-3, py+20+bob, 1.0, 8)
    _draw_circle(px+3, py+20+bob, 1.0, 8)
    glColor3f(0, 0, 0)
    _draw_circle(px-3, py+20+bob, 0.5, 6)
    _draw_circle(px+3, py+20+bob, 0.5, 6)

    # Nose / mouth
    glColor3f(0.80, 0.62, 0.46)
    glBegin(GL_TRIANGLES)
    glVertex2f(px, py+17+bob); glVertex2f(px-1.5, py+16+bob); glVertex2f(px+1.5, py+16+bob)
    glEnd()
    glColor3f(0.60, 0.38, 0.30)
    L(px-2.5, py+14.5+bob, px+2.5, py+14.5+bob, 1.2)

    # Helmet
    glColor3f(*HELMET)
    glBegin(GL_POLYGON)
    for i in range(13):
        a = math.pi + i*math.pi/12
        glVertex2f(px+math.cos(a)*8.5, py+19+bob+math.sin(a)*9)
    glVertex2f(px+8.5, py+17+bob); glVertex2f(px-8.5, py+17+bob)
    glEnd()
    glColor3f(0.18, 0.23, 0.15)
    glRectf(px-9, py+16+bob, px+9, py+18+bob)
    glColor3f(0.30, 0.25, 0.18)
    L(px-7, py+17+bob, px-5, py+13+bob, 1.5)
    L(px+7, py+17+bob, px+5, py+13+bob, 1.5)

    # Dominant arm + gun
    arm_len1, arm_len2 = 9.0, 9.0
    perp_x = -gdy*4;  perp_y = gdx*4
    elbow_x = px + gdx*arm_len1 + perp_x
    elbow_y = py+4+bob + gdy*arm_len1 + perp_y
    hand_x  = elbow_x + gdx*arm_len2
    hand_y  = elbow_y + gdy*arm_len2

    glColor3f(*VEST)
    L(px+gdx*2, py+4+bob, elbow_x, elbow_y, 5)
    glColor3f(*SKIN)
    L(elbow_x, elbow_y, hand_x, hand_y, 4)
    glColor3f(0.22, 0.36, 0.18)
    _draw_circle(elbow_x, elbow_y, 3, 10)

    # Off-hand arm
    back_gdx = -gdx*0.4; back_gdy = -gdy*0.4-0.6
    blen = math.hypot(back_gdx, back_gdy)
    if blen > 0: back_gdx /= blen; back_gdy /= blen
    belbow_x = px + back_gdx*8; belbow_y = py+2+bob + back_gdy*8
    bhand_x  = belbow_x + back_gdx*7; bhand_y = belbow_y + back_gdy*7
    glColor3f(0.20, 0.33, 0.16)
    L(px+back_gdx*2, py+3+bob, belbow_x, belbow_y, 4.5)
    glColor3f(*SKIN)
    L(belbow_x, belbow_y, bhand_x, bhand_y, 3.5)

    # Gun
    glColor3f(*GUN_C)
    L(hand_x, hand_y, hand_x+gdx*12, hand_y+gdy*12, 4.5)
    mag_x = hand_x + gdx*5 - gdy*4; mag_y = hand_y + gdy*5 + gdx*4
    L(hand_x+gdx*5, hand_y+gdy*5, mag_x, mag_y, 3)
    glColor3f(0.40, 0.40, 0.42)
    L(hand_x+gdx*8, hand_y+gdy*8, hand_x+gdx*14, hand_y+gdy*14, 2.5)
    glColor3f(0.28, 0.20, 0.15)
    L(hand_x+gdx*3, hand_y+gdy*3, hand_x+gdx*3-gdy*5, hand_y+gdy*3+gdx*5, 3)

    # Muzzle flash
    last_shoot = _get_last_shoot_time() if _get_last_shoot_time else 0.0
    if last_shoot and (time.time()-last_shoot) < 0.07:
        mx = hand_x+gdx*16; my = hand_y+gdy*16
        glColor3f(1.0, 0.95, 0.4); _draw_circle(mx, my, 6, 8)
        glColor3f(1.0, 0.6,  0.1); _draw_circle(mx, my, 3, 6)
        glColor3f(1.0, 1.0,  0.5)
        for i in range(6):
            ra = i*math.pi/3 + t*20
            L(mx, my, mx+math.cos(ra)*10, my+math.sin(ra)*10, 1.2)


def draw_bullet(bx, by):
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1.0, 1.0, 0.0, 0.3)
    _draw_circle(bx, by, 7, 10)
    glDisable(GL_BLEND)
    glColor3f(1.0, 0.95, 0.0)
    glRectf(bx-3, by-3, bx+3, by+3)


def draw_heart(cx, cy, scale):
    """Health-pack heart icon."""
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
