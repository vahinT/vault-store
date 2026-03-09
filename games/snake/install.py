"""
Vault Store Installer — Snake Classic v1.0.0
=============================================
This script is downloaded from the store repo and executed by the launcher.
It receives:
  --install-dir  <abs path>   where to install the game
  --game-id      snake
  --game-name    "Snake Classic"

Protocol: print JSON lines to stdout so the launcher can show live progress.
  {"type": "progress", "pct": 0-100, "msg": "..."}
  {"type": "done",     "executable": "<abs path to launcher script>", "gameName": "..."}
  {"type": "error",    "msg": "..."}

Any non-JSON stdout lines are treated as plain log output.
"""

import sys
import os
import json
import subprocess
import argparse
import time

#  Helpers 
def pr(obj):
    """Print a JSON progress line that the launcher can parse."""
    print(json.dumps(obj), flush=True)

def log(msg):
    """Print a plain log line (not parsed as JSON)."""
    print(msg, flush=True)

#  Args 
parser = argparse.ArgumentParser(description="Vault Store Installer")
parser.add_argument("--install-dir", required=True, help="Absolute path to install the game into")
parser.add_argument("--game-id",     required=True, help="Game identifier")
parser.add_argument("--game-name",   default="Snake Classic", help="Human-readable game name")
args = parser.parse_args()

INSTALL_DIR = args.install_dir
GAME_ID     = args.game_id
GAME_NAME   = args.game_name

#  Step 1: Prepare directory \\
pr({"type": "progress", "pct": 5, "msg": "Preparing install directory"})
os.makedirs(INSTALL_DIR, exist_ok=True)
log(f"Install dir: {INSTALL_DIR}")
time.sleep(0.2)

# \\\ Step 2: Install pygame dependency \\\\\
pr({"type": "progress", "pct": 15, "msg": "Checking pygame dependency"})
try:
    import pygame  # noqa: F401
    pr({"type": "progress", "pct": 30, "msg": "pygame already installed "})
    log("pygame found, skipping pip install.")
except ImportError:
    pr({"type": "progress", "pct": 20, "msg": "Installing pygame via pip"})
    log("pygame not found, installing")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "pygame", "--quiet"],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        pr({"type": "progress", "pct": 30, "msg": "pygame installed "})
        log("pygame installed successfully.")
    else:
        log(f"pip stderr: {result.stderr[:300]}")
        pr({"type": "progress", "pct": 30, "msg": "pygame install had warnings — continuing"})

#  Step 3: Write game source file 
pr({"type": "progress", "pct": 55, "msg": "Writing game files"})

GAME_SOURCE = r'''
import pygame, sys, random

pygame.init()
W, H = 600, 600
CELL = 20
COLS, ROWS = W // CELL, H // CELL
FPS_BASE = 10

WHITE  = (240, 240, 240)
BLACK  = (10, 10, 15)
GREEN  = (50, 220, 80)
DGREEN = (30, 160, 50)
RED    = (220, 60, 60)
GRAY   = (35, 40, 58)
BGCOL  = (10, 10, 20)

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Snake Classic — Vault Store")
clock  = pygame.font.SysFont("monospace", 22, bold=True)
font   = pygame.font.SysFont("monospace", 22, bold=True)
bigf   = pygame.font.SysFont("monospace", 40, bold=True)
clock_obj = pygame.time.Clock()

def draw_text(text, f, color, cx, cy):
    s = f.render(text, True, color)
    screen.blit(s, s.get_rect(center=(cx, cy)))

def run():
    snake     = [(COLS // 2, ROWS // 2)]
    direction = (1, 0)
    nxt_dir   = direction
    food      = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
    score     = 0

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_UP,    pygame.K_w) and direction != (0,  1): nxt_dir = (0, -1)
                if e.key in (pygame.K_DOWN,  pygame.K_s) and direction != (0, -1): nxt_dir = (0,  1)
                if e.key in (pygame.K_LEFT,  pygame.K_a) and direction != (1,  0): nxt_dir = (-1, 0)
                if e.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0): nxt_dir = (1,  0)
                if e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

        direction = nxt_dir
        hx, hy = snake[0]
        nx, ny = (hx + direction[0]) % COLS, (hy + direction[1]) % ROWS

        if (nx, ny) in snake[1:]:
            # Game over
            screen.fill(BLACK)
            draw_text("GAME OVER", bigf, RED, W//2, H//2 - 40)
            draw_text(f"Score: {score}", font, WHITE, W//2, H//2 + 10)
            draw_text("R — Restart     Q — Quit", font, GRAY, W//2, H//2 + 50)
            pygame.display.flip()
            while True:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT: pygame.quit(); sys.exit()
                    if e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_r: return run()
                        if e.key in (pygame.K_q, pygame.K_ESCAPE): pygame.quit(); sys.exit()

        snake.insert(0, (nx, ny))
        if (nx, ny) == food:
            score += 1
            while food in snake:
                food = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
        else:
            snake.pop()

        screen.fill(BGCOL)
        for x in range(0, W, CELL):
            pygame.draw.line(screen, GRAY, (x, 0), (x, H))
        for y in range(0, H, CELL):
            pygame.draw.line(screen, GRAY, (0, y), (W, y))

        fx, fy = food
        pygame.draw.rect(screen, RED, (fx*CELL+2, fy*CELL+2, CELL-4, CELL-4), border_radius=4)

        for i, (sx, sy) in enumerate(snake):
            c = GREEN if i == 0 else DGREEN
            pygame.draw.rect(screen, c, (sx*CELL+1, sy*CELL+1, CELL-2, CELL-2), border_radius=3)

        draw_text(f"Score: {score}", font, WHITE, 70, 14)
        draw_text("Arrow Keys / WASD  |  ESC to quit", pygame.font.SysFont("monospace",13), GRAY, W//2, H-12)
        pygame.display.flip()
        clock_obj.tick(FPS_BASE + score // 5)

run()
'''

game_script_path = os.path.join(INSTALL_DIR, "snake.py")
with open(game_script_path, "w", encoding="utf-8") as f:
    f.write(GAME_SOURCE)
log(f"Wrote game script: {game_script_path}")
time.sleep(0.2)

#  Step 4: Write launcher wrapper 
pr({"type": "progress", "pct": 80, "msg": "Writing launcher wrapper"})

if sys.platform == "win32":
    wrapper_path = os.path.join(INSTALL_DIR, "snake.bat")
    with open(wrapper_path, "w") as f:
        f.write(f'@echo off\n"{sys.executable}" "{game_script_path}"\n')
    executable = wrapper_path
    log(f"Wrote Windows launcher: {wrapper_path}")
else:
    wrapper_path = os.path.join(INSTALL_DIR, "snake.sh")
    with open(wrapper_path, "w") as f:
        f.write(f'#!/bin/sh\n"{sys.executable}" "{game_script_path}"\n')
    os.chmod(wrapper_path, 0o755)
    executable = wrapper_path
    log(f"Wrote Unix launcher: {wrapper_path}")

time.sleep(0.2)

#  Step 5: Write README 
pr({"type": "progress", "pct": 92, "msg": "Writing README"})
readme_path = os.path.join(INSTALL_DIR, "README.txt")
with open(readme_path, "w") as f:
    f.write(f"""Snake Classic v1.0.0
Installed by Vault Store

Controls:
  Arrow keys or WASD — move snake
  ESC               — quit
  R                 — restart after game over

Files:
  snake.py  — game source
  snake.bat / snake.sh — launcher (used by Vault)

Installed to: {INSTALL_DIR}
""")

#  Done 
pr({"type": "done", "executable": executable, "gameName": GAME_NAME})
log("Installation complete.")
