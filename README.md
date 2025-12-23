<div align="center">

# 🎮 G Pac

<img src="https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg" width="90" alt="Python Logo"/>

<p>
<a href="https://www.reddit.com/r/Python/" target="_blank">
<b>Built with Python</b>
</a>
</p>

A small retro maze game made with Pygame.  
Built purely because I was bored and wanted to make something fun.

</div>

---

## 📸 Screenshots

> Make sure `ui1.jpg` and `ui2.jpg` are in the root of the repository.

<p align="center">
  <img src="./ui1.jpg" width="48%" />
  <img src="./ui2.jpg" width="48%" />
</p>

---

## 🕹️ About the Game

**G Pac** is a Pac-Man–inspired arcade game with tile-based movement and a dark retro look.

- The player moves forward automatically
- You turn using the arrow keys
- Eat all dots to clear the level
- Avoid ghosts or the game restarts
- 15 progressively harder levels
- More enemies appear as levels increase

The game restarts automatically when you win or lose.

---

## 👻 Enemies

The maze is populated with multiple ghosts, each behaving slightly differently:

- **Chase** – follows you directly  
- **Ambush** – tries to cut you off  
- **Roam** – moves unpredictably  
- **Pressure** – controls central paths  

All enemies move on a grid and only change direction at tile centers.

---

## 🎭 Characters

Choose your character from the main menu:

- **Classic** – Yellow, balanced
- **Neon Mint** – Slightly faster
- **Violet Rush** – Stylish and smooth

Runners

Each character has a small gameplay feel difference.

---

## 📋 Menu

- Start Game
- Character Select
- Settings (Sound / Volume)
- Quit

The menu uses a simple **3D-style button UI** with a clean dark theme.

---

## 🔊 Sound

- Retro arcade-style sound effects
- Background hum
- No external audio files
- All sounds generated in code

---

## 🎮 Controls

### In Game
- **Arrow Keys** – change direction  
- **Esc** – return to menu  

### Menu
- **W / S** – navigate  
- **A / D** – change character  
- **Enter** – select  
- **Esc** – back  

---

## 🚀 How to Run

```bash
pip install pygame
python gpac.py
