import os, random, pygame

pygame.init()
pygame.mixer.init()

W, H = 800, 520
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Arena Shooter (Short + UI + Sounds)")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont(None, 28)
BIG = pygame.font.SysFont(None, 56)

WHITE = (245,245,245)
BLACK = (18,18,26)
GREEN = (80,210,120)
RED   = (230,70,80)
YEL   = (240,210,90)
GRAY  = (80,85,105)

def load_sound(name):
    path = os.path.join("assets", "sounds", name)
    return pygame.mixer.Sound(path) if os.path.exists(path) else None

S_SHOOT = load_sound("shoot.wav")
S_HIT = load_sound("hit.wav")
S_OVER = load_sound("gameover.wav")

def play(s):
    if s: s.play()

def read_highscore(path="highscore.txt"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return int((f.read() or "0").strip())
    except Exception:
        return 0

def write_highscore(val, path="highscore.txt"):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(val))
    except Exception:
        pass

class Player:
    def __init__(self):
        self.pos = pygame.Vector2(W/2, H/2)
        self.speed = 260
        self.size = 30
        self.hp = 5
        self.max_hp = 5
        self.cooldown = 0.0

    def rect(self):
        return pygame.Rect(self.pos.x-self.size/2, self.pos.y-self.size/2, self.size, self.size)

    def update(self, dt, keys):
        move = pygame.Vector2(0,0)
        if keys[pygame.K_w]: move.y -= 1
        if keys[pygame.K_s]: move.y += 1
        if keys[pygame.K_a]: move.x -= 1
        if keys[pygame.K_d]: move.x += 1
        if move.length_squared() > 0:
            move = move.normalize()
        self.pos += move * self.speed * dt

        # keep inside window
        self.pos.x = max(self.size/2, min(W-self.size/2, self.pos.x))
        self.pos.y = max(self.size/2+40, min(H-self.size/2, self.pos.y))  # keep out of top UI area
        self.cooldown = max(0.0, self.cooldown - dt)

    def try_shoot(self):
        if self.cooldown > 0:
            return None
        mx, my = pygame.mouse.get_pos()
        d = pygame.Vector2(mx, my) - self.pos
        if d.length_squared() < 1:
            return None
        d = d.normalize()
        self.cooldown = 0.18
        play(S_SHOOT)
        return Bullet(self.pos + d*22, d*700)

    def draw(self):
        pygame.draw.rect(screen, GREEN, self.rect(), border_radius=6)

class Enemy:
    def __init__(self, wave):
        self.size = 24
        self.pos = self.spawn_pos()
        self.speed = 95 + wave*10 + random.randint(-8, 12)

    def spawn_pos(self):
        side = random.choice(["t","b","l","r"])
        if side == "t": return pygame.Vector2(random.randint(0, W), 40)
        if side == "b": return pygame.Vector2(random.randint(0, W), H+30)
        if side == "l": return pygame.Vector2(-30, random.randint(60, H))
        return pygame.Vector2(W+30, random.randint(60, H))

    def rect(self):
        return pygame.Rect(self.pos.x-self.size/2, self.pos.y-self.size/2, self.size, self.size)

    def update(self, dt, target):
        d = target - self.pos
        if d.length_squared() > 0:
            d = d.normalize()
        self.pos += d * self.speed * dt

    def draw(self):
        pygame.draw.rect(screen, RED, self.rect(), border_radius=6)

class Bullet:
    def __init__(self, pos, vel):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.size = 8
        self.alive = True

    def rect(self):
        return pygame.Rect(self.pos.x-self.size/2, self.pos.y-self.size/2, self.size, self.size)

    def update(self, dt):
        self.pos += self.vel * dt
        if self.pos.x < -40 or self.pos.x > W+40 or self.pos.y < -40 or self.pos.y > H+40:
            self.alive = False

    def draw(self):
        pygame.draw.rect(screen, YEL, self.rect(), border_radius=3)

def draw_bar(x, y, w, h, ratio, fill_color):
    pygame.draw.rect(screen, (35,35,50), (x, y, w, h), border_radius=6)
    pygame.draw.rect(screen, fill_color, (x, y, int(w*max(0, min(1, ratio))), h), border_radius=6)
    pygame.draw.rect(screen, (120,120,140), (x, y, w, h), 2, border_radius=6)

def reset():
    return Player(), [], [], 0, 1, 0.0, False

player, bullets, enemies, score, wave, spawn_timer, game_over = reset()
highscore = read_highscore()

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                running = False
            if e.key == pygame.K_r:
                player, bullets, enemies, score, wave, spawn_timer, game_over = reset()

    if not game_over:
        keys = pygame.key.get_pressed()
        player.update(dt, keys)

        if pygame.mouse.get_pressed()[0]:
            b = player.try_shoot()
            if b: bullets.append(b)

        # spawn enemies
        spawn_timer -= dt
        if spawn_timer <= 0:
            enemies.append(Enemy(wave))
            spawn_timer = max(0.25, 1.1 - wave*0.06)

        # update bullets
        for b in bullets[:]:
            b.update(dt)
            if not b.alive:
                bullets.remove(b)

        # update enemies + collisions
        for en in enemies[:]:
            en.update(dt, player.pos)

            # enemy hits player
            if en.rect().colliderect(player.rect()):
                enemies.remove(en)
                player.hp -= 1
                play(S_HIT)
                if player.hp <= 0:
                    game_over = True
                    play(S_OVER)
                    if score > highscore:
                        highscore = score
                        write_highscore(highscore)

            # bullet hits enemy
            for b in bullets[:]:
                if en.rect().colliderect(b.rect()):
                    enemies.remove(en)
                    b.alive = False
                    play(S_HIT)
                    score += 10
                    break

        # wave scaling by score
        wave = 1 + score // 120

    # draw
    screen.fill(BLACK)

    # UI top bar
    pygame.draw.rect(screen, (22,22,34), (0,0,W,40))
    screen.blit(FONT.render(f"Score: {score}", True, WHITE), (12, 10))
    screen.blit(FONT.render(f"High: {highscore}", True, WHITE), (140, 10))
    screen.blit(FONT.render(f"Wave: {wave}", True, WHITE), (260, 10))
    draw_bar(360, 10, 180, 20, player.hp / player.max_hp, GREEN)
    screen.blit(FONT.render("HP", True, WHITE), (548, 10))
    screen.blit(FONT.render("R = Restart | ESC = Quit", True, (190,190,205)), (610, 10))

    for b in bullets:
        b.draw()
    for en in enemies:
        en.draw()
    player.draw()

    if game_over:
        t = BIG.render("GAME OVER", True, RED)
        screen.blit(t, t.get_rect(center=(W/2, H/2 - 10)))
        s = FONT.render("Press R to restart", True, WHITE)
        screen.blit(s, s.get_rect(center=(W/2, H/2 + 40)))

    pygame.display.flip()

pygame.quit()
