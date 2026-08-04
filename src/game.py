"""Game Engine principal - gerencia estados, loop, câmera, colisões e rendering"""
import pygame
import sys
import math
from src.constants import *
from src.player import SonicPlayer
from src.level import TileMap, generate_level_1, generate_level_2, TILE_EMPTY
from src.entities import RingScatter, Particle, Enemy, FloatingText, Spring, Monitor
from src.hud import HUD
from src.sound_manager import SoundManager
from src.asset_generator import generate_background, generate_title_screen

class GameState:
    MENU = 0
    TITLE_CARD = 1
    PLAYING = 2
    ACT_CLEAR = 3
    GAME_OVER = 4
    LEVEL_TRANSITION = 5

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_NAME)
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.sound = SoundManager()
        self.hud = HUD()
        
        self.state = GameState.MENU
        self.title_screen = None
        self.bg_surface = None
        
        self.player = None
        self.tilemap = None
        self.camera_x = 0
        self.camera_y = 0
        
        self.scattered_rings = []
        self.particles = []
        self.enemies = []
        self.springs = []
        self.monitors = []
        self.floating_texts = []
        
        self.current_level = 1
        self.title_card_timer = 0
        self.act_clear_timer = 0
        self.zone_name = "EMERALD HILL"
        
        self.debug_mode = False
        
        self._init_title()
    
    def _init_title(self):
        self.title_screen = generate_title_screen()
    
    def _load_level(self, level_num):
        self.current_level = level_num
        if level_num == 1:
            data = generate_level_1()
            self.zone_name = "EMERALD HILL"
        else:
            data = generate_level_2()
            self.zone_name = "CHEMICAL PLANT"
        
        self.tilemap = TileMap(data)
        self.bg_surface = generate_background(self.tilemap.width * TILE_SIZE, SCREEN_HEIGHT)
        
        # Spawn player
        self.player = SonicPlayer(100, 25 * TILE_SIZE, self.sound)
        self.camera_x = 0
        self.camera_y = max(0, self.player.y - SCREEN_HEIGHT // 2 - 100)
        
        # Reset entities
        self.scattered_rings = []
        self.particles = []
        self.enemies = []
        self.springs = []
        self.monitors = []
        self.floating_texts = []
        
        # Scan tilemap for entities
        from src.level import TILE_ENEMY_MOTOBUG, TILE_ENEMY_CRAB, TILE_SPRING, TILE_MONITOR
        for ty in range(self.tilemap.height):
            for tx in range(self.tilemap.width):
                tile = self.tilemap.get_tile(tx, ty)
                if tile == TILE_ENEMY_MOTOBUG or tile == TILE_ENEMY_CRAB:
                    self.enemies.append(Enemy(tx * TILE_SIZE + TILE_SIZE//2, ty * TILE_SIZE + TILE_SIZE//2, tile))
                    self.tilemap.set_tile(tx, ty, TILE_EMPTY)
                elif tile == TILE_SPRING:
                    self.springs.append(Spring(tx, ty))
                    self.tilemap.set_tile(tx, ty, TILE_EMPTY)
                elif tile == TILE_MONITOR:
                    self.monitors.append(Monitor(tx, ty))
                    self.tilemap.set_tile(tx, ty, TILE_EMPTY)
        
        self.title_card_timer = 0
        self.state = GameState.TITLE_CARD
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_F3:
                    self.debug_mode = not self.debug_mode
                
                if self.state == GameState.MENU:
                    if event.key == pygame.K_RETURN:
                        self._load_level(1)
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_RETURN:
                        self._load_level(self.current_level)
                
                elif self.state == GameState.ACT_CLEAR:
                    if event.key == pygame.K_RETURN:
                        if self.current_level < 2:
                            self._load_level(self.current_level + 1)
                        else:
                            self.state = GameState.MENU
        
        keys = pygame.key.get_pressed()
        return keys
    
    def update_camera(self):
        # Câmera suave seguindo o player
        target_x = self.player.x - SCREEN_WIDTH // 3
        target_y = self.player.y - SCREEN_HEIGHT // 2
        
        # Limites
        max_x = self.tilemap.width * TILE_SIZE - SCREEN_WIDTH
        max_y = self.tilemap.height * TILE_SIZE - SCREEN_HEIGHT
        
        target_x = max(0, min(target_x, max_x))
        target_y = max(-200, min(target_y, max_y))
        
        # Lerp suave
        self.camera_x += (target_x - self.camera_x) * 0.1
        self.camera_y += (target_y - self.camera_y) * 0.05
        self.camera_y = max(-200, self.camera_y)
    
    def check_entity_collisions(self):
        player_rect = self.player.get_rect()
        
        # Rings no tilemap
        interactions = self.tilemap.get_interactive_at(player_rect)
        for tx, ty, tile, trect in interactions:
            if tile == TILE_RING:
                self.player.add_ring()
                self.tilemap.set_tile(tx, ty, TILE_EMPTY)
                # Partícula
                for _ in range(3):
                    self.particles.append(Particle(trect.centerx, trect.centery, COLOR_RING, 2, 15, 2))
            elif tile == TILE_SPIKE:
                if self.player.state != STATE_HURT and self.player.state != STATE_DEAD:
                    self.player.hurt()
                    # Scatter rings
                    for _ in range(min(self.player.rings, 16)):
                        self.scattered_rings.append(RingScatter(self.player.x, self.player.y))
            elif tile == TILE_CHECKPOINT:
                self.sound.play('checkpoint')
                self.tilemap.set_tile(tx, ty, TILE_EMPTY)
                self.floating_texts.append(FloatingText(trect.x, trect.y - 20, "CHECKPOINT!", COLOR_WHITE))
            elif tile == TILE_GOAL:
                if self.state != GameState.ACT_CLEAR:
                    self.sound.play('goal')
                    self.state = GameState.ACT_CLEAR
                    self.act_clear_timer = 0
        
        # Scattered rings
        for ring in self.scattered_rings[:]:
            ring_rect = pygame.Rect(ring.x - 6, ring.y - 6, 12, 12)
            if player_rect.colliderect(ring_rect):
                self.player.add_ring()
                self.scattered_rings.remove(ring)
        
        # Enemies
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            er = enemy.get_rect()
            if player_rect.colliderect(er):
                # Sonic ataca por cima (jump/roll)
                if self.player.state in (STATE_JUMP, STATE_ROLL, STATE_SPINDASH) and self.player.y_speed > 0:
                    if player_rect.bottom < er.centery + 8:
                        enemy.alive = False
                        self.player.y_speed = -5
                        self.player.score += 100
                        self.sound.play('destroy')
                        self.floating_texts.append(FloatingText(enemy.x, enemy.y - 20, "100", COLOR_WHITE))
                        for _ in range(6):
                            self.particles.append(Particle(enemy.x, enemy.y, COLOR_RED, 3, 20, 3))
                        continue
                
                if self.player.state != STATE_HURT and self.player.state != STATE_DEAD:
                    self.player.hurt()
                    for _ in range(min(self.player.rings, 16)):
                        self.scattered_rings.append(RingScatter(self.player.x, self.player.y))
        
        # Springs
        for spring in self.springs:
            if spring.rect.colliderect(player_rect):
                spring.trigger(self.player, self.sound)
            spring.update()
        
        # Monitors
        for monitor in self.monitors:
            monitor.update()
            if monitor.rect.colliderect(player_rect):
                if self.player.state in (STATE_JUMP, STATE_ROLL, STATE_SPINDASH):
                    if self.player.y_speed > 0:
                        parts = monitor.break_monitor(self.player, self.sound)
                        self.particles.extend(parts)
                        self.floating_texts.append(FloatingText(monitor.x, monitor.y - 30, "RING!", COLOR_RING))
        
        # Morte por queda
        if self.player.y > self.tilemap.height * TILE_SIZE + 100:
            if self.player.state != STATE_DEAD:
                self.player.die()
    
    def update(self, keys):
        if self.state == GameState.MENU:
            return
        
        if self.state == GameState.TITLE_CARD:
            self.title_card_timer += 1
            if self.title_card_timer > 120:
                self.state = GameState.PLAYING
            return
        
        if self.state == GameState.ACT_CLEAR:
            self.act_clear_timer += 1
            self.player.update(1, keys, self.tilemap)
            self.update_camera()
            return
        
        if self.state == GameState.GAME_OVER:
            return
        
        # PLAYING
        self.player.update(1, keys, self.tilemap)
        self.update_camera()
        self.hud.update(self.player)
        self.check_entity_collisions()
        
        # Update entities
        for ring in self.scattered_rings[:]:
            if not ring.update():
                self.scattered_rings.remove(ring)
        
        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)
        
        for enemy in self.enemies:
            enemy.update(self.tilemap)
        
        for ft in self.floating_texts[:]:
            if not ft.update():
                self.floating_texts.remove(ft)
        
        # Game over check
        if self.player.state == STATE_DEAD and self.player.y > self.tilemap.height * TILE_SIZE + 200:
            if self.player.lives <= 0:
                self.state = GameState.GAME_OVER
            else:
                # Respawn
                self._load_level(self.current_level)
    
    def draw(self):
        if self.state == GameState.MENU:
            if self.title_screen:
                self.screen.blit(self.title_screen, (0, 0))
            else:
                self.screen.fill(COLOR_SKY)
            pygame.display.flip()
            return
        
        # Draw level
        self.tilemap.draw(self.screen, int(self.camera_x), int(self.camera_y), self.bg_surface)
        
        # Draw entities
        for spring in self.springs:
            spring.draw(self.screen, int(self.camera_x), int(self.camera_y), self.tilemap.textures)
        
        for monitor in self.monitors:
            monitor.draw(self.screen, int(self.camera_x), int(self.camera_y), self.tilemap.textures)
        
        for ring in self.scattered_rings:
            ring.draw(self.screen, int(self.camera_x), int(self.camera_y))
        
        for enemy in self.enemies:
            enemy.draw(self.screen, int(self.camera_x), int(self.camera_y), self.tilemap.textures)
        
        # Draw player
        self.player.draw(self.screen, int(self.camera_x), int(self.camera_y))
        
        # Draw particles on top
        for p in self.particles:
            p.draw(self.screen, int(self.camera_x), int(self.camera_y))
        
        for ft in self.floating_texts:
            ft.draw(self.screen, int(self.camera_x), int(self.camera_y), self.hud.font_score)
        
        # HUD
        if self.state != GameState.TITLE_CARD:
            self.hud.draw(self.screen, self.player, self.zone_name, self.current_level)
        
        # Title card
        if self.state == GameState.TITLE_CARD:
            progress = min(1.0, self.title_card_timer / 60)
            self.hud.draw_title_card(self.screen, self.zone_name, self.current_level, progress)
        
        # Act clear
        if self.state == GameState.ACT_CLEAR:
            progress = min(1.0, self.act_clear_timer / 60)
            self.hud.draw_act_clear(self.screen, self.player, progress)
        
        # Game over
        if self.state == GameState.GAME_OVER:
            self.hud.draw_game_over(self.screen)
        
        # Debug info
        if self.debug_mode:
            font = pygame.font.Font(None, 24)
            debug_lines = [
                f"State: {self.player.state}",
                f"X: {self.player.x:.1f} Y: {self.player.y:.1f}",
                f"XSpd: {self.player.x_speed:.2f} YSpd: {self.player.y_speed:.2f}",
                f"GSpd: {self.player.ground_speed:.2f} Angle: {self.player.angle}",
                f"Grounded: {self.player.grounded}",
                f"FPS: {int(self.clock.get_fps())}",
                f"Camera: {int(self.camera_x)}, {int(self.camera_y)}",
            ]
            for i, line in enumerate(debug_lines):
                txt = font.render(line, True, (255, 255, 0))
                self.screen.blit(txt, (10, 100 + i * 22))
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            keys = self.handle_events()
            self.update(keys)
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
