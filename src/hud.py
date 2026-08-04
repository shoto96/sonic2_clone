"""HUD estilo Sonic 2 original com score, time, rings, lives"""
import pygame
from src.constants import *

class HUD:
    def __init__(self):
        self.font_score = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 28)
        self.flash_ring = False
        self.flash_timer = 0
    
    def update(self, player):
        if player.rings == 0:
            self.flash_timer += 1
            self.flash_ring = (self.flash_timer // 15) % 2 == 0
        else:
            self.flash_ring = False
            self.flash_timer = 0
    
    def draw(self, screen, player, zone_name="EMERALD HILL", act=1):
        # Fundo escuro semi-transparente no topo
        hud_bg = pygame.Surface((SCREEN_WIDTH, 80), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 80))
        screen.blit(hud_bg, (0, 0))
        
        # SCORE
        score_text = self.font_score.render(f"SCORE  {player.score:06d}", True, COLOR_WHITE)
        screen.blit(score_text, (20, 10))
        
        # TIME
        minutes = int(player.level_time // 3600)
        seconds = int((player.level_time % 3600) // 60)
        centis = int((player.level_time % 60) * 100 // 60)
        time_str = f"TIME   {minutes:01d}:{seconds:02d}:{centis:02d}"
        time_color = COLOR_RED if minutes >= 9 else COLOR_WHITE
        time_text = self.font_score.render(time_str, True, time_color)
        screen.blit(time_text, (20, 45))
        
        # RINGS
        ring_color = COLOR_RED if self.flash_ring else COLOR_RING
        rings_text = self.font_score.render(f"RINGS  {player.rings:03d}", True, ring_color)
        screen.blit(rings_text, (350, 10))
        
        # LIVES
        lives_text = self.font_score.render(f"SONIC x {player.lives}", True, COLOR_WHITE)
        screen.blit(lives_text, (350, 45))
        
        # ZONE / ACT
        zone_text = self.font_large.render(zone_name, True, COLOR_RING)
        screen.blit(zone_text, (SCREEN_WIDTH - zone_text.get_width() - 20, 10))
        
        act_text = self.font_large.render(f"ACT {act}", True, COLOR_RING)
        screen.blit(act_text, (SCREEN_WIDTH - act_text.get_width() - 20, 50))
    
    def draw_title_card(self, screen, zone_name, act, progress):
        """Animação de title card ao iniciar fase"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        zone_surf = self.font_large.render(zone_name, True, COLOR_WHITE)
        act_surf = self.font_large.render(f"ACT {act}", True, COLOR_WHITE)
        
        offset = int((1 - progress) * 200)
        screen.blit(zone_surf, (SCREEN_WIDTH//2 - zone_surf.get_width()//2, SCREEN_HEIGHT//2 - 60 + offset))
        screen.blit(act_surf, (SCREEN_WIDTH//2 - act_surf.get_width()//2, SCREEN_HEIGHT//2 + 20 + offset))
    
    def draw_game_over(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        go_text = self.font_large.render("GAME OVER", True, COLOR_RED)
        screen.blit(go_text, (SCREEN_WIDTH//2 - go_text.get_width()//2, SCREEN_HEIGHT//2 - 40))
        
        retry = self.font_score.render("Press ENTER to retry", True, COLOR_WHITE)
        screen.blit(retry, (SCREEN_WIDTH//2 - retry.get_width()//2, SCREEN_HEIGHT//2 + 30))
    
    def draw_act_clear(self, screen, player, progress):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        
        clear_text = self.font_large.render("ACT CLEAR", True, COLOR_RING)
        screen.blit(clear_text, (SCREEN_WIDTH//2 - clear_text.get_width()//2, 150))
        
        ring_bonus = player.rings * 100
        time_bonus = max(0, (6000 - player.level_time) // 10)
        
        y = 250
        for label, val in [("RING BONUS", ring_bonus), ("TIME BONUS", time_bonus)]:
            lbl = self.font_score.render(f"{label}", True, COLOR_WHITE)
            val_s = self.font_score.render(f"{val:05d}", True, COLOR_RING)
            screen.blit(lbl, (SCREEN_WIDTH//2 - 150, y))
            screen.blit(val_s, (SCREEN_WIDTH//2 + 50, y))
            y += 50
        
        total = player.score + ring_bonus + time_bonus
        total_s = self.font_large.render(f"TOTAL  {total:06d}", True, COLOR_WHITE)
        screen.blit(total_s, (SCREEN_WIDTH//2 - total_s.get_width()//2, y + 20))
