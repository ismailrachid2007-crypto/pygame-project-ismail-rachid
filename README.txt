Pygame Project – Arena Shooter (Short + UI + Sounds)
Student: Ismail Rachid

Concept:
A simple 2D arena shooter. Move with WASD and shoot with the mouse.
Enemies chase the player. You gain score by hitting enemies. If an enemy touches you, you lose HP.
The game ends at 0 HP. High score is saved to highscore.txt.

How to run (Windows):
1) Open this folder in File Explorer
2) Type cmd in the address bar and press Enter
3) Run:
   py -3.12 -m venv venv
   venv\Scripts\activate
   python -m pip install pygame
   python main.py

Classes implemented:
- Player: movement, shooting, HP
- Enemy: chasing AI with speed scaling by wave
- Bullet: projectile movement and collision
