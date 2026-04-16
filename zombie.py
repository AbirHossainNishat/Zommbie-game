 
import math
from OpenGL.GL import *


# ── Internal shared helpers (local copies to avoid circular imports) ──────────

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


# ── Public draw function ──────────────────────────────────────────────────────

def draw_zombie(zx, zy, t):
    phase     = (zx*0.031 + zy*0.017)
    shamble   = math.sin(t*6.5 + phase)
    sway      = math.sin(t*3.2 + phase)*3.5
    head_tilt = math.sin(t*2.1 + phase)*6
    lurch_y   = abs(math.sin(t*6.5 + phase))*2.5

    FLESH    = (0.38, 0.30, 0.20)
    FLESH2   = (0.28, 0.22, 0.14)
    BONE     = (0.82, 0.80, 0.68)
    BLOOD    = (0.55, 0.04, 0.02)
    BLOOD2   = (0.80, 0.08, 0.04)
    ROT      = (0.22, 0.28, 0.10)
    CLOTH    = (0.18, 0.14, 0.10)
    EYE_GLOW = (1.00, 0.12, 0.00)

    L = _draw_line_thick

    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Aura rings
    for ring in range(5, 0, -1):
        r_size  = 22 + ring*7
        r_alpha = (0.12-ring*0.018)*(0.6+0.4*math.sin(t*2.5+phase+ring))
        glColor4f(0.7, 0.0, 0.0, r_alpha)
        _draw_circle(zx+sway*0.3, zy+lurch_y, r_size, 20)

    glColor4f(0.15, 0.30, 0.05, 0.25+0.1*math.sin(t*1.8+phase))
    _draw_ellipse(zx+sway*0.3, zy-26+lurch_y, 11, 4, 16)
    glDisable(GL_BLEND)

    lstep_z =  shamble*5
    rstep_z = -shamble*5

    # Left foot
    glColor3f(*FLESH2)
    glBegin(GL_POLYGON)
    for ox,oy in [(-5,0),(-8,1),(-9,3),(-6,5),(0,5),(3,3),(2,0)]:
        glVertex2f(zx+sway*0.4-4+ox, zy-26+lurch_y+lstep_z+oy)
    glEnd()
    glColor3f(*BONE)
    for toe_x in [-8,-5,-2]:
        L(zx+sway*0.4-4+toe_x+1, zy-26+lurch_y+lstep_z+4,
          zx+sway*0.4-4+toe_x-1, zy-26+lurch_y+lstep_z+7, 1.5)

    # Right foot
    glColor3f(*FLESH2)
    glBegin(GL_POLYGON)
    for ox,oy in [(-2,0),(1,0),(4,2),(5,4),(2,5),(-2,4),(-3,2)]:
        glVertex2f(zx+sway*0.4+4+ox, zy-26+lurch_y+rstep_z+oy)
    glEnd()
    glColor3f(*BONE)
    for toe_x in [5,8,11]:
        L(zx+sway*0.4+4+toe_x-8, zy-26+lurch_y+rstep_z+4,
          zx+sway*0.4+4+toe_x-10, zy-26+lurch_y+rstep_z+7, 1.5)

    # Legs
    glColor3f(*FLESH)
    L(zx+sway*0.5-3, zy-8+lurch_y, zx+sway*0.4-4, zy-24+lurch_y+lstep_z, 6)
    L(zx+sway*0.5+3, zy-8+lurch_y, zx+sway*0.4+5, zy-24+lurch_y+rstep_z, 6)
    glColor3f(*BONE)
    L(zx+sway*0.45-3, zy-12+lurch_y, zx+sway*0.4-3, zy-22+lurch_y+lstep_z, 2.5)
    glColor3f(*BLOOD)
    L(zx+sway*0.5+4, zy-10+lurch_y, zx+sway*0.45+5, zy-18+lurch_y+rstep_z, 2)

    # Ragged cloth strips
    glColor3f(*CLOTH)
    for rag_y in [zy-10, zy-16]:
        glBegin(GL_TRIANGLES)
        glVertex2f(zx+sway*0.5-8, rag_y+lurch_y)
        glVertex2f(zx+sway*0.5-3, rag_y+lurch_y+3)
        glVertex2f(zx+sway*0.5-10, rag_y+lurch_y+5)
        glEnd()

    # Torso / body
    glColor3f(*FLESH)
    glBegin(GL_POLYGON)
    glVertex2f(zx+sway-9, zy-8+lurch_y);  glVertex2f(zx+sway+9, zy-8+lurch_y)
    glVertex2f(zx+sway+7, zy+8+lurch_y);  glVertex2f(zx+sway-7, zy+8+lurch_y)
    glEnd()
    glColor3f(*ROT)
    _draw_ellipse(zx+sway-3, zy+2+lurch_y, 3, 2.5, 8)
    _draw_ellipse(zx+sway+4, zy-3+lurch_y, 2, 2, 8)

    # Exposed rib bones
    glColor3f(*BONE)
    for rib in range(3):
        ry = zy-2 + rib*4 + lurch_y
        glBegin(GL_LINE_STRIP)
        for i in range(8):
            a = math.pi*0.1 + i*math.pi*0.12
            glVertex2f(zx+sway+2+math.cos(a)*7, ry+math.sin(a)*3)
        glEnd()

    # Torn clothing overlay
    glColor3f(*CLOTH)
    glBegin(GL_POLYGON)
    glVertex2f(zx+sway-9, zy-8+lurch_y);  glVertex2f(zx+sway+9, zy-8+lurch_y)
    glVertex2f(zx+sway+8, zy-1+lurch_y);  glVertex2f(zx+sway+5, zy+3+lurch_y)
    glVertex2f(zx+sway-6, zy+2+lurch_y);  glVertex2f(zx+sway-8, zy-1+lurch_y)
    glEnd()
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(*BLOOD2, 0.6)
    _draw_ellipse(zx+sway, zy+1+lurch_y, 4, 3, 10)
    glDisable(GL_BLEND)

    # Neck
    glColor3f(*FLESH2)
    L(zx+sway, zy+8+lurch_y, zx+sway+head_tilt*0.3, zy+13+lurch_y, 5)

    # Head
    hx = zx + sway + head_tilt*0.4
    hy = zy + 20 + lurch_y

    glColor3f(*FLESH);  _draw_ellipse(hx, hy, 8, 9.5, 20)
    glColor3f(*FLESH2); _draw_circle(hx-6, hy+3, 3.5, 10)
    _draw_circle(hx+5, hy+5, 2.5, 8)
    glColor3f(*ROT);    _draw_ellipse(hx+4, hy-2, 3, 2, 8)
    glColor3f(*BONE);   L(hx+3, hy-4, hx+8, hy-1, 2)

    # Eyes
    eye_pulse = 0.7 + 0.3*math.sin(t*8+phase)
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0,0,0, 0.85)
    _draw_ellipse(hx-3.5, hy+1, 3, 2.5, 12)
    _draw_ellipse(hx+3.5, hy+1, 3, 2.5, 12)
    glColor4f(*EYE_GLOW, 0.35*eye_pulse)
    _draw_ellipse(hx-3.5, hy+1, 5, 4, 12)
    _draw_ellipse(hx+3.5, hy+1, 5, 4, 12)
    glDisable(GL_BLEND)
    glColor3f(*EYE_GLOW)
    _draw_ellipse(hx-3.5, hy+1, 2.2, 1.8, 10)
    _draw_ellipse(hx+3.5, hy+1, 2.2, 1.8, 10)
    glColor3f(0.8, 0.6, 0.0)
    _draw_ellipse(hx-3.5, hy+1, 0.7, 1.4, 8)
    _draw_ellipse(hx+3.5, hy+1, 0.7, 1.4, 8)

    # Mouth and jagged teeth
    mouth_open = 2.5 + 1.5*abs(math.sin(t*3.5+phase))
    glColor3f(0.08, 0.02, 0.02)
    _draw_ellipse(hx, hy-4, 5, mouth_open+0.5, 12)
    glColor3f(*BONE)
    for i, tx in enumerate([-3.5,-1.5,0.5,2.5]):
        tooth_h = 2.0 if i%2==0 else 2.8
        glBegin(GL_TRIANGLES)
        glVertex2f(hx+tx,      hy-3)
        glVertex2f(hx+tx+1.5,  hy-3)
        glVertex2f(hx+tx+0.75, hy-3-tooth_h)
        glEnd()
    for tx in [-2.5, 0.5, 2.0]:
        glBegin(GL_TRIANGLES)
        glVertex2f(hx+tx,   hy-3-mouth_open*1.3)
        glVertex2f(hx+tx+2, hy-3-mouth_open*1.3)
        glVertex2f(hx+tx+1, hy-3-mouth_open*1.3+2.2)
        glEnd()

    # Drool drips
    glColor3f(*BLOOD2)
    drip_len = 3 + 2*abs(math.sin(t*2.2+phase))
    L(hx-1, hy-3-mouth_open, hx-1, hy-3-mouth_open-drip_len, 1.5)
    L(hx+2, hy-3-mouth_open, hx+2.5, hy-3-mouth_open-drip_len*0.7, 1)

    glColor3f(0.15, 0.10, 0.08)
    _draw_ellipse(hx-1.5, hy-1.5, 1.2, 0.9, 8)
    _draw_ellipse(hx+1.5, hy-1.5, 1.2, 0.9, 8)

    # Matted hair strands
    glColor3f(0.12, 0.10, 0.08)
    for i in range(7):
        hstrand_x = hx - 6 + i*2 + math.sin(t+i*1.3)*1.5
        glBegin(GL_TRIANGLES)
        glVertex2f(hstrand_x, hy+8)
        glVertex2f(hstrand_x+2, hy+8)
        glVertex2f(hstrand_x+1+math.sin(t*2+i), hy+8+4+i%3*2)
        glEnd()

    # Left reaching arm and claws
    reach = math.sin(t*4.5+phase)*4
    lshoulder_x = zx+sway-7; lshoulder_y = zy+6+lurch_y
    lelbow_x = lshoulder_x-10+reach; lelbow_y = lshoulder_y-4
    lhand_x  = lelbow_x-8;           lhand_y  = lelbow_y+reach*0.5

    glColor3f(*FLESH); L(lshoulder_x, lshoulder_y, lelbow_x, lelbow_y, 5.5)
    glColor3f(*BONE);  _draw_circle(lelbow_x, lelbow_y, 3.5, 8)
    glColor3f(*FLESH2); L(lelbow_x, lelbow_y, lhand_x, lhand_y, 4.5)
    glColor3f(*BONE)
    for i,(cx_off,cy_off) in enumerate([(-2,4),(-0.5,5),(1,4.5),(2.5,3.5)]):
        claw_len = 4+i%2*2
        L(lhand_x+cx_off, lhand_y+cy_off,
          lhand_x+cx_off-(1+i*0.3), lhand_y+cy_off+claw_len, 1.5)
    glColor3f(*BLOOD); L(lhand_x-1, lhand_y+6, lhand_x-2.5, lhand_y+10, 1)

    # Right dragging arm and claws
    rshoulder_x = zx+sway+7; rshoulder_y = zy+6+lurch_y
    relbow_x = rshoulder_x+9-reach*0.5; relbow_y = rshoulder_y+3+abs(reach)*0.5
    rhand_x  = relbow_x+7;              rhand_y  = relbow_y+reach

    glColor3f(*FLESH); L(rshoulder_x, rshoulder_y, relbow_x, relbow_y, 5.5)
    glColor3f(*BONE);  _draw_circle(relbow_x, relbow_y, 3, 8)
    glColor3f(*FLESH2); L(relbow_x, relbow_y, rhand_x, rhand_y, 4.5)
    glColor3f(*BONE)
    for i,(cx_off,cy_off) in enumerate([(0,4),(1.5,5),(3,4.5),(4.5,3)]):
        claw_len = 3.5+i%2*2.5
        L(rhand_x+cx_off, rhand_y+cy_off,
          rhand_x+cx_off+(0.5+i*0.4), rhand_y+cy_off+claw_len, 1.5)
    glColor3f(*BLOOD2)
    L(rhand_x+3, rhand_y+5, rhand_x+3.5, rhand_y+9, 1.2)
    L(rhand_x+1, rhand_y+6, rhand_x+0.5, rhand_y+8.5, 1)

    # Gut wound
    glColor3f(*BLOOD); _draw_ellipse(zx+sway+1, zy+2+lurch_y, 2.5, 2, 8)
    glColor3f(0.05,0.01,0.01); _draw_ellipse(zx+sway+1, zy+2+lurch_y, 1.5, 1.2, 8)

    # Eye glow rays
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(*EYE_GLOW, 0.12*eye_pulse)
    for ray in range(5):
        ra   = -math.pi/2 + (ray-2)*0.25
        rlen = 12 + 4*math.sin(t*5+ray+phase)
        L(hx-3.5, hy+1, hx-3.5+math.cos(ra)*rlen, hy+1+math.sin(ra)*rlen, 1.0)
        L(hx+3.5, hy+1, hx+3.5+math.cos(ra)*rlen, hy+1+math.sin(ra)*rlen, 1.0)
    glDisable(GL_BLEND)
