"""Gera sprites e assets proceduralmente no estilo Sonic 2 Classic"""
import pygame
import math
from src.constants import *

def create_surface(size, color_key=None):
    s = pygame.Surface(size, pygame.SRCALPHA)
    if color_key:
        s.fill(color_key)
        s.set_colorkey(color_key)
    return s

def draw_sonic_sprite(state, facing_right=True, frame=0):
    """Desenha sprite do Sonic estilo clássico proceduralmente"""
    w, h = 40, 40
    surf = create_surface((w, h))
    
    # Paleta Sonic
    blue = COLOR_SONIC_BLUE
    skin = COLOR_SONIC_SKIN
    white = COLOR_WHITE
    black = COLOR_BLACK
    red = COLOR_RED
    
    # Body base (círculo azul)
    cx, cy = w // 2, h // 2 + 2
    
    if state == STATE_IDLE:
        # Corpo azul
        pygame.draw.ellipse(surf, blue, (8, 10, 24, 26))
        # Barriga/pele
        pygame.draw.ellipse(surf, skin, (12, 18, 16, 16))
        # Olhos (branco)
        eye_x = 22 if facing_right else 14
        pygame.draw.ellipse(surf, white, (eye_x, 12, 10, 14))
        # Pupila
        pup_x = 26 if facing_right else 14
        pygame.draw.circle(surf, black, (pup_x, 19), 2)
        # Nariz
        nose_x = 30 if facing_right else 8
        pygame.draw.circle(surf, black, (nose_x, 21), 2)
        # Orelhas
        ear1 = (10, 8) if not facing_right else (26, 8)
        ear2 = (6, 12) if not facing_right else (30, 12)
        pygame.draw.polygon(surf, blue, [ear1, ear2, (cx, 14)])
        pygame.draw.polygon(surf, skin, [ear1, (ear1[0]+2, ear1[1]+3), (cx, 14)])
        # Luvas
        hand_x = 6 if not facing_right else 32
        pygame.draw.circle(surf, white, (hand_x, 28), 4)
        # Sapatos
        shoe_x = 12 if not facing_right else 24
        pygame.draw.ellipse(surf, red, (shoe_x, 32, 10, 6))
        pygame.draw.rect(surf, white, (shoe_x+2, 32, 6, 2))
        # Espinhos
        spike_pts = []
        if facing_right:
            spike_pts = [(28, 14), (34, 10), (32, 18), (36, 16), (30, 22)]
        else:
            spike_pts = [(10, 14), (4, 10), (6, 18), (2, 16), (8, 22)]
        for pt in spike_pts:
            pygame.draw.polygon(surf, blue, [(cx, cy-2), pt, (cx+(-4 if facing_right else 4), cy+4)])
    
    elif state in (STATE_WALK, STATE_RUN):
        # Corpo inclinado
        offset = frame % 4
        lean = 2 if state == STATE_RUN else 1
        body_rect = pygame.Rect(8, 12 + offset, 24, 22)
        pygame.draw.ellipse(surf, blue, body_rect)
        pygame.draw.ellipse(surf, skin, (12, 18 + offset, 16, 12))
        # Olhos
        eye_x = 22 if facing_right else 14
        pygame.draw.ellipse(surf, white, (eye_x, 14 + offset, 10, 12))
        pup_x = 26 if facing_right else 14
        pygame.draw.circle(surf, black, (pup_x, 20 + offset), 2)
        nose_x = 30 if facing_right else 8
        pygame.draw.circle(surf, black, (nose_x, 22 + offset), 2)
        # Pernas correndo (blur effect)
        for i in range(3):
            leg_y = 30 + i * 3 + (frame * 2) % 6
            leg_x = 16 + i * 3
            pygame.draw.ellipse(surf, red, (leg_x, leg_y, 8, 4))
            pygame.draw.rect(surf, white, (leg_x+2, leg_y, 4, 2))
        # Espinhos atrás
        if facing_right:
            pygame.draw.polygon(surf, blue, [(8, 16), (2, 12), (6, 20)])
            pygame.draw.polygon(surf, blue, [(10, 22), (4, 24), (10, 26)])
        else:
            pygame.draw.polygon(surf, blue, [(30, 16), (36, 12), (32, 20)])
            pygame.draw.polygon(surf, blue, [(28, 22), (34, 24), (28, 26)])
    
    elif state in (STATE_JUMP, STATE_ROLL, STATE_SPINDASH):
        # Spin ball - círculo azul com linha de movimento
        pygame.draw.circle(surf, blue, (cx, cy), 14)
        pygame.draw.circle(surf, skin, (cx, cy), 8)
        # Brilho de rotação
        angle = (frame * 30) % 360
        for r in range(6, 14, 3):
            px = cx + int(r * math.cos(math.radians(angle)))
            py = cy + int(r * math.sin(math.radians(angle)))
            pygame.draw.circle(surf, white, (px, py), 1)
            px2 = cx + int(r * math.cos(math.radians(angle + 180)))
            py2 = cy + int(r * math.sin(math.radians(angle + 180)))
            pygame.draw.circle(surf, white, (px2, py2), 1)
    
    elif state == STATE_HURT:
        # Sonic machucado - olhos "X"
        pygame.draw.ellipse(surf, blue, (8, 10, 24, 24))
        pygame.draw.ellipse(surf, skin, (12, 16, 16, 14))
        eye_x = 22 if facing_right else 14
        pygame.draw.line(surf, black, (eye_x, 16), (eye_x+4, 20), 2)
        pygame.draw.line(surf, black, (eye_x+4, 16), (eye_x, 20), 2)
        pygame.draw.line(surf, black, (eye_x+6, 16), (eye_x+10, 20), 2)
        pygame.draw.line(surf, black, (eye_x+10, 16), (eye_x+6, 20), 2)
    
    return pygame.transform.flip(surf, not facing_right, False)


def generate_tile_textures():
    """Gera texturas de tiles estilo Green Hill / Emerald Hill Zone"""
    tiles = {}
    ts = TILE_SIZE
    
    # Tile 1: Grama topo (checkered pattern estilo Sonic)
    surf = create_surface((ts, ts))
    # Terra
    surf.fill(COLOR_GROUND_DIRT)
    # Camada de grama
    pygame.draw.rect(surf, COLOR_GROUND_MID, (0, 0, ts, ts//2))
    pygame.draw.rect(surf, COLOR_GROUND_TOP, (0, 0, ts, 6))
    # Padrão checkered estilo Sonic
    for x in range(0, ts, 8):
        for y in range(6, ts//2, 8):
            if (x // 8 + y // 8) % 2 == 0:
                pygame.draw.rect(surf, (0, 100, 0), (x, y, 8, 8))
    tiles['grass_top'] = surf
    
    # Tile 2: Terra pura
    surf = create_surface((ts, ts))
    surf.fill(COLOR_GROUND_DIRT)
    for x in range(0, ts, 8):
        for y in range(0, ts, 8):
            if (x // 8 + y // 8) % 2 == 0:
                pygame.draw.rect(surf, (140, 80, 40), (x, y, 8, 8))
    tiles['dirt'] = surf
    
    # Tile 3: Plataforma flutuante
    surf = create_surface((ts, ts))
    pygame.draw.rect(surf, COLOR_GROUND_TOP, (0, 0, ts, 8))
    pygame.draw.rect(surf, COLOR_GROUND_MID, (0, 8, ts, 8))
    pygame.draw.rect(surf, COLOR_GROUND_DIRT, (4, 16, ts-8, ts-16))
    tiles['platform'] = surf
    
    # Tile 4: Loop piece (curva 45 graus)
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    # Desenha arco
    for i in range(ts):
        for j in range(ts):
            dist = math.sqrt(i*i + j*j)
            if ts * 0.6 < dist < ts * 0.9:
                surf.set_at((i, j), COLOR_GROUND_TOP if j < 4 else COLOR_GROUND_MID)
    tiles['loop'] = surf
    
    # Tile 5: Checkpoint
    surf = create_surface((ts, ts))
    pygame.draw.rect(surf, (180, 180, 180), (10, 0, 12, ts))
    pygame.draw.circle(surf, COLOR_RED, (16, 8), 4)
    tiles['checkpoint'] = surf
    
    # Tile 6: Spring
    surf = create_surface((ts, ts))
    pygame.draw.rect(surf, (200, 200, 200), (12, 16, 8, 16))
    # Mola
    for i in range(4):
        y = 4 + i * 4
        pygame.draw.arc(surf, (180, 180, 0), (8, y, 16, 8), 0, math.pi, 2)
    tiles['spring'] = surf
    
    # Tile 7: Spike
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    for i in range(4):
        x = i * 8 + 2
        pygame.draw.polygon(surf, (160, 160, 160), [(x, ts), (x+4, ts-16), (x+8, ts)])
        pygame.draw.polygon(surf, (120, 120, 120), [(x+2, ts), (x+4, ts-12), (x+6, ts)])
    tiles['spike'] = surf
    
    # Tile 8: Ring
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    pygame.draw.circle(surf, COLOR_RING, (ts//2, ts//2), 10, 3)
    pygame.draw.circle(surf, (255, 255, 200), (ts//2-2, ts//2-2), 3)
    tiles['ring'] = surf
    
    # Tile 9: Monitor
    surf = create_surface((ts, ts))
    pygame.draw.rect(surf, COLOR_MONITOR, (4, 4, ts-8, ts-8))
    pygame.draw.rect(surf, COLOR_BLACK, (6, 6, ts-12, ts-12))
    pygame.draw.rect(surf, COLOR_MONITOR_SCREEN, (8, 8, ts-16, ts-16))
    # Ícone de ring no monitor
    pygame.draw.circle(surf, COLOR_RING, (ts//2, ts//2), 5, 2)
    tiles['monitor'] = surf
    
    # Tile 10: Goal post
    surf = create_surface((ts, ts))
    pygame.draw.rect(surf, (200, 200, 200), (14, 0, 4, ts))
    pygame.draw.circle(surf, COLOR_RED, (16, 8), 6)
    pygame.draw.rect(surf, COLOR_WHITE, (10, 24, 12, 8))
    tiles['goal'] = surf
    
    # Tile 11: Water surface
    surf = create_surface((ts, ts))
    surf.fill(COLOR_WATER)
    for x in range(0, ts, 4):
        y = int(3 * math.sin(x * 0.5))
        pygame.draw.line(surf, (100, 200, 255), (x, y), (x, 4))
    tiles['water'] = surf
    
    # Tile 12: Bridge / rope
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    pygame.draw.line(surf, (160, 100, 50), (0, 8), (ts, 8), 3)
    for x in range(0, ts, 8):
        pygame.draw.line(surf, (140, 80, 40), (x, 8), (x, 16), 2)
    tiles['bridge'] = surf
    
    # Tile 13: Motobug (inimigo)
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    # Corpo vermelho
    pygame.draw.ellipse(surf, COLOR_RED, (4, 10, 24, 16))
    # Olhos
    pygame.draw.circle(surf, COLOR_WHITE, (20, 14), 4)
    pygame.draw.circle(surf, COLOR_BLACK, (22, 14), 2)
    # Rodas
    pygame.draw.circle(surf, (80, 80, 80), (10, 28), 4)
    pygame.draw.circle(surf, (80, 80, 80), (22, 28), 4)
    tiles['enemy_motobug'] = surf
    
    # Tile 14: Crabmeat (inimigo)
    surf = create_surface((ts, ts))
    surf.fill((0, 0, 0, 0))
    # Corpo vermelho
    pygame.draw.ellipse(surf, COLOR_RED, (6, 12, 20, 14))
    # Olhos em cima
    pygame.draw.circle(surf, COLOR_WHITE, (12, 8), 4)
    pygame.draw.circle(surf, COLOR_WHITE, (20, 8), 4)
    pygame.draw.circle(surf, COLOR_BLACK, (12, 8), 2)
    pygame.draw.circle(surf, COLOR_BLACK, (20, 8), 2)
    # Patas
    pygame.draw.line(surf, (160, 160, 160), (6, 24), (2, 30), 3)
    pygame.draw.line(surf, (160, 160, 160), (26, 24), (30, 30), 3)
    tiles['enemy_crab'] = surf
    
    return tiles


def generate_background(width, height):
    """Gera background parallax estilo Green Hill"""
    surf = pygame.Surface((width, height))
    
    # Gradiente de céu
    for y in range(height):
        ratio = y / height
        r = int(104 - ratio * 40)
        g = int(176 - ratio * 60)
        b = int(248 - ratio * 40)
        pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
    
    # Nuvens estilo Sonic (simples)
    cloud_color = (255, 255, 255)
    for i in range(5):
        cx = i * 250 + 50
        cy = 80 + (i % 3) * 40
        pygame.draw.ellipse(surf, cloud_color, (cx, cy, 100, 40))
        pygame.draw.ellipse(surf, cloud_color, (cx+20, cy-20, 60, 40))
        pygame.draw.ellipse(surf, cloud_color, (cx-20, cy-10, 50, 35))
    
    # Montanhas ao fundo
    for i in range(-50, width + 100, 150):
        h = 100 + (i % 3) * 40
        pygame.draw.polygon(surf, (0, 120, 0), [(i, height-100), (i+75, height-100-h), (i+150, height-100)])
        pygame.draw.polygon(surf, (0, 160, 0), [(i+20, height-100), (i+75, height-100-h+20), (i+130, height-100)])
    
    # Palmeiras estilo checkered
    for i in range(100, width, 400):
        # Tronco
        pygame.draw.rect(surf, (160, 100, 40), (i, height-180, 12, 80))
        # Folhas
        pygame.draw.ellipse(surf, COLOR_GROUND_TOP, (i-20, height-200, 52, 30))
        pygame.draw.ellipse(surf, (0, 140, 0), (i-15, height-195, 42, 20))
    
    return surf


def generate_title_screen():
    """Gera a tela de título estilo Sonic 2"""
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    # Background
    bg = generate_background(SCREEN_WIDTH, SCREEN_HEIGHT)
    surf.blit(bg, (0, 0))
    
    # Logo Sonic (estilizado)
    font_large = pygame.font.Font(None, 120)
    font_small = pygame.font.Font(None, 50)
    
    title = font_large.render("SONIC", True, COLOR_SONIC_BLUE)
    subtitle = font_large.render("THE HEDGEHOG", True, COLOR_SONIC_BLUE)
    num = font_large.render("2", True, COLOR_RED)
    
    surf.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 120))
    surf.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 220))
    surf.blit(num, (SCREEN_WIDTH//2 + 200, 110))
    
    # Sonic sprite grande
    sonic = draw_sonic_sprite(STATE_IDLE, True, 0)
    sonic_big = pygame.transform.scale(sonic, (120, 120))
    surf.blit(sonic_big, (SCREEN_WIDTH//2 - 60, 320))
    
    press_start = font_small.render("PRESS ENTER TO START", True, COLOR_WHITE)
    surf.blit(press_start, (SCREEN_WIDTH//2 - press_start.get_width()//2, 520))
    
    copyright = font_small.render("SEGA 1992 STYLE CLONE", True, (180, 180, 180))
    surf.blit(copyright, (SCREEN_WIDTH//2 - copyright.get_width()//2, 620))
    
    return surf
