import pygame
import random
import math
import os
import sys

# RESOURCE PATH
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# HIGH SCORE
def load_high_score():
    try:
        with open("highscore.txt", "r") as f:
            return int(f.read())
    except:
        return 0

def save_high_score(score):
    with open("highscore.txt", "w") as f:
        f.write(str(score))

# INIT
pygame.init()
pygame.mixer.init()

clock = pygame.time.Clock()

pygame.mixer.music.load(resource_path("background_music.mp3"))
pygame.mixer.music.play(-1)

shoot_sound = pygame.mixer.Sound(resource_path("shoot.wav.mp3"))
explosion_sound = pygame.mixer.Sound(resource_path("explosion.wav.mp3"))

# SCREEN
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h

pygame.display.set_caption("Space Invaders")

# BACKGROUND
background = pygame.transform.scale(
    pygame.image.load(resource_path('background.png')), (WIDTH, HEIGHT)
)

# PLAYER
playerImg = pygame.transform.scale(
    pygame.image.load(resource_path('spaceship.png')), (64, 64)
)

playerX = WIDTH // 2
playerY = HEIGHT - 120
player_speed = 6

# HEALTH
player_health = 3
max_health = 3

# HEALTH DROP TIMER
HEALTH_DROP_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(HEALTH_DROP_EVENT, 8000)

# HEALTH PACK
health_pack_active = False
health_pack_x = 0
health_pack_y = 0
health_pack_speed = 2

# CREATE HEALTH PACK IMAGE
health_pack = pygame.Surface((40, 40), pygame.SRCALPHA)
pygame.draw.circle(health_pack, (255, 0, 0), (20, 20), 20)
pygame.draw.rect(health_pack, (255,255,255), (16, 8, 8, 24))
pygame.draw.rect(health_pack, (255,255,255), (8, 16, 24, 8))

# ENEMIES
enemy_images = [
    pygame.transform.scale(pygame.image.load(resource_path('enemy.png')), (64,64)),
    pygame.transform.scale(pygame.image.load(resource_path('enemy1.png')), (64,64)),
    pygame.transform.scale(pygame.image.load(resource_path('enmy.png')), (64,64)),
    pygame.transform.scale(pygame.image.load(resource_path('enemy2.png')), (64,64))
]

num_of_enemies = 4

enemyImg = []
enemyX = []
enemyY = []
enemyX_change = []
enemyY_change = []

for i in range(num_of_enemies):
    enemyImg.append(random.choice(enemy_images))
    enemyX.append(random.randint(0, WIDTH - 64))
    enemyY.append(random.randint(50, 150))
    enemyX_change.append(random.choice([-3, 3]))
    enemyY_change.append(random.uniform(1, 1))

# BULLET
bulletImg = pygame.transform.scale(
    pygame.image.load(resource_path('bullet.png')), (32, 32)
)

bulletX = 0
bulletY = playerY
bulletY_change = 20
bullet_state = "ready"

# SCORE
score_value = 0
high_score = load_high_score()

font = pygame.font.SysFont("Arial", 32)
over_font = pygame.font.SysFont("Arial", 64)

game_over = False
you_win = False
paused = False

# CONTROLS
move_left = False
move_right = False

# BUTTONS
button_size = 80
left_btn = pygame.Rect(50, HEIGHT - 120, button_size, button_size)
right_btn = pygame.Rect(150, HEIGHT - 120, button_size, button_size)
shoot_btn = pygame.Rect(WIDTH - 130, HEIGHT - 120, button_size, button_size)
exit_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 160, 200, 60)
pause_btn = pygame.Rect(WIDTH//2 - 60, 20, 100, 60)
return_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 80, 200, 60)

# FUNCTIONS
def draw_buttons():
    pygame.draw.rect(screen, (0, 0, 255), left_btn)
    pygame.draw.rect(screen, (0, 0, 255), right_btn)
    pygame.draw.rect(screen, (255, 0, 0), shoot_btn)
    pygame.draw.rect(screen, (255, 255, 0), pause_btn)

    small_font = pygame.font.SysFont("Arial", 30)

    screen.blit(small_font.render("L", True, (255,255,255)), (left_btn.x+25, left_btn.y+20))
    screen.blit(small_font.render("R", True, (255,255,255)), (right_btn.x+25, right_btn.y+20))
    screen.blit(small_font.render("FIRE", True, (255,255,255)), (shoot_btn.x+10, shoot_btn.y+20))

    text = "PLAY" if paused else "PAUSE"
    screen.blit(small_font.render(text, True, (0,0,0)), (pause_btn.x+10, pause_btn.y+15))

def draw_return_button():
    pygame.draw.rect(screen, (0, 200, 0), return_btn)
    text = pygame.font.SysFont("Arial", 30).render("RESTART", True, (255,255,255))
    screen.blit(text, (return_btn.x + 40, return_btn.y + 15))

def draw_exit_button():
    pygame.draw.rect(screen, (200, 0, 0), exit_btn)
    text = pygame.font.SysFont("Arial", 30).render("EXIT", True, (255,255,255))
    screen.blit(text, (exit_btn.x + 60, exit_btn.y + 15))

def show_score():
    screen.blit(font.render(f"Score : {score_value}", True, (0,255,0)), (10,10))

def show_high_score():
    screen.blit(font.render(f"High Score : {high_score}", True, (255,255,0)), (10,50))

def show_health():
    screen.blit(font.render(f"Health : {player_health}", True, (255,0,0)), (10,90))

def player(x, y):
    screen.blit(playerImg, (x, y))

def enemy(x, y, i):
    screen.blit(enemyImg[i], (x, y))

def fire_bullet(x, y):
    global bullet_state
    if bullet_state == "ready":
        shoot_sound.play()
    bullet_state = "fire"
    screen.blit(bulletImg, (x + 16, y + 10))

def isCollision(ex, ey, bx, by):
    distance = math.sqrt((math.pow(ex - bx, 2)) + (math.pow(ey - by, 2)))
    return distance < 40

def reset_game():
    global playerX, player_health, score_value
    global game_over, paused, bullet_state
    global bulletY, you_win, health_pack_active

    playerX = WIDTH // 2
    player_health = max_health
    score_value = 0
    bullet_state = "ready"
    bulletY = playerY
    game_over = False
    paused = False
    you_win = False
    health_pack_active = False

    for i in range(num_of_enemies):
        enemyX[i] = random.randint(0, WIDTH - 64)
        enemyY[i] = random.randint(50, 150)

# GAME LOOP
running = True
while running:

    screen.blit(background, (0, 0))

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # HEALTH DROP EVERY 8 SEC
        if event.type == HEALTH_DROP_EVENT:
            if not game_over and not paused:
                player_health -= 0

                if player_health < 0:
                    player_health = 0

                # SPAWN HEALTH PACK
                health_pack_active = True
                health_pack_x = random.randint(50, WIDTH - 50)
                health_pack_y = -40

                if player_health <= 0:
                    game_over = True

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if event.key == pygame.K_p:
                paused = not paused

            if event.key == pygame.K_r:
                reset_game()

            if event.key == pygame.K_q:
                high_score = 0
                score_value = 0
                save_high_score(0)

            if not game_over and not paused:

                if event.key == pygame.K_LEFT:
                    move_left = True

                if event.key == pygame.K_RIGHT:
                    move_right = True

                if event.key == pygame.K_UP and bullet_state == "ready":
                    bulletX = playerX
                    bulletY = playerY
                    fire_bullet(bulletX, bulletY)

        if event.type == pygame.KEYUP:

            if event.key == pygame.K_LEFT:
                move_left = False

            if event.key == pygame.K_RIGHT:
                move_right = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if pause_btn.collidepoint(event.pos):
                paused = not paused

            if return_btn.collidepoint(event.pos):
                reset_game()

            if exit_btn.collidepoint(event.pos):
                pygame.quit()
                sys.exit()

            if not paused:

                if left_btn.collidepoint(event.pos):
                    move_left = True

                if right_btn.collidepoint(event.pos):
                    move_right = True

                if shoot_btn.collidepoint(event.pos) and bullet_state == "ready":
                    bulletX = playerX
                    bulletY = playerY
                    fire_bullet(bulletX, bulletY)

        if event.type == pygame.MOUSEBUTTONUP:
            move_left = False
            move_right = False

    if not game_over and not paused:

        # PLAYER MOVE
        if move_left:
            playerX -= player_speed

        if move_right:
            playerX += player_speed

        playerX = max(0, min(WIDTH - 64, playerX))

        # HEALTH PACK MOVE
        if health_pack_active:

            health_pack_y += health_pack_speed

            screen.blit(health_pack, (health_pack_x, health_pack_y))

            # PLAYER CLAIM HEALTH
            player_rect = pygame.Rect(playerX, playerY, 64, 64)
            health_rect = pygame.Rect(health_pack_x, health_pack_y, 40, 40)

            if player_rect.colliderect(health_rect):

                if player_health < max_health:
                    player_health += 1

                health_pack_active = False

            if health_pack_y > HEIGHT:
                health_pack_active = False

        # ENEMIES
        for i in range(num_of_enemies):

            enemyX[i] += enemyX_change[i]
            enemyY[i] += enemyY_change[i]

            if enemyX[i] <= 0 or enemyX[i] >= WIDTH - 64:
                enemyX_change[i] *= -1

            if enemyY[i] > HEIGHT:
                enemyY[i] = random.randint(-150, 0)
                enemyX[i] = random.randint(0, WIDTH - 64)

            # PLAYER DAMAGE
            if enemyY[i] > playerY - 40:

                player_health -= 1

                enemyX[i] = random.randint(0, WIDTH - 64)
                enemyY[i] = random.randint(50, 150)

                if player_health <= 0:
                    player_health = 0
                    game_over = True

            # BULLET COLLISION
            if bullet_state == "fire" and isCollision(enemyX[i], enemyY[i], bulletX, bulletY):

                explosion_sound.play()

                bulletY = playerY
                bullet_state = "ready"

                score_value += 1

                if score_value > high_score:
                    high_score = score_value
                    save_high_score(high_score)

                enemyX[i] = random.randint(0, WIDTH - 64)
                enemyY[i] = random.randint(50, 150)
                enemyImg[i] = random.choice(enemy_images)

                if score_value >= 100:
                    you_win = True
                    game_over = True

            enemy(enemyX[i], enemyY[i], i)

        # BULLET MOVE
        if bulletY <= 0:
            bulletY = playerY
            bullet_state = "ready"

        if bullet_state == "fire":
            fire_bullet(bulletX, bulletY)
            bulletY -= bulletY_change

    # DRAW
    player(playerX, playerY)

    show_score()
    show_high_score()
    show_health()

    draw_buttons()

    # PAUSE
    if paused:
        screen.blit(over_font.render("PAUSED", True, (255,255,0)),
                    (WIDTH//2 - 120, HEIGHT//2 - 50))

        draw_return_button()
        draw_exit_button()

    # GAME OVER
    if game_over:

        if you_win:
            screen.blit(over_font.render("YOU WIN!", True, (0,255,0)),
                        (WIDTH//2 - 150, HEIGHT//2 - 50))
        else:
            screen.blit(over_font.render("GAME OVER", True, (255,0,0)),
                        (WIDTH//2 - 200, HEIGHT//2 - 50))

        draw_return_button()
        draw_exit_button()

    pygame.display.update()
    clock.tick(60)

pygame.quit()