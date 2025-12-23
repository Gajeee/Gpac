<div align="center">

# 🎮 G Pac

<a href="https://www.reddit.com/r/Python/" target="_blank">
  <img 
    src="https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg" 
    width="90" 
    alt="Python Logo"
    style="filter: drop-shadow(4px 4px 0px #000);"
  />
</a>

<p><b>Built with Python & Pygame</b></p>

A small retro maze game made for fun.  
Created simply because I was bored and wanted to build something arcade-style.

</div>

---

## 📸 Screenshots

> Images are located in the `asset/` folder.

<p align="center">
  <img src="./asset/ui1.jpg" width="48%" />
  <img src="./asset/ui2.jpg" width="48%" />
</p>

---

## 🕹️ About the Game

**G Pac** is a Pac-Man–inspired maze game with grid-based movement and a dark retro aesthetic.

- The player moves forward automatically
- Direction changes only at tile centers
- Eat all dots to clear a level
- Touching a ghost ends the game
- The game restarts automatically on win or loss
- Includes **15 progressively harder levels**

---

## 👻 Enemies

The maze contains multiple ghosts with different movement styles:

- **Chase** – follows the player directly  
- **Ambush** – attempts to cut off movement  
- **Roam** – moves unpredictably  
- **Pressure** – controls central paths  

All enemies move tile-by-tile and only turn at tile centers.

---

## 🎭 Characters

Selectable from the main menu:

- **Classic** – Yellow, balanced gameplay  
- **Neon Mint** – Slightly faster movement  
- **Violet Rush** – Smooth and stylish  

Each character has a subtle gameplay feel difference.

---

## 📋 Menu Features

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
- All sounds generated procedurally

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
