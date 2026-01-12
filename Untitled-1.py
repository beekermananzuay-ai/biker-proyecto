Proyecto divertido en Python: mini juego “Dodge & Glow” con Pygame
Un juego rápido y visual: esquiva enemigos que se aceleran, recoge orbes que ralentizan el tiempo y mira cómo todo brilla con partículas. Ideal para impresionar por lo simple, pulido y entretenido.

Características
- Esquivar: mueve al jugador con WASD o flechas.
- Orbes de tiempo: recógelos para activar “slow motion” temporal.
- Partículas: efectos de brillo al moverte y al recoger orbes.
- Dificultad dinámica: los enemigos aceleran con el tiempo.
- Puntuación: aumenta por sobrevivir y por recoger orbes.

Código (copiar y ejecutar)
import pygame, random, math, sys

WIDTH, HEIGHT = 800, 500
BG_COLOR = (18, 18, 24)
PLAYER_COLOR = (80, 200, 255)
ENEMY_COLOR = (255, 80, 120)
ORB_COLOR = (120, 255, 160)
TEXT_COLOR = (230, 230, 240)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge & Glow")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 24)

def clamp(v, a, b): return max(a, min(b, v))

class Particle:
    def __init__(self, x, y, color):
        self.x = x + random.uniform(-4, 4)
        self.y = y + random.uniform(-4, 4)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-1.5, 1.5)
        self.life = random.randint(18, 28)
        self.color = color
        self.size = random.uniform(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0.5, self.size * 0.97)

    def draw(self, surf):
        if self.life > 0:
            alpha = clamp(int(255 * (self.life / 28)), 30, 255)
            s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), self.size)
            surf.blit(s, (self.x - self.size, self.y - self.size))

class Player:
    def __init__(self):
        self.x, self.y = WIDTH//2, HEIGHT//2
        self.r = 12
        self.speed = 4.0
        self.trail = []

    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        mag = math.hypot(dx, dy)
        if mag:
            dx, dy = dx/mag, dy/mag
        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt
        self.x = clamp(self.x, self.r, WIDTH - self.r)
        self.y = clamp(self.y, self.r, HEIGHT - self.r)
        # trail particles
        if mag:
            self.trail.append(Particle(self.x, self.y, PLAYER_COLOR))
            if len(self.trail) > 120:
                self.trail = self.trail[-120:]

    def draw(self, surf):
        for p in self.trail:
            p.update()
            p.draw(surf)
        pygame.draw.circle(surf, PLAYER_COLOR, (int(self.x), int(self.y)), self.r)

class Enemy:
    def __init__(self):
        self.w = random.randint(18, 28)
        self.h = random.randint(18, 28)
        self.x = random.choice([random.randint(-80, -20), random.randint(WIDTH+20, WIDTH+80)])
        self.y = random.randint(30, HEIGHT-30)
        self.vx = random.uniform(1.8, 3.2) * (1 if self.x < 0 else -1)
        self.vy = random.uniform(-0.6, 0.6)

    def update(self, dt, speed_scale=1.0):
        self.x += self.vx * dt * speed_scale
        self.y += self.vy * dt * speed_scale
        if self.y < 20 or self.y > HEIGHT-20:
            self.vy *= -1

    def draw(self, surf):
        pygame.draw.rect(surf, ENEMY_COLOR, (self.x, self.y, self.w, self.h), border_radius=4)

    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

class Orb:
    def __init__(self):
        self.r = 8
        self.x = random.randint(40, WIDTH-40)
        self.y = random.randint(40, HEIGHT-40)
        self.t = 0

    def update(self):
        self.t += 0.1

    def draw(self, surf):
        glow = pygame.Surface((40, 40), pygame.SRCALPHA)
        for i in range(12, 0, -1):
            alpha = int(10 + 12*i + 20*math.sin(self.t))
            pygame.draw.circle(glow, (*ORB_COLOR, alpha), (20, 20), i*2)
        surf.blit(glow, (self.x-20, self.y-20))
        pygame.draw.circle(surf, ORB_COLOR, (self.x, self.y), self.r)

def circle_rect_collision(cx, cy, r, rect):
    closest_x = clamp(cx, rect.left, rect.right)
    closest_y = clamp(cy, rect.top, rect.bottom)
    return (cx - closest_x)**2 + (cy - closest_y)**2 < r**2

def main():
    player = Player()
    enemies = [Enemy() for _ in range(6)]
    orbs = [Orb()]
    particles = []
    score = 0
    running = True
    slow_motion = 0.0
    difficulty = 1.0
    best = 0

    while running:
        dt = clock.tick(60) / 10.0  # scale dt for smoother tuning
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                if event.key == pygame.K_r:
                    # reset
                    player = Player()
                    enemies = [Enemy() for _ in range(6)]
                    orbs = [Orb()]
                    particles = []
                    score = 0
                    slow_motion = 0.0
                    difficulty = 1.0

        # difficulty ramps up
        difficulty = min(2.2, difficulty + 0.0009)
        speed_scale = 0.5 if slow_motion > 0 else difficulty

        # update
        player.update(dt)
        for e in enemies:
            e.update(dt, speed_scale)
        for o in orbs:
            o.update()

        # spawn enemies occasionally
        if random.random() < 0.01 and len(enemies) < 12:
            enemies.append(Enemy())

        # spawn orbs occasionally
        if random.random() < 0.005 and len(orbs) < 3:
            orbs.append(Orb())

        # collisions: enemies
        for e in enemies:
            if circle_rect_collision(player.x, player.y, player.r, e.rect()):
                best = max(best, score)
                # burst particles
                for _ in range(60):
                    particles.append(Particle(player.x, player.y, ENEMY_COLOR))
                # game over flash
                game_over(screen, score, best)
                # reset
                player = Player()
                enemies = [Enemy() for _ in range(6)]
                orbs = [Orb()]
                particles = []
                score = 0
                slow_motion = 0.0
                difficulty = 1.0
                break

        # collisions: orbs
        for o in orbs[:]:
            if math.hypot(player.x - o.x, player.y - o.y) < player.r + o.r + 4:
                slow_motion = 120  # frames of slow motion
                score += 25
                for _ in range(30):
                    particles.append(Particle(o.x, o.y, ORB_COLOR))
                orbs.remove(o)

        # particles update
        for p in particles[:]:
            p.update()
            if p.life <= 0: particles.remove(p)

        # scoring
        score += int(1 * difficulty)
        if slow_motion > 0: slow_motion -= 1

        # draw
        screen.fill(BG_COLOR)
        player.draw(screen)
        for e in enemies: e.draw(screen)
        for o in orbs: o.draw(screen)
        for p in particles: p.draw(screen)

        # HUD
        hud = [
            f"Score: {score}",
            f"Best: {best}",
            f"Speed x{difficulty:.2f}",
            "SlowMo: ON" if slow_motion > 0 else "SlowMo: OFF",
            "R: Reiniciar  |  ESC: Salir"
        ]
        for i, text in enumerate(hud):
            img = font.render(text, True, TEXT_COLOR)
            screen.blit(img, (12, 10 + i*26))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

def game_over(surf, score, best):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surf.blit(overlay, (0, 0))
    big = pygame.font.SysFont("consolas", 48)
    msg1 = big.render("¡Choque!", True, (255, 180, 180))
    msg2 = font.render(f"Puntuación: {score}  |  Mejor: {max(best, score)}", True, TEXT_COLOR)
    msg3 = font.render("Presiona R para reiniciar", True, (200, 220, 255))
    surf.blit(msg1, (WIDTH//2 - msg1.get_width()//2, HEIGHT//2 - 80))
    surf.blit(msg2, (WIDTH//2 - msg2.get_width()//2, HEIGHT//2 - 20))
    surf.blit(msg3, (WIDTH//2 - msg3.get_width()//2, HEIGHT//2 + 20))
    pygame.display.flip()
    pygame.time.delay(900)

if __name__ == "__main__":
    main()



Cómo ejecutarlo
- Requisitos: Python 3 y pygame.
- Instalación rápida:
pip install pygame
- Ejecutar:
python juego.py



Ideas para impresionar al profesor
- Mostrar el repo: sube el archivo al repositorio y enseña el código con comentarios claros.
- Demostración en vivo: ejecuta el juego y explica las mecánicas (slow motion, partículas, dificultad).
- Pequeños extras:
- Sonido: añade pygame.mixer.Sound al recoger orbes.
- Menú inicial: una pantalla con “Start” y “Instrucciones”.
- Registro de puntuación: guarda el mejor puntaje en un archivo score.txt.

Alternativa web (para GitHub Pages): “Círculos hipnóticos”
Si prefieres algo visual en el navegador, aquí tienes un HTML que genera arte animado—perfecto para publicar con GitHub Pages.
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Círculos hipnóticos</title>
  <style>
    html, body { margin:0; height:100%; background:#121218; overflow:hidden; }
    canvas { display:block; }
    #hud { position:fixed; top:12px; left:12px; color:#e6e6f0; font:16px Consolas, monospace; }
  </style>
</head>
<body>
  <div id="hud">Haz clic y arrastra para crear ondas • Teclas: C limpiar, R random</div>
  <canvas id="c"></canvas>
  <script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    let W, H, circles = [];
    function resize(){ W = canvas.width = innerWidth; H = canvas.height = innerHeight; }
    addEventListener('resize', resize); resize();

    function rand(a,b){ return a + Math.random()*(b-a); }
    function color(t){ return `hsl(${(t*50)%360}, 80%, 60%)`; }

    canvas.addEventListener('mousemove', e => {
      if (e.buttons) circles.push({x:e.clientX, y:e.clientY, r:2, t:Math.random()*100});
    });
    addEventListener('keydown', e => {
      if (e.key.toLowerCase()==='c') circles = [];
      if (e.key.toLowerCase()==='r') for(let i=0;i<40;i++)
        circles.push({x:rand(0,W), y:rand(0,H), r:rand(2,40), t:rand(0,100)});
    });

    function step(){
      ctx.fillStyle = 'rgba(18,18,24,0.25)';
      ctx.fillRect(0,0,W,H);
      for (let c of circles){
        c.r += 1.6;
        c.t += 0.6;
        ctx.beginPath();
        ctx.arc(c.x, c.y, c.r, 0, Math.PI*2);
        ctx.strokeStyle = color(c.t);
        ctx.lineWidth = 2 + Math.sin(c.t*0.2)*1.5;
        ctx.stroke();
      }
      circles = circles.filter(c => c.r < Math.max(W,H));
      requestAnimationFrame(step);
    }
    step();
  </script>
</body>
</html>


- Cómo publicarlo: súbelo como index.html y activa GitHub Pages (Settings → Pages → Branch main → /root).
- Enlace para compartir: https://TU_USUARIO.github.io/TU_REPOSITORIO/.

Si te gusta, puedo adaptar el juego a tu estilo—por ejemplo, con sprites tipo DOOM, o añadir un contador de “combos” cuando esquivas varios enemigos seguidos. ¿Qué vibe quieres darle: arcade retro, minimal neon, o algo más caótico?
