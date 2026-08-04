"""Sistema de Tilemap, colisão e level design estilo Sonic 2"""
import pygame
import math
from src.constants import *
from src.asset_generator import generate_tile_textures

TILE_EMPTY = 0
TILE_GRASS = 1
TILE_DIRT = 2
TILE_PLATFORM = 3
TILE_LOOP = 4
TILE_CHECKPOINT = 5
TILE_SPRING = 6
TILE_SPIKE = 7
TILE_RING = 8
TILE_MONITOR = 9
TILE_GOAL = 10
TILE_WATER = 11
TILE_BRIDGE = 12
TILE_ENEMY_MOTOBUG = 13
TILE_ENEMY_CRAB = 14

class TileMap:
    def __init__(self, level_data):
        self.tiles = level_data
        self.height = len(level_data)
        self.width = len(level_data[0]) if self.height > 0 else 0
        self.textures = generate_tile_textures()
        self.tile_solid = {TILE_GRASS, TILE_DIRT, TILE_PLATFORM, TILE_LOOP, TILE_BRIDGE}
        self.tile_hazard = {TILE_SPIKE}
        self.tile_interactive = {TILE_SPRING, TILE_CHECKPOINT, TILE_GOAL, TILE_MONITOR}
        
        # Background parallax layers
        self.bg_offset = 0
        self.far_bg_offset = 0
    
    def get_tile(self, tx, ty):
        if 0 <= tx < self.width and 0 <= ty < self.height:
            return self.tiles[ty][tx]
        return TILE_EMPTY
    
    def set_tile(self, tx, ty, val):
        if 0 <= tx < self.width and 0 <= ty < self.height:
            self.tiles[ty][tx] = val
    
    def is_solid(self, tx, ty):
        return self.get_tile(tx, ty) in self.tile_solid
    
    def check_ground(self, player):
        """Verifica colisão com chão abaixo do player (AABB + pixel)"""
        rect = player.get_rect()
        # Pontos de verificação na base do player
        check_points = [
            rect.centerx,
            rect.left + 4,
            rect.right - 4
        ]
        
        found_ground = False
        lowest_y = player.y
        
        for px in check_points:
            tx = int(px // TILE_SIZE)
            # Verifica tile abaixo
            for dy in range(0, 4):
                ty = int((rect.bottom + dy) // TILE_SIZE)
                if self.is_solid(tx, ty):
                    tile_top = ty * TILE_SIZE
                    if rect.bottom <= tile_top + 8 and player.y_speed >= -1:
                        player.y = tile_top - player.height // 2
                        found_ground = True
                        lowest_y = min(lowest_y, float(tile_top - player.height // 2))
                        break
        
        return found_ground
    
    def check_ceiling(self, player):
        """Verifica colisão com teto"""
        rect = player.get_rect()
        check_points = [rect.centerx, rect.left + 4, rect.right - 4]
        for px in check_points:
            tx = int(px // TILE_SIZE)
            ty = int((rect.top - 2) // TILE_SIZE)
            if self.is_solid(tx, ty):
                tile_bottom = (ty + 1) * TILE_SIZE
                if rect.top < tile_bottom + 4:
                    player.y = tile_bottom + player.height // 2
                    return True
        return False
    
    def check_walls(self, player):
        """Verifica colisões laterais"""
        rect = player.get_rect()
        # Parede direita
        if player.x_speed > 0:
            tx = int((rect.right + player.x_speed) // TILE_SIZE)
            for dy in range(int(rect.top // TILE_SIZE), int(rect.bottom // TILE_SIZE) + 1):
                if self.is_solid(tx, dy):
                    player.x = tx * TILE_SIZE - player.width // 2 - 1
                    player.x_speed = 0
                    if player.grounded:
                        player.ground_speed = 0
                    break
        # Parede esquerda
        elif player.x_speed < 0:
            tx = int((rect.left + player.x_speed) // TILE_SIZE)
            for dy in range(int(rect.top // TILE_SIZE), int(rect.bottom // TILE_SIZE) + 1):
                if self.is_solid(tx, dy):
                    player.x = (tx + 1) * TILE_SIZE + player.width // 2 + 1
                    player.x_speed = 0
                    if player.grounded:
                        player.ground_speed = 0
                    break
    
    def get_angle_at(self, x, y):
        """Retorna ângulo aproximado do chão na posição"""
        tx = int(x // TILE_SIZE)
        ty = int(y // TILE_SIZE) + 1
        tile = self.get_tile(tx, ty)
        if tile == TILE_LOOP:
            return 45
        # Detecta inclinação por vizinhos
        left = self.is_solid(tx - 1, ty)
        right = self.is_solid(tx + 1, ty)
        up = self.is_solid(tx, ty - 1)
        down = self.is_solid(tx, ty + 1)
        
        if not left and right and not up:
            return -22
        elif left and not right and not up:
            return 22
        return 0
    
    def get_interactive_at(self, rect):
        """Retorna lista de tiles interativos sob o rect"""
        results = []
        for tx in range(int(rect.left // TILE_SIZE), int(rect.right // TILE_SIZE) + 1):
            for ty in range(int(rect.top // TILE_SIZE), int(rect.bottom // TILE_SIZE) + 1):
                tile = self.get_tile(tx, ty)
                if tile in self.tile_interactive or tile == TILE_RING or tile in self.tile_hazard:
                    trect = pygame.Rect(tx * TILE_SIZE, ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if rect.colliderect(trect):
                        results.append((tx, ty, tile, trect))
        return results
    
    def draw(self, screen, camera_x, camera_y, bg_surface):
        # Parallax background
        far_x = -(camera_x * 0.2) % bg_surface.get_width()
        mid_x = -(camera_x * 0.5) % bg_surface.get_width()
        
        screen.blit(bg_surface, (far_x, 0))
        if far_x > 0:
            screen.blit(bg_surface, (far_x - bg_surface.get_width(), 0))
        
        # Draw tiles visíveis
        start_tx = max(0, int(camera_x // TILE_SIZE) - 1)
        end_tx = min(self.width, int((camera_x + SCREEN_WIDTH) // TILE_SIZE) + 2)
        start_ty = max(0, int(camera_y // TILE_SIZE) - 1)
        end_ty = min(self.height, int((camera_y + SCREEN_HEIGHT) // TILE_SIZE) + 2)
        
        tile_map_draw = {
            TILE_GRASS: 'grass_top',
            TILE_DIRT: 'dirt',
            TILE_PLATFORM: 'platform',
            TILE_LOOP: 'loop',
            TILE_CHECKPOINT: 'checkpoint',
            TILE_SPRING: 'spring',
            TILE_SPIKE: 'spike',
            TILE_RING: 'ring',
            TILE_MONITOR: 'monitor',
            TILE_GOAL: 'goal',
            TILE_WATER: 'water',
            TILE_BRIDGE: 'bridge',
            TILE_ENEMY_MOTOBUG: 'enemy_motobug',
            TILE_ENEMY_CRAB: 'enemy_crab',
        }
        
        for ty in range(start_ty, end_ty):
            for tx in range(start_tx, end_tx):
                tile = self.tiles[ty][tx]
                if tile == TILE_EMPTY:
                    continue
                key = tile_map_draw.get(tile)
                if key and key in self.textures:
                    screen.blit(self.textures[key], 
                              (tx * TILE_SIZE - camera_x, ty * TILE_SIZE - camera_y))


def generate_level_1():
    """Gera Emerald Hill Zone Act 1 estilo level"""
    w, h = 300, 40
    level = [[TILE_EMPTY for _ in range(w)] for _ in range(h)]
    
    # Chão base
    ground_y = 30
    for x in range(w):
        for y in range(ground_y, h):
            if y == ground_y:
                level[y][x] = TILE_GRASS
            else:
                level[y][x] = TILE_DIRT
    
    # Plataformas flutuantes
    platforms = [
        (15, 25, 4), (22, 22, 3), (30, 20, 5),
        (45, 24, 3), (52, 19, 4), (60, 22, 3),
        (80, 25, 6), (90, 20, 4), (100, 24, 3),
        (120, 22, 5), (135, 18, 4), (150, 24, 6),
        (170, 20, 4), (185, 25, 5), (200, 19, 4),
        (220, 23, 6), (240, 20, 4), (260, 24, 5),
    ]
    for px, py, pw in platforms:
        for i in range(pw):
            level[py][px + i] = TILE_PLATFORM
    
    # Steps / rampas
    for i in range(8):
        level[ground_y - i][35 + i] = TILE_GRASS
        level[ground_y - i][35 + i + 1] = TILE_GRASS
    
    for i in range(6):
        level[ground_y - i][75 + i] = TILE_GRASS
        level[ground_y - i][75 + i + 1] = TILE_GRASS
    
    # Loops (simplified)
    loop_x = 110
    for i in range(8):
        level[ground_y - 1][loop_x + i] = TILE_LOOP
        level[ground_y - 2][loop_x + i] = TILE_LOOP
    
    # Rings patterns
    ring_patterns = [
        # Arcos
        [(20, 24), (21, 23), (22, 22), (23, 23), (24, 24)],
        [(50, 20), (51, 19), (52, 18), (53, 19), (54, 20)],
        [(85, 21), (86, 20), (87, 20), (88, 20), (89, 21)],
        [(130, 21), (131, 20), (132, 20), (133, 20), (134, 21)],
        [(175, 19), (176, 18), (177, 18), (178, 18), (179, 19)],
        [(230, 22), (231, 21), (232, 21), (233, 21), (234, 22)],
        # Linhas
        [(40, 26), (41, 26), (42, 26), (43, 26)],
        [(65, 21), (66, 21), (67, 21), (68, 21), (69, 21)],
        [(145, 23), (146, 23), (147, 23), (148, 23), (149, 23)],
        [(210, 22), (211, 22), (212, 22), (213, 22)],
        [(250, 23), (251, 23), (252, 23), (253, 23), (254, 23)],
    ]
    for pattern in ring_patterns:
        for rx, ry in pattern:
            if ry >= 0:
                level[ry][rx] = TILE_RING
    
    # Monitors
    monitors = [(28, 19), (58, 21), (95, 19), (138, 17), (188, 24), (245, 23)]
    for mx, my in monitors:
        level[my][mx] = TILE_MONITOR
    
    # Springs
    springs = [(18, 29), (48, 29), (108, 29), (168, 29), (218, 29)]
    for sx, sy in springs:
        level[sy][sx] = TILE_SPRING
    
    # Spikes
    spikes = [(38, 29), (78, 29), (128, 29), (198, 29), (238, 29)]
    for sx, sy in spikes:
        level[sy][sx] = TILE_SPIKE
    
    # Inimigos
    enemies = [
        (25, 29, TILE_ENEMY_MOTOBUG), (55, 29, TILE_ENEMY_MOTOBUG),
        (85, 29, TILE_ENEMY_CRAB), (115, 29, TILE_ENEMY_MOTOBUG),
        (155, 29, TILE_ENEMY_CRAB), (190, 29, TILE_ENEMY_MOTOBUG),
        (225, 29, TILE_ENEMY_CRAB), (255, 29, TILE_ENEMY_MOTOBUG),
    ]
    for ex, ey, etype in enemies:
        level[ey][ex] = etype
    
    # Checkpoint
    level[ground_y - 1][150] = TILE_CHECKPOINT
    
    # Goal
    level[ground_y - 1][290] = TILE_GOAL
    
    # Water em algumas partes baixas
    for x in range(200, 220):
        for y in range(ground_y + 2, h):
            level[y][x] = TILE_WATER
    
    return level


def generate_level_2():
    """Gera Chemical Plant Zone style level (mais desafiador)"""
    w, h = 250, 40
    level = [[TILE_EMPTY for _ in range(w)] for _ in range(h)]
    
    ground_y = 30
    for x in range(w):
        for y in range(ground_y, h):
            level[y][x] = TILE_GRASS if y == ground_y else TILE_DIRT
    
    # Mais plataformas e obstáculos
    for px, py, pw in [(10, 24, 3), (20, 20, 4), (35, 22, 3), (50, 18, 5),
                       (70, 24, 4), (90, 19, 3), (110, 23, 5), (130, 20, 4),
                       (150, 24, 3), (170, 18, 5), (190, 22, 4), (210, 20, 3)]:
        for i in range(pw):
            level[py][px + i] = TILE_PLATFORM
    
    # Rings
    for pattern in [
        [(15, 23), (16, 22), (17, 21), (18, 22), (19, 23)],
        [(55, 17), (56, 16), (57, 16), (58, 16), (59, 17)],
        [(115, 22), (116, 21), (117, 21), (118, 21), (119, 22)],
        [(175, 17), (176, 16), (177, 16), (178, 16), (179, 17)],
    ]:
        for rx, ry in pattern:
            level[ry][rx] = TILE_RING
    
    # Mais spikes
    for sx in range(30, 250, 25):
        level[ground_y][sx] = TILE_SPIKE
    
    # Inimigos
    for ex in range(15, 240, 20):
        level[ground_y - 1][ex] = TILE_ENEMY_MOTOBUG if ex % 40 == 15 else TILE_ENEMY_CRAB
    
    level[ground_y - 1][240] = TILE_GOAL
    
    return level
