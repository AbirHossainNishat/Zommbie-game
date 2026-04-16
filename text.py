 

import math
from OpenGL.GL import *

W, H = 800, 600


def draw_line_thick(x1, y1, x2, y2, thick):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux = (dx / length) * (thick / 2)
    uy = (dy / length) * (thick / 2)
    glBegin(GL_QUADS)
    glVertex2f(x1 - uy, y1 + ux)
    glVertex2f(x2 - uy, y2 + ux)
    glVertex2f(x2 + uy, y2 - ux)
    glVertex2f(x1 + uy, y1 - ux)
    glEnd()


def draw_letter(c, x, y, s):
    w = 20 * s; h = 30 * s; t = 4 * s; m = h / 2; mw = w / 2
    c = c.upper()
    L = draw_line_thick
    if   c == 'A': L(x,y,x+mw,y+h,t); L(x+w,y,x+mw,y+h,t); L(x+mw/2,y+m,x+w-mw/2,y+m,t)
    elif c == 'B': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+h,t)
    elif c == 'C': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c == 'D': L(x,y,x,y+h,t); L(x,y+h,x+w*.7,y+h,t); L(x+w*.7,y+h,x+w,y+m,t); L(x+w,y+m,x+w*.7,y,t); L(x,y,x+w*.7,y,t)
    elif c == 'E': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w*.7,y+m,t); L(x,y,x+w,y,t)
    elif c == 'F': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y+m,x+w*.7,y+m,t)
    elif c == 'G': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+m,t); L(x+mw,y+m,x+w,y+m,t)
    elif c == 'H': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
    elif c == 'I': L(x+mw,y,x+mw,y+h,t); L(x,y+h,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c == 'J': L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t); L(x,y,x,y+m,t)
    elif c == 'K': L(x,y,x,y+h,t); L(x,y+m,x+w,y+h,t); L(x,y+m,x+w,y,t)
    elif c == 'L': L(x,y,x,y+h,t); L(x,y,x+w,y,t)
    elif c == 'M': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+h,x+mw,y+m,t); L(x+w,y+h,x+mw,y+m,t)
    elif c == 'N': L(x,y,x,y+h,t); L(x,y+h,x+w,y,t); L(x+w,y,x+w,y+h,t)
    elif c == 'O': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c == 'P': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y+h,x+w,y+m,t); L(x,y+m,x+w,y+m,t)
    elif c == 'Q': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t); L(x+mw,y+m,x+w,y-s*5,t)
    elif c == 'R': L(x,y,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y+h,x+w,y+m,t); L(x,y+m,x+w,y+m,t); L(x+mw,y+m,x+w,y,t)
    elif c == 'S': L(x,y+h,x+w,y+h,t); L(x,y+h,x,y+m,t); L(x,y+m,x+w,y+m,t); L(x+w,y+m,x+w,y,t); L(x,y,x+w,y,t)
    elif c == 'T': L(x,y+h,x+w,y+h,t); L(x+mw,y,x+mw,y+h,t)
    elif c == 'U': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+w,y,t)
    elif c == 'V': L(x,y+h,x+mw,y,t); L(x+w,y+h,x+mw,y,t)
    elif c == 'W': L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y,x+mw,y+m,t); L(x+w,y,x+mw,y+m,t)
    elif c == 'X': L(x,y,x+w,y+h,t); L(x+w,y,x,y+h,t)
    elif c == 'Y': L(x,y+h,x+mw,y+m,t); L(x+w,y+h,x+mw,y+m,t); L(x+mw,y,x+mw,y+m,t)
    elif c == 'Z': L(x,y+h,x+w,y+h,t); L(x+w,y+h,x,y,t); L(x,y,x+w,y,t)
    elif c.isdigit():
        if   c == '0': L(x,y,x+w,y,t); L(x,y+h,x+w,y+h,t); L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t)
        elif c == '1': L(x+w,y,x+w,y+h,t)
        elif c == '2': L(x,y+h,x+w,y+h,t); L(x+w,y+m,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x,y+m,t); L(x,y,x+w,y,t)
        elif c == '3': L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t); L(x,y,x+w,y,t)
        elif c == '4': L(x,y+m,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
        elif c == '5': L(x,y+h,x+w,y+h,t); L(x,y+m,x,y+h,t); L(x,y+m,x+w,y+m,t); L(x+w,y,x+w,y+m,t); L(x,y,x+w,y,t)
        elif c == '6': L(x,y,x,y+h,t); L(x,y,x+w,y,t); L(x+w,y,x+w,y+m,t); L(x,y+m,x+w,y+m,t); L(x,y+h,x+w,y+h,t)
        elif c == '7': L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t)
        elif c == '8': L(x,y,x+w,y,t); L(x,y+h,x+w,y+h,t); L(x,y,x,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)
        elif c == '9': L(x,y+m,x,y+h,t); L(x,y+h,x+w,y+h,t); L(x+w,y,x+w,y+h,t); L(x,y+m,x+w,y+m,t)


def _draw_string_raw(text, x, y, size):
    """Draw string at position without setting color (caller sets it)."""
    cx = x
    for ch in text:
        if ch == ' ':
            cx += 25 * size
            continue
        draw_letter(ch, cx, y, size)
        cx += 32 * size


def render_string(text, x, y, size, r, g, b):
    """Render text with a solid dark outline for readability over any background."""
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    shadow_offsets = [(-2,-2),(0,-2),(2,-2),(-2,0),(2,0),(-2,2),(0,2),(2,2)]
    glColor4f(0.0, 0.0, 0.0, 0.85)
    for ox, oy in shadow_offsets:
        _draw_string_raw(text, x + ox, y + oy, size)
    glColor3f(r, g, b)
    _draw_string_raw(text, x, y, size)
    glDisable(GL_BLEND)


def render_string_centered(text, cy, size, r, g, b):
    total_w = sum(25 * size if c == ' ' else 32 * size for c in text)
    render_string(text, (W - total_w) // 2, cy, size, r, g, b)
