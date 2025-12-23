import math
import random
import sys
import time
from array import array
from collections import deque

import pygame

# -------------------- config --------------------
WIDTH, HEIGHT = 920, 720
FPS = 60

TILE = 20
COLS, ROWS = 28, 31
UI_TOP = 52

BG = (6, 8, 14)
WALL_FILL = (25, 60, 255)
WALL_EDGE = (120, 190, 255)
DOT = (245, 245, 245)
TEXT = (210, 240, 255)
TEXT_DIM = (120, 150, 175)

FOOTER_TEXT = "made by gajee - Ghub Studio"

BASE_PLAYER_SPEED = 7.0
BASE_GHOST_SPEED = 6.1

DIR_KEYS = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
}
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# -------------------- sound (no external files) --------------------
def tone(freq=440, dur=0.08, vol=0.4, sr=44100, wave="sine"):
    n = int(sr * dur)
    buf = array("h")
    amp = int(32767 * max(0.0, min(1.0, vol)))
    for i in range(n):
        t = i / sr
        if wave == "square":
            s = amp if math.sin(2 * math.pi * freq * t) >= 0 else -amp
        else:
            s = int(amp * math.sin(2 * math.pi * freq * t))
        buf.append(int(s))
    return pygame.mixer.Sound(buffer=buf.tobytes())


# -------------------- level generation (15) --------------------
def build_level(level_idx: int):
    rng = random.Random(1337 + level_idx * 99991)

    grid = [["#" for _ in range(COLS)] for _ in range(ROWS)]

    def carve(x, y):
        grid[y][x] = " "

    # DFS maze on odd coords
    start = (1, 1)
    stack = [start]
    seen = {start}
    carve(*start)

    while stack:
        x, y = stack[-1]
        opts = []
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            nx, ny = x + dx, y + dy
            if 1 <= nx < COLS - 1 and 1 <= ny < ROWS - 1 and (nx, ny) not in seen:
                opts.append((nx, ny, dx // 2, dy // 2))
        rng.shuffle(opts)

        if not opts:
            stack.pop()
            continue

        nx, ny, bx, by = opts[0]
        carve(x + bx, y + by)
        carve(nx, ny)
        seen.add((nx, ny))
        stack.append((nx, ny))

    # loops
    loops = 35 + level_idx * 2
    for _ in range(loops * 8):
        x = rng.randrange(1, COLS - 1)
        y = rng.randrange(1, ROWS - 1)
        if grid[y][x] != "#":
            continue
        open_lr = (grid[y][x - 1] == " " and grid[y][x + 1] == " ")
        open_ud = (grid[y - 1][x] == " " and grid[y + 1][x] == " ")
        if open_lr or open_ud:
            grid[y][x] = " "
            loops -= 1
            if loops <= 0:
                break

    # a couple rooms
    rooms = 2 + (level_idx // 5)
    for _ in range(rooms):
        rw = rng.choice([4, 5, 6])
        rh = rng.choice([3, 4, 5])
        rx = rng.randrange(2, COLS - 2 - rw)
        ry = rng.randrange(2, ROWS - 2 - rh)
        for yy in range(ry, ry + rh):
            for xx in range(rx, rx + rw):
                grid[yy][xx] = " "

    # borders
    for x in range(COLS):
        grid[0][x] = "#"
        grid[ROWS - 1][x] = "#"
    for y in range(ROWS):
        grid[y][0] = "#"
        grid[y][COLS - 1] = "#"

    def nearest_open(tx, ty):
        best = None
        bestd = 10**9
        for y in range(1, ROWS - 1):
            for x in range(1, COLS - 1):
                if grid[y][x] == " ":
                    d = (x - tx) * (x - tx) + (y - ty) * (y - ty)
                    if d < bestd:
                        bestd = d
                        best = (x, y)
        return best

    p0 = nearest_open(1, 1)
    g1 = nearest_open(COLS - 2, 1)
    g2 = nearest_open(COLS - 2, ROWS - 2)
    g3 = nearest_open(1, ROWS - 2)
    ghost_spawns = [g for g in (g1, g2, g3) if g and g != p0]
    if not ghost_spawns:
        ghost_spawns = [nearest_open(COLS - 2, 1)]

    blocked = {p0, *ghost_spawns}
    dots = set()
    for y in range(1, ROWS - 1):
        for x in range(1, COLS - 1):
            if grid[y][x] == " " and (x, y) not in blocked:
                dots.add((x, y))

    return grid, dots, p0, ghost_spawns


# -------------------- entities --------------------
class TileMover:
    # tile position + progress toward next tile; turn only at centers
    def __init__(self, tx, ty, speed, color, direction=(1, 0)):
        self.tx, self.ty = tx, ty
        self.dir = direction
        self.want = direction
        self.speed = speed
        self.prog = 0.0
        self.color = color

    def at_center(self):
        return self.prog == 0.0

    def pos_px(self, left, top):
        cx = left + self.tx * TILE + TILE // 2
        cy = top + self.ty * TILE + TILE // 2
        ox = int(self.dir[0] * self.prog * TILE)
        oy = int(self.dir[1] * self.prog * TILE)
        return cx + ox, cy + oy


class Ghost(TileMover):
    def __init__(self, tx, ty, speed, color, style):
        super().__init__(tx, ty, speed, color, direction=(-1, 0))
        self.style = style
        self.jitter = random.random() * 1000.0


# -------------------- game --------------------
class GPac:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("G Pac")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.board_w = COLS * TILE
        self.board_h = ROWS * TILE
        self.left = (WIDTH - self.board_w) // 2
        self.top = UI_TOP + (HEIGHT - UI_TOP - self.board_h) // 2

        self.font = pygame.font.SysFont("consolas", 22)
        self.font_big = pygame.font.SysFont("consolas", 56, bold=True)
        self.font_mid = pygame.font.SysFont("consolas", 30, bold=True)

        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        self.sound_on = True
        self.volume = 0.40

        self.sfx_move = tone(520, 0.035, 0.20, wave="square")
        self.sfx_select = tone(880, 0.055, 0.24)
        self.sfx_back = tone(330, 0.070, 0.22)
        self.sfx_chomp = tone(610, 0.030, 0.16, wave="square")
        self.sfx_die = tone(140, 0.260, 0.28)
        self.sfx_win = tone(980, 0.160, 0.24)
        self.hum = tone(90, 0.35, 0.10)

        self.hum_channel = None
        self._apply_volume()

        self.characters = [
            {"name": "Classic", "color": (255, 232, 70), "bonus": 0.0},
            {"name": "Neon Mint", "color": (90, 255, 200), "bonus": 0.3},
            {"name": "Violet Rush", "color": (200, 120, 255), "bonus": 0.1},
        ]
        self.char_idx = 0

        self.state = "MENU"  # MENU, SETTINGS, PLAY, RESULT
        self.menu_items = ["Start", "Character", "Setting", "Quit"]
        self.menu_idx = 0
        self.settings_idx = 0

        self.level = 0
        self.score = 0
        self.grid = None
        self.dots = set()
        self.player = None
        self.ghosts = []

        self.mouth_phase = 0.0
        self.result_text = ""
        self.result_until = 0.0

    # ----- sound -----
    def _apply_volume(self):
        v = self.volume if self.sound_on else 0.0
        for s in (self.sfx_move, self.sfx_select, self.sfx_back, self.sfx_chomp, self.sfx_die, self.sfx_win, self.hum):
            s.set_volume(v)

        if self.sound_on:
            if self.hum_channel is None or not self.hum_channel.get_busy():
                self.hum_channel = self.hum.play(loops=-1)
        else:
            if self.hum_channel is not None:
                self.hum_channel.stop()
                self.hum_channel = None

    def _play(self, sfx):
        if self.sound_on:
            sfx.play()

    # ----- grid helpers -----
    def _is_wall(self, x, y):
        if x < 0 or y < 0 or x >= COLS or y >= ROWS:
            return True
        return self.grid[y][x] == "#"

    def _can_step(self, tx, ty, d):
        nx, ny = tx + d[0], ty + d[1]
        return not self._is_wall(nx, ny)

    def _pick_dir(self, tx, ty, prefer):
        if self._can_step(tx, ty, prefer):
            return prefer
        for d in DIRS:
            if self._can_step(tx, ty, d):
                return d
        return (0, 0)

    # ----- pathing -----
    def _next_step_toward(self, start, goal):
        if start == goal:
            return None
        q = deque([start])
        prev = {start: None}
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            cx, cy = cur
            for d in DIRS:
                nx, ny = cx + d[0], cy + d[1]
                nxt = (nx, ny)
                if nxt in prev or self._is_wall(nx, ny):
                    continue
                prev[nxt] = cur
                q.append(nxt)

        if goal not in prev:
            return None

        step = goal
        while prev[step] is not None and prev[step] != start:
            step = prev[step]
        return (step[0] - start[0], step[1] - start[1])

    def _ghost_target(self, g: Ghost):
        px, py = self.player.tx, self.player.ty
        t = time.time() + g.jitter
        scatter = (int(t * 2) % 7 == 0)

        if scatter:
            corners = [(1, 1), (COLS - 2, 1), (1, ROWS - 2), (COLS - 2, ROWS - 2)]
            return random.choice(corners)

        if g.style == "chase":
            return (px, py)
        if g.style == "ambush":
            ahead = 4
            tx = clamp(px + self.player.dir[0] * ahead, 1, COLS - 2)
            ty = clamp(py + self.player.dir[1] * ahead, 1, ROWS - 2)
            return (tx, ty)
        if g.style == "roam":
            tx = int((math.sin(t * 0.7) * 0.5 + 0.5) * (COLS - 3)) + 1
            ty = int((math.cos(t * 0.6) * 0.5 + 0.5) * (ROWS - 3)) + 1
            return (tx, ty)
        # pressure: pull toward center when far
        cx, cy = COLS // 2, ROWS // 2
        if manhattan((px, py), (cx, cy)) > 8:
            return (cx, cy)
        return (px, py)

    def _ghost_dir(self, g: Ghost):
        start = (g.tx, g.ty)
        goal = self._ghost_target(g)
        step = self._next_step_toward(start, goal)

        if step and self._can_step(g.tx, g.ty, step):
            return step

        if self._can_step(g.tx, g.ty, g.dir):
            return g.dir

        return self._pick_dir(g.tx, g.ty, g.dir)

    # ----- movement (no clipping) -----
    def _step_entity(self, ent: TileMover, dt: float, ai_dir=None):
        if ent.at_center():
            if ai_dir is not None:
                ent.want = ai_dir(ent)

            if self._can_step(ent.tx, ent.ty, ent.want):
                ent.dir = ent.want

            if not self._can_step(ent.tx, ent.ty, ent.dir):
                ent.prog = 0.0
                return

        ent.prog += ent.speed * dt

        while ent.prog >= 1.0:
            if self._can_step(ent.tx, ent.ty, ent.dir):
                ent.tx += ent.dir[0]
                ent.ty += ent.dir[1]
                ent.prog -= 1.0
            else:
                ent.prog = 0.0
                break

        if ent.prog < 0.00001:
            ent.prog = 0.0
        ent.prog = min(ent.prog, 0.999999)

    # ----- game flow -----
    def _start_game(self):
        self.level = 0
        self.score = 0
        self._load_level(self.level)
        self.state = "PLAY"

    def _load_level(self, lvl):
        self.grid, self.dots, p0, spawns = build_level(lvl)

        char = self.characters[self.char_idx]
        player_speed = BASE_PLAYER_SPEED + min(2.0, lvl * 0.10) + char["bonus"]
        ghost_speed = BASE_GHOST_SPEED + min(2.2, lvl * 0.12)

        self.player = TileMover(p0[0], p0[1], player_speed, char["color"], direction=(1, 0))
        self.player.dir = self._pick_dir(self.player.tx, self.player.ty, self.player.dir)
        self.player.want = self.player.dir

        styles = [
            ("chase", (255, 60, 60)),
            ("ambush", (255, 140, 220)),
            ("roam", (80, 220, 255)),
            ("pressure", (255, 170, 60)),
        ]
        ghost_count = 2 if lvl < 4 else 3 if lvl < 10 else 4
        ghost_count = min(ghost_count, max(2, len(spawns)))  # keep at least 2

        self.ghosts = []
        for i in range(ghost_count):
            gx, gy = spawns[i % len(spawns)]
            style, col = styles[i % len(styles)]
            speed = ghost_speed * (0.96 + i * 0.03)
            g = Ghost(gx, gy, speed, col, style)
            g.dir = self._pick_dir(g.tx, g.ty, g.dir)
            g.want = g.dir
            self.ghosts.append(g)

    def _next_level(self):
        self.level += 1
        if self.level >= 15:
            self._show_result("YOU WIN", win=True)
        else:
            self._load_level(self.level)

    def _show_result(self, text, win=False):
        self.result_text = text
        self.result_until = time.time() + 1.7
        self.state = "RESULT"
        self._play(self.sfx_win if win else self.sfx_die)

    # ----- gameplay checks -----
    def _eat_dot(self):
        if self.player.at_center():
            pos = (self.player.tx, self.player.ty)
            if pos in self.dots:
                self.dots.remove(pos)
                self.score += 1
                self._play(self.sfx_chomp)

    def _hit_enemy(self):
        pt = (self.player.tx, self.player.ty)
        return any((g.tx, g.ty) == pt for g in self.ghosts)

    # -------------------- drawing --------------------
    def _footer(self):
        s = self.font.render(FOOTER_TEXT, True, TEXT_DIM)
        self.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, HEIGHT - 28))

    def _button(self, rect: pygame.Rect, label: str, selected: bool):
        shadow = rect.move(6, 6)
        face = rect
        face_col = (30, 36, 64) if not selected else (55, 60, 110)
        shadow_col = (10, 8, 18)
        border_col = (140, 210, 255) if selected else (90, 120, 160)

        pygame.draw.rect(self.screen, shadow_col, shadow, border_radius=16)
        pygame.draw.rect(self.screen, face_col, face, border_radius=16)
        pygame.draw.rect(self.screen, border_col, face, width=2, border_radius=16)
        pygame.draw.line(
            self.screen,
            (200, 240, 255) if selected else (130, 160, 190),
            (face.left + 14, face.top + 12),
            (face.right - 14, face.top + 12),
            2,
        )

        t = self.font_mid.render(label, True, (255, 245, 220) if selected else (220, 210, 190))
        self.screen.blit(t, (face.centerx - t.get_width() // 2, face.centery - t.get_height() // 2))

    def _draw_menu(self):
        self.screen.fill(BG)
        title = self.font_big.render("G  P A C", True, (255, 255, 255))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 70))

        sub = self.font.render("Retro Maze Runner", True, TEXT_DIM)
        self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 140))

        bw, bh, gap = 420, 72, 16
        total_h = len(self.menu_items) * bh + (len(self.menu_items) - 1) * gap
        top = HEIGHT // 2 - total_h // 2 + 18

        char = self.characters[self.char_idx]
        line = f"Character: {char['name']}"
        cs = self.font.render(line, True, TEXT)
        self.screen.blit(cs, (WIDTH // 2 - cs.get_width() // 2, top - 44))
        pygame.draw.circle(self.screen, char["color"], (WIDTH // 2 + cs.get_width() // 2 + 16, top - 34), 8)

        for i, item in enumerate(self.menu_items):
            r = pygame.Rect(WIDTH // 2 - bw // 2, top + i * (bh + gap), bw, bh)
            self._button(r, item, selected=(i == self.menu_idx))

        hint = self.font.render("Menu: W/S + Enter   Character: A/D", True, TEXT_DIM)
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 88))
        self._footer()

    def _draw_settings(self):
        self.screen.fill(BG)
        title = self.font_big.render("SETTING", True, (255, 255, 255))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 70))

        items = [
            f"Sound: {'ON' if self.sound_on else 'OFF'}",
            f"Volume: {int(self.volume * 100)}%",
            "Back",
        ]

        bw, bh, gap = 560, 72, 16
        total_h = len(items) * bh + (len(items) - 1) * gap
        top = HEIGHT // 2 - total_h // 2 + 18

        for i, label in enumerate(items):
            r = pygame.Rect(WIDTH // 2 - bw // 2, top + i * (bh + gap), bw, bh)
            self._button(r, label, selected=(i == self.settings_idx))

            if i == 1:
                bar_w, bar_h = 220, 10
                bx = r.right - bar_w - 24
                by = r.centery + 16
                pygame.draw.rect(self.screen, (20, 24, 44), (bx, by, bar_w, bar_h), border_radius=6)
                fill = int(bar_w * self.volume)
                pygame.draw.rect(self.screen, (140, 210, 255), (bx, by, fill, bar_h), border_radius=6)

        hint = self.font.render("Settings: A/D adjust   Enter confirm   Esc back", True, TEXT_DIM)
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 88))
        self._footer()

    def _draw_board(self):
        self.screen.fill(BG)

        lvl = self.font.render(f"LEVEL {self.level + 1}/15", True, TEXT_DIM)
        self.screen.blit(lvl, (self.left, 14))

        score = self.font.render(f"SCORE {self.score}", True, TEXT)
        self.screen.blit(score, (WIDTH - score.get_width() - 18, 14))

        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x] == "#":
                    rx = self.left + x * TILE
                    ry = self.top + y * TILE
                    rect = pygame.Rect(rx, ry, TILE, TILE)
                    pygame.draw.rect(self.screen, WALL_FILL, rect, border_radius=6)
                    pygame.draw.rect(self.screen, WALL_EDGE, rect, width=2, border_radius=6)

        for (x, y) in self.dots:
            cx = self.left + x * TILE + TILE // 2
            cy = self.top + y * TILE + TILE // 2
            pygame.draw.circle(self.screen, DOT, (cx, cy), 3)

    def _draw_player(self):
        p = self.player
        x, y = p.pos_px(self.left, self.top)

        self.mouth_phase = (self.mouth_phase + 1.0 / FPS * 8.0) % (2 * math.pi)
        open_amt = (math.sin(self.mouth_phase) * 0.5 + 0.5)
        mouth = 0.20 + 0.45 * open_amt

        dx, dy = p.dir
        if (dx, dy) == (1, 0):
            ang = 0.0
        elif (dx, dy) == (-1, 0):
            ang = math.pi
        elif (dx, dy) == (0, -1):
            ang = -math.pi / 2
        else:
            ang = math.pi / 2

        r = TILE // 2 + 4
        pygame.draw.circle(self.screen, p.color, (x, y), r)

        a1, a2 = ang + mouth, ang - mouth
        pts = [
            (x, y),
            (x + int(math.cos(a1) * r * 1.15), y + int(math.sin(a1) * r * 1.15)),
            (x + int(math.cos(a2) * r * 1.15), y + int(math.sin(a2) * r * 1.15)),
        ]
        pygame.draw.polygon(self.screen, BG, pts)

        ex = x + int(dx * 5 - dy * 4)
        ey = y + int(dy * 5 + dx * 4) - 6
        pygame.draw.circle(self.screen, (20, 20, 20), (ex, ey), 4)
        pygame.draw.circle(self.screen, (250, 250, 250), (ex + 1, ey - 1), 2)

    def _draw_ghost(self, g: Ghost):
        x, y = g.pos_px(self.left, self.top)
        r = TILE // 2 + 4

        pygame.draw.circle(self.screen, g.color, (x, y), r)
        body = pygame.Rect(x - r, y, r * 2, r)
        pygame.draw.rect(self.screen, g.color, body, border_radius=10)

        for i in range(4):
            cx = x - r + int((i + 0.5) * (2 * r / 4))
            cy = y + r
            pygame.draw.circle(self.screen, BG, (cx, cy), int(r * 0.35))

        look = 5 if g.dir[0] >= 0 else -5
        pygame.draw.circle(self.screen, (245, 245, 245), (x - 7, y - 6), 6)
        pygame.draw.circle(self.screen, (245, 245, 245), (x + 7, y - 6), 6)
        pygame.draw.circle(self.screen, (25, 25, 80), (x - 7 + look // 2, y - 6), 3)
        pygame.draw.circle(self.screen, (25, 25, 80), (x + 7 + look // 2, y - 6), 3)

    def _draw_result(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        t = self.font_big.render(self.result_text, True, (255, 245, 220))
        self.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, HEIGHT // 2 - 86))

        sub = self.font.render("Restarting...", True, TEXT_DIM)
        self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 4))
        self._footer()

    # -------------------- input --------------------
    def _menu_input(self, events):
        for e in events:
            if e.type != pygame.KEYDOWN:
                continue

            if e.key in (pygame.K_s, pygame.K_DOWN):
                self.menu_idx = (self.menu_idx + 1) % len(self.menu_items)
                self._play(self.sfx_move)
            elif e.key in (pygame.K_w, pygame.K_UP):
                self.menu_idx = (self.menu_idx - 1) % len(self.menu_items)
                self._play(self.sfx_move)
            elif e.key in (pygame.K_a, pygame.K_LEFT):
                if self.menu_items[self.menu_idx] == "Character":
                    self.char_idx = (self.char_idx - 1) % len(self.characters)
                    self._play(self.sfx_move)
            elif e.key in (pygame.K_d, pygame.K_RIGHT):
                if self.menu_items[self.menu_idx] == "Character":
                    self.char_idx = (self.char_idx + 1) % len(self.characters)
                    self._play(self.sfx_move)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._play(self.sfx_select)
                choice = self.menu_items[self.menu_idx]
                if choice == "Start":
                    self._start_game()
                elif choice == "Setting":
                    self.state = "SETTINGS"
                    self.settings_idx = 0
                elif choice == "Quit":
                    pygame.quit()
                    sys.exit()

    def _settings_input(self, events):
        for e in events:
            if e.type != pygame.KEYDOWN:
                continue

            if e.key in (pygame.K_s, pygame.K_DOWN):
                self.settings_idx = (self.settings_idx + 1) % 3
                self._play(self.sfx_move)
            elif e.key in (pygame.K_w, pygame.K_UP):
                self.settings_idx = (self.settings_idx - 1) % 3
                self._play(self.sfx_move)
            elif e.key == pygame.K_ESCAPE:
                self.state = "MENU"
                self._play(self.sfx_back)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.settings_idx == 2:
                    self.state = "MENU"
                    self._play(self.sfx_back)
            elif e.key in (pygame.K_a, pygame.K_LEFT):
                if self.settings_idx == 0:
                    self.sound_on = not self.sound_on
                    self._apply_volume()
                    self._play(self.sfx_select)
                elif self.settings_idx == 1:
                    self.volume = clamp(self.volume - 0.05, 0.0, 1.0)
                    self._apply_volume()
                    self._play(self.sfx_move)
            elif e.key in (pygame.K_d, pygame.K_RIGHT):
                if self.settings_idx == 0:
                    self.sound_on = not self.sound_on
                    self._apply_volume()
                    self._play(self.sfx_select)
                elif self.settings_idx == 1:
                    self.volume = clamp(self.volume + 0.05, 0.0, 1.0)
                    self._apply_volume()
                    self._play(self.sfx_move)

    def _play_input(self, events):
        for e in events:
            if e.type != pygame.KEYDOWN:
                continue
            if e.key in DIR_KEYS:
                self.player.want = DIR_KEYS[e.key]
            elif e.key == pygame.K_ESCAPE:
                self.state = "MENU"
                self._play(self.sfx_back)

    # -------------------- update --------------------
    def _update_play(self, dt):
        self._step_entity(self.player, dt, ai_dir=None)
        for g in self.ghosts:
            self._step_entity(g, dt, ai_dir=lambda gg: self._ghost_dir(gg))

        self._eat_dot()

        if not self.dots:
            if self.level >= 14:
                self._show_result("YOU WIN", win=True)
            else:
                self._play(self.sfx_win)
                self._next_level()

        if self._hit_enemy():
            self._show_result("GAME OVER", win=False)

    def _update_result(self):
        if time.time() >= self.result_until:
            self._start_game()

    # -------------------- loop --------------------
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 1.0 / 30.0)

            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            if self.state == "MENU":
                self._menu_input(events)
                self._draw_menu()

            elif self.state == "SETTINGS":
                self._settings_input(events)
                self._draw_settings()

            elif self.state == "PLAY":
                self._play_input(events)
                self._update_play(dt)
                self._draw_board()
                self._draw_player()
                for g in self.ghosts:
                    self._draw_ghost(g)
                self._footer()

            elif self.state == "RESULT":
                self._update_result()
                self._draw_board()
                self._draw_player()
                for g in self.ghosts:
                    self._draw_ghost(g)
                self._draw_result()

            pygame.display.flip()


if __name__ == "__main__":
    GPac().run()
