"""Entidades do jogo: Rings scatter, inimigos, partículas, efeitos"""
import pygame
import math
import random
from src.constants import *

class RingScatter:
    """Anel que sai voando quando Sonic toma dano"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 3
        self.life = 300  # frames
        self.blink = False
    
    def update(self, gravity=GRAVITY):
        self.vy += gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life < 60:
            self.blink = (self.life // 4) % 2 == 0
        return self.life > 0
    
    def draw(self, screen, camera_x, camera_y):
        if self.blink:
            return
        cx = int(self.x - camera_x)
        cy = int(self.y - camera_y)
        pygame.draw.circle(screen, COLOR_RING, (cx, cy), 6, 2)
        pygame.draw.circle(screen, (255, 255, 200), (cx-2, cy-2), 2)


class Particle:
    """Partículas de efeito (dash, impacto, etc)"""
    def __init__(self, x, y, color, speed=3, life=20, size=3):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.pi * 2)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life > 0
    
    def draw(self, screen, camera_x, camera_y):
        alpha = self.life / self.max_life
        size = max(1, int(self.size * alpha))
        color = tuple(int(c * alpha + 255 * (1-alpha)) for c in self.color[:3])
        pygame.draw.circle(screen, color, (int(self.x - camera_x), int(self.y - camera_y)), size)


class Enemy:
    """Inimigo base com IA simples"""
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.width = 28
        self.height = 28
        self.alive = True
        self.direction = 1  # 1 = direita, -1 = esquerda
        self.speed = 0.5 + random.uniform(0, 0.5)
        self.anim_frame = 0
        self.anim_timer = 0
        
        if enemy_type == TILE_ENEMY_MOTOBUG:
            self.speed = 1.0
        elif enemy_type == TILE_ENEMY_CRAB:
            self.speed = 0.6
            self.shoot_timer = 0
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y - self.height//2, self.width, self.height)
    
    def update(self, tilemap):
        if not self.alive:
            return
        
        self.anim_timer += 1
        if self.anim_timer > 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4
        
        if self.type == TILE_ENEMY_MOTOBUG:
            self.x += self.speed * self.direction
            # Vira nas bordas
            tx = int((self.x + self.direction * 16) // TILE_SIZE)
            ty = int((self.y + 16) // TILE_SIZE)
            if not tilemap.is_solid(tx, ty):
                self.direction *= -1
            # Também vira se bate em parede
            tx_front = int((self.x + self.direction * 14) // TILE_SIZE)
            ty_check = int(self.y // TILE_SIZE)
            if tilemap.is_solid(tx_front, ty_check):
                self.direction *= -1
                
        elif self.type == TILE_ENEMY_CRAB:
            self.x += self.speed * self.direction
            tx = int((self.x + self.direction * 16) // TILE_SIZE)
            ty = int((self.y + 16) // TILE_SIZE)
            if not tilemap.is_solid(tx, ty):
                self.direction *= -1
            tx_front = int((self.x + self.direction * 14) // TILE_SIZE)
            ty_check = int(self.y // TILE_SIZE)
            if tilemap.is_solid(tx_front, ty_check):
                self.direction *= -1
    
    def draw(self, screen, camera_x, camera_y, textures):
        if not self.alive:
            return
        key = 'enemy_motobug' if self.type == TILE_ENEMY_MOTOBUG else 'enemy_crab'
        if key in textures:
            tex = textures[key]
            rect = tex.get_rect(center=(int(self.x - camera_x), int(self.y - camera_y)))
            if self.direction < 0:
                tex = pygame.transform.flip(tex, True, False)
                rect = tex.get_rect(center=(int(self.x - camera_x), int(self.y - camera_y)))
            screen.blit(tex, rect)
        else:
            pygame.draw.rect(screen, COLOR_RED, 
                           (self.x - self.width//2 - camera_x, 
                            self.y - self.height//2 - camera_y,
                            self.width, self.height))


class FloatingText:
    """Texto flutuante (pontos, etc)"""
    def __init__(self, x, y, text, color=COLOR_WHITE):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 60
        self.vy = -1.5
    
    def update(self):
        self.y += self.vy
        self.life -= 1
        return self.life > 0
    
    def draw(self, screen, camera_x, camera_y, font):
        surf = font.render(self.text, True, self.color)
        alpha = min(255, self.life * 4)
        surf.set_alpha(alpha)
        screen.blit(surf, (int(self.x - camera_x), int(self.y - camera_y)))


class Spring:
    """Mola que lança o player"""
    def __init__(self, x, y):
        self.x = x * TILE_SIZE + TILE_SIZE // 2
        self.y = y * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.active = True
        self.bounce = 0
    
    def update(self):
        if self.bounce > 0:
            self.bounce -= 1
    
    def trigger(self, player, sound):
        if self.bounce == 0:
            player.y_speed = -12
            player.x_speed = player.x_speed * 0.5
            player.grounded = False
            player.state = STATE_JUMP
            self.bounce = 10
            sound.play('spring')
    
    def draw(self, screen, camera_x, camera_y, textures):
        key = 'spring'
        if key in textures:
            offset = -8 if self.bounce > 0 else 0
            screen.blit(textures[key], (self.rect.x - camera_x, self.rect.y - camera_y + offset))


class Monitor:
    """Monitor de item"""
    def __init__(self, x, y):
        self.x = x * TILE_SIZE + TILE_SIZE // 2
        self.y = y * TILE_SIZE + TILE_SIZE // 2
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE - TILE_SIZE, TILE_SIZE, TILE_SIZE * 2)
        self.alive = True
        self.bob_offset = 0
    
    def update(self):
        self.bob_offset = math.sin(pygame.time.get_ticks() * 0.005) * 2
    
    def break_monitor(self, player, sound):
        if not self.alive:
            return []
        self.alive = False
        sound.play('destroy')
        player.add_ring()
        player.add_score(100)
        # Partículas
        particles = []
        for _ in range(8):
            particles.append(Particle(self.x, self.y, (200, 200, 200), 4, 30, 4))
        return particles
    
    def draw(self, screen, camera_x, camera_y, textures):
        if not self.alive:
            return
        key = 'monitor'
        if key in textures:
            screen.blit(textures[key], (self.rect.x - camera_x, self.rect.y - camera_y + int(self.bob_offset)))
