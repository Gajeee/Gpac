# 🎮 G Pac

A retro-inspired maze game built with **Pygame**, where you guide G Pac through neon corridors, eat all the dots, and avoid ghosts that get smarter and faster as levels progress.

I made this game **just because I was bored** and wanted to build something fun and old-school.

![Gameplay](ui1.jpg)
![Menu](ui2.jpg)

---

## 🕹️ Gameplay

- You play as **G Pac**, a circular character that **automatically moves forward**
- Use **arrow keys** to change direction (turns only work at tile centers)
- Eat all the white dots to clear each level
- Avoid ghosts — touching one means **game over**
- The game **automatically restarts** when you win or lose
- Progress through **15 increasingly challenging levels**
- More enemies appear as levels increase

---

## 👻 Enemies

The game features **multiple ghost enemies**, each with different movement styles:

- **Chase** – follows the player directly  
- **Ambush** – tries to cut the player off  
- **Roam** – moves unpredictably  
- **Pressure** – controls central areas of the maze  

All ghosts move on a grid and only change direction at tile centers, similar to classic arcade behavior.

---

## 🎭 Characters

Choose your character from the main menu:

- **Classic** – Yellow, balanced speed  
- **Neon Mint** – Slightly faster  
- **Violet Rush** – Stylish with subtle speed variation  

---

## 📋 Menu Features

- **Start Game**
- **Character Select**
- **Settings**
  - Toggle sound on/off
  - Adjust volume
- **Quit**

The menu uses a **3D-style button UI** with a dark retro theme.

---

## 🔊 Sound

- Retro-style sound effects
- Background hum
- No external sound files required (all sounds are generated in code)

---

## 🛠️ Tech Details

- **Language:** Python  
- **Library:** Pygame  
- **Single-file project**
- Tile-based movement (no wall clipping)
- Deterministic maze generation
- Smooth 60 FPS gameplay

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
