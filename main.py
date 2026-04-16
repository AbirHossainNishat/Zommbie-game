

import glfw
from OpenGL.GL import *
import math, random, time, sys

# ── Sibling modules ───────────────────────────────────────────────────────────
import background as bg
import human      as hu
import zombie     as zo
from text import render_string, render_string_centered

W, H = 800, 600

# ── Global game state ─────────────────────────────────────────────────────────
player = {"x": 400.0, "y": 300.0, "health": 100.0, "kills": 0,
          "lastDx": 0.0, "lastDy": -1.0}
zombies  = []
bullets  = []
hp_pack  = {"active": False, "x": 0.0, "y": 0.0, "dx": 0.0, "dy": 0.0}

last_shoot_time = 0.0
last_frame      = 0.0
game_start_time = 0.0
last_hp_spawn   = 0.0
game_started    = False
menu_mode       = False
game_over       = False
continuous_mode = False
current_level   = 1


# Inject shoot-time getter into the human module so it can draw the muzzle flash.
def _get_last_shoot_time():
    return last_shoot_time

hu.set_shoot_time_getter(_get_last_shoot_time)


# ── Ortho projection ──────────────────────────────────────────────────────────
def set_ortho():
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    glOrtho(0, W, 0, H, -1, 1)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()


# ── Game logic helpers ────────────────────────────────────────────────────────
def spawn_hp():
    global hp_pack
    side = random.randint(0, 3); spd = 150.0
    if   side == 0: hp_pack = {"active":True,"x":-50,"y":random.uniform(50,550),"dx":spd,"dy":0}
    elif side == 1: hp_pack = {"active":True,"x":850,"y":random.uniform(50,550),"dx":-spd,"dy":0}
    elif side == 2: hp_pack = {"active":True,"x":random.uniform(50,750),"y":650,"dx":0,"dy":-spd}
    else:           hp_pack = {"active":True,"x":random.uniform(50,750),"y":-50,"dx":0,"dy":spd}


def spawn_zombie():
    angle = random.uniform(0, 2*math.pi)
    spd   = {1:90,2:130,3:175}[current_level] + random.randint(0,20)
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
    zombies.clear(); bullets.clear(); bg.particles.clear()
    hp_pack = {"active": False}
    last_hp_spawn = time.time()
    current_level = level; continuous_mode = continuous
    game_start_time = time.time()
    update_level()
    game_over = False; menu_mode = False


# ── Entry point ───────────────────────────────────────────────────────────────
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

        glViewport(0, 0, W, H); set_ortho()
        glClearColor(0,0,0,1); glClear(GL_COLOR_BUFFER_BIT)

        # ── TITLE SCREEN ──────────────────────────────────────────────────────
        if not game_started:
            bg.draw_menu_bg(t_global)
            flick = 1.0 if math.sin(t_global*7) < 0.85 else 0.4
            render_string_centered("LAST STAND", 370, 1.8, flick, 0.1*flick, 0.1*flick)
            blink = abs(math.sin(t_global*2))
            render_string_centered("PRESS ENTER",            260, 0.6,  blink, blink, blink)
            render_string_centered("SURVIVE THE APOCALYPSE", 220, 0.38, 0.9, 0.5, 0.1)
            if pressed(glfw.KEY_ENTER): menu_mode = True; game_started = True

        # ── MENU ──────────────────────────────────────────────────────────────
        elif menu_mode:
            bg.draw_menu_bg(t_global)
            render_string_centered("SELECT LEVEL",              490, 1.1,  0.2, 0.9, 1.0)
            render_string_centered("PRESS 1  LEVEL 1  EASY",   420, 0.55, 0.5, 1,   0.5)
            render_string_centered("PRESS 2  LEVEL 2  NORMAL", 375, 0.55, 1,   0.9, 0.3)
            render_string_centered("PRESS 3  LEVEL 3  HARD",   330, 0.55, 1,   0.35,0.15)
            render_string_centered("PRESS C  CONTINUOUS MODE", 275, 0.48, 1,   1,   0.1)
            render_string_centered("PRESS E  EXIT",            210, 0.55, 1,   0.25,0.25)
            if pressed(glfw.KEY_1): reset_game(1, False)
            if pressed(glfw.KEY_2): reset_game(2, False)
            if pressed(glfw.KEY_3): reset_game(3, False)
            if pressed(glfw.KEY_C): reset_game(1, True)
            if pressed(glfw.KEY_E) or pressed(glfw.KEY_ESCAPE): break

        # ── GAME OVER ─────────────────────────────────────────────────────────
        elif game_over:
            bg.draw_menu_bg(t_global)
            flick = 1.0 if math.sin(t_global*9) < 0.9 else 0.2
            render_string_centered("GAME OVER",          360, 1.5, flick, 0, 0)
            render_string_centered("KILLS "+str(player["kills"]), 295, 0.8, 1, 1, 1)
            render_string_centered("PRESS M FOR MENU",   240, 0.5, 0.9, 0.9, 0.9)
            bg.update_draw_particles(dt)
            if pressed(glfw.KEY_M): menu_mode = True

        # ── GAMEPLAY ──────────────────────────────────────────────────────────
        else:
            # Continuous mode: cycle through levels every 60 s
            if continuous_mode:
                elapsed   = now - game_start_time
                cycle     = int(elapsed / 60) % 3
                new_level = cycle + 1
                if new_level != current_level:
                    current_level = new_level; update_level()

            if now - last_hp_spawn >= 30.0:
                spawn_hp(); last_hp_spawn = now

            bg.draw_background(t_global)
            bg.draw_arena_grid(t_global)

            # Player movement
            spd = 340.0 * dt
            if glfw.get_key(win, glfw.KEY_UP)    == glfw.PRESS: player["y"]+=spd; player["lastDy"]=1;  player["lastDx"]=0
            if glfw.get_key(win, glfw.KEY_DOWN)  == glfw.PRESS: player["y"]-=spd; player["lastDy"]=-1; player["lastDx"]=0
            if glfw.get_key(win, glfw.KEY_LEFT)  == glfw.PRESS: player["x"]-=spd; player["lastDx"]=-1; player["lastDy"]=0
            if glfw.get_key(win, glfw.KEY_RIGHT) == glfw.PRESS: player["x"]+=spd; player["lastDx"]=1;  player["lastDy"]=0
            player["x"] = max(15,  min(785, player["x"]))
            player["y"] = max(20,  min(580, player["y"]))

            # Shooting
            if glfw.get_key(win, glfw.KEY_SPACE) == glfw.PRESS and now - last_shoot_time > 0.13:
                bullets.append({"x":player["x"],"y":player["y"]+2,
                                 "dx":player["lastDx"],"dy":player["lastDy"]})
                last_shoot_time = now

            # Health pack
            if hp_pack.get("active"):
                hp_pack["x"] += hp_pack["dx"]*dt
                hp_pack["y"] += hp_pack["dy"]*dt
                pulse = 0.85 + 0.12*math.sin(t_global*5)
                hu.draw_heart(hp_pack["x"], hp_pack["y"], pulse)
                dx = player["x"]-hp_pack["x"]; dy = player["y"]-hp_pack["y"]
                if math.hypot(dx,dy) < 30:
                    player["health"] = min(100, player["health"]+30)
                    hp_pack["active"] = False
                    bg.spawn_particles(hp_pack["x"],hp_pack["y"],16,(0.2,1,0.4))
                if hp_pack["x"]<-100 or hp_pack["x"]>900 or hp_pack["y"]<-100 or hp_pack["y"]>700:
                    hp_pack["active"] = False

            # Draw player
            hu.draw_human_player(player["x"], player["y"],
                                 player["lastDx"], player["lastDy"], t_global)

            # Draw + update zombies
            for z in zombies:
                dx = player["x"]-z["x"]; dy = player["y"]-z["y"]
                d  = math.hypot(dx, dy)
                if d > 0:
                    z["x"] += (dx/d)*z["speed"]*dt
                    z["y"] += (dy/d)*z["speed"]*dt
                zo.draw_zombie(z["x"], z["y"], t_global)
                if d < 28:
                    player["health"] -= 70*dt

            # Bullets
            dead_bullets = []
            for b in bullets:
                b["x"] += b["dx"]*800*dt
                b["y"] += b["dy"]*800*dt
                hit = False
                for z in zombies:
                    if abs(b["x"]-z["x"]) < 20 and abs(b["y"]-z["y"]) < 20:
                        bg.spawn_particles(z["x"], z["y"], 18, (0.7,0.05,0.02))
                        a = random.uniform(0,2*math.pi)
                        z["x"]=400+math.cos(a)*500; z["y"]=300+math.sin(a)*500
                        player["kills"]+=1; hit=True; break
                if hit or b["x"]<0 or b["x"]>800 or b["y"]<0 or b["y"]>600:
                    dead_bullets.append(b)
                else:
                    hu.draw_bullet(b["x"], b["y"])
            for b in dead_bullets: bullets.remove(b)

            bg.update_draw_particles(dt)

            # HUD
            bg.draw_hp_bar(max(0, player["health"]))
            render_string("HP",                    20, 562, 0.38, 1.0, 0.95, 0.95)
            render_string("LEVEL "+str(current_level), 20, 515, 0.55, 0.3, 1.0, 0.4)
            render_string("KILLS "+str(player["kills"]), 20, 485, 0.48, 1.0, 1.0, 0.3)
            if continuous_mode:
                render_string("AUTO", 680, 572, 0.38, 1, 1, 0.1)
            bg.draw_controls_bg()
            render_string("ARROWS MOVE  SPACE SHOOT", 220, 10, 0.32, 0.85, 0.85, 0.85)

            if player["health"] <= 0:
                game_over = True
                bg.spawn_particles(player["x"], player["y"], 30, (1,0.1,0))

        prev_keys = dict(cur_keys)
        glfw.swap_buffers(win)

    glfw.terminate()


if __name__ == "__main__":
    main()
