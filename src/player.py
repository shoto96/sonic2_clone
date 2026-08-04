"""Player Sonic com física fiel ao Sonic 2 original (momentum-based, slope factors, spin dash)"""
import pygame
import math
from src.constants import *
from src.sound_manager import SoundManager

class SonicPlayer:
    def __init__(self, x, y, sound_manager):
        self.x = x
        self.y = y
        self.ground_speed = 0.0
        self.x_speed = 0.0
        self.y_speed = 0.0
        self.angle = 0  # ângulo do chão em graus
        self.grounded = False
        self.facing_right = True
        self.state = STATE_IDLE
        self.anim_frame = 0
        self.anim_timer = 0
        
        # Spin dash
        self.spindash_charge = 0.0
        self.spindash_releasing = False
        
        # Rings e score
        self.rings = 0
        self.score = 0
        self.lives = 3
        
        # Invencibilidade pós-dano
        self.invincible = 0
        
        # Timer
        self.level_time = 0
        
        # Hitbox
        self.width = 20
        self.height = 39
        self.hitbox = pygame.Rect(0, 0, self.width, self.height)
        self.update_hitbox()
        
        self.sound = sound_manager
        self.debug = False
    
    def update_hitbox(self):
        if self.state in (STATE_JUMP, STATE_ROLL, STATE_SPINDASH):
            self.width = 20
            self.height = 20
        else:
            self.width = 20
            self.height = 39
        self.hitbox.centerx = int(self.x)
        self.hitbox.centery = int(self.y)
    
    def get_rect(self):
        r = pygame.Rect(0, 0, self.width, self.height)
        r.center = (int(self.x), int(self.y))
        return r
    
    def update(self, dt, keys, tilemap):
        if self.state == STATE_DEAD:
            self.y_speed += GRAVITY
            self.y += self.y_speed
            return
        
        self.level_time += dt
        if self.invincible > 0:
            self.invincible -= dt
        
        # Input
        left = keys[pygame.K_LEFT]
        right = keys[pygame.K_RIGHT]
        down = keys[pygame.K_DOWN]
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_z]
        
        # Guardar estado anterior do jump para detectar borda
        if not hasattr(self, '_jump_was_pressed'):
            self._jump_was_pressed = False
        jump_just_pressed = jump_pressed and not self._jump_was_pressed
        self._jump_was_pressed = jump_pressed
        
        if self.grounded:
            # === MOVIMENTO NO CHÃO ===
            slope_rad = math.radians(self.angle)
            
            if self.state == STATE_SPINDASH:
                if not down:
                    # Release spin dash
                    self.ground_speed = SPINDASH_MIN + self.spindash_charge
                    if not self.facing_right:
                        self.ground_speed = -self.ground_speed
                    self.state = STATE_ROLL
                    self.spindash_charge = 0.0
                    self.sound.play('dash_release')
                elif jump_just_pressed:
                    # Recarrega
                    self.spindash_charge = min(self.spindash_charge + SPINDASH_CHARGE, SPINDASH_MAX - SPINDASH_MIN)
                    self.sound.play('spindash')
            else:
                # Controle normal
                if down and abs(self.ground_speed) < 1.0 and self.state != STATE_JUMP:
                    # Entra em spin dash
                    if jump_just_pressed:
                        self.state = STATE_SPINDASH
                        self.spindash_charge = 0.0
                        self.sound.play('spindash')
                
                if left:
                    self.facing_right = False
                    if self.ground_speed > 0:
                        self.ground_speed -= DECEL
                        if self.ground_speed < 0:
                            self.ground_speed = -0.5
                        if abs(self.ground_speed) > 4:
                            self.sound.play('skid')
                    else:
                        self.ground_speed -= ACCEL
                        if self.ground_speed < -TOP_SPEED:
                            self.ground_speed = -TOP_SPEED
                
                elif right:
                    self.facing_right = True
                    if self.ground_speed < 0:
                        self.ground_speed += DECEL
                        if self.ground_speed > 0:
                            self.ground_speed = 0.5
                        if abs(self.ground_speed) > 4:
                            self.sound.play('skid')
                    else:
                        self.ground_speed += ACCEL
                        if self.ground_speed > TOP_SPEED:
                            self.ground_speed = TOP_SPEED
                else:
                    # Atrito
                    if self.ground_speed > 0:
                        self.ground_speed -= FRICTION
                        if self.ground_speed < 0:
                            self.ground_speed = 0
                    elif self.ground_speed < 0:
                        self.ground_speed += FRICTION
                        if self.ground_speed > 0:
                            self.ground_speed = 0
                
                # Slope factor
                if self.ground_speed != 0:
                    if self.state == STATE_ROLL:
                        slope_push = SLOPE_FACTOR_ROLL * math.sin(slope_rad)
                    else:
                        slope_push = SLOPE_FACTOR * math.sin(slope_rad)
                    self.ground_speed -= slope_push
                
                # Jump
                if jump_just_pressed and self.state != STATE_SPINDASH:
                    self.state = STATE_JUMP
                    self.grounded = False
                    self.y_speed = JUMP_FORCE
                    self.x_speed = self.ground_speed
                    self.sound.play('jump')
                
                # Roll se movendo rápido e pressionando down
                if down and abs(self.ground_speed) >= 1.0 and self.state != STATE_JUMP:
                    self.state = STATE_ROLL
                elif not down and self.state == STATE_ROLL:
                    self.state = STATE_WALK
                
                # Converte ground speed para velocidade cartesiana
                self.x_speed = self.ground_speed * math.cos(slope_rad)
                self.y_speed = self.ground_speed * math.sin(slope_rad)
                
                # Move horizontal
                self.x += self.x_speed
                # Move vertical seguindo o chão (simplified - tilemap collision ajusta)
                self.y += self.y_speed
                
                # Colisão com chão
                self.grounded = tilemap.check_ground(self)
                
                if not self.grounded:
                    self.state = STATE_JUMP
                    self.x_speed = self.ground_speed * math.cos(slope_rad)
                    self.y_speed = self.ground_speed * math.sin(slope_rad)
        
        else:
            # === MOVIMENTO NO AR ===
            if left:
                self.x_speed -= ACCEL
                self.facing_right = False
            elif right:
                self.x_speed += ACCEL
                self.facing_right = True
            
            # Gravidade
            self.y_speed += GRAVITY
            if self.y_speed > 16:
                self.y_speed = 16
            
            # Air drag
            if self.y_speed < 0 and self.y_speed > -4:
                if abs(self.x_speed) >= 0.125:
                    self.x_speed *= 0.96875
            
            self.x += self.x_speed
            self.y += self.y_speed
            
            # Checa se aterrissou
            if self.y_speed >= 0:
                landed = tilemap.check_ground(self)
                if landed:
                    self.grounded = True
                    self.ground_speed = self.x_speed
                    self.y_speed = 0
                    self.angle = tilemap.get_angle_at(int(self.x), int(self.y))
                    if abs(self.ground_speed) < 1.0:
                        self.state = STATE_IDLE
                    else:
                        self.state = STATE_WALK
            
            # Checa teto
            if self.y_speed < 0:
                if tilemap.check_ceiling(self):
                    self.y_speed = 0
        
        # Colisão lateral
        tilemap.check_walls(self)
        
        # Animação
        self._update_animation(dt)
        self.update_hitbox()
    
    def _update_animation(self, dt):
        self.anim_timer += dt * 60
        if self.state == STATE_IDLE:
            if self.anim_timer > 30:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 8
        elif self.state in (STATE_WALK, STATE_RUN):
            spd = abs(self.ground_speed)
            interval = max(2, int(8 - spd))
            if self.anim_timer > interval:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 4
        elif self.state in (STATE_JUMP, STATE_ROLL, STATE_SPINDASH):
            interval = 2
            if self.anim_timer > interval:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 8
    
    def hurt(self):
        if self.invincible > 0 or self.state == STATE_DEAD:
            return
        if self.rings > 0:
            # Scatter rings
            lost = min(self.rings, 32)
            self.rings -= lost
            self.state = STATE_HURT
            self.grounded = False
            self.y_speed = -4
            self.x_speed = 2 if self.facing_right else -2
            self.invincible = 120  # frames
            self.sound.play('hurt')
        else:
            self.die()
    
    def die(self):
        self.state = STATE_DEAD
        self.y_speed = -7
        self.x_speed = 0
        self.lives -= 1
        self.sound.play('gameover')
    
    def add_ring(self):
        self.rings += 1
        self.score += 10
        if self.rings % 100 == 0:
            self.lives += 1
            self.sound.play('extra_life')
        else:
            self.sound.play('ring')
    
    def add_score(self, points):
        self.score += points
    
    def draw(self, screen, camera_x, camera_y):
        if self.invincible > 0 and int(self.invincible / 4) % 2 == 0:
            return  # Blink effect
        
        from src.asset_generator import draw_sonic_sprite
        sprite = draw_sonic_sprite(self.state, self.facing_right, self.anim_frame)
        
        # Centraliza sprite na hitbox
        rect = sprite.get_rect(center=(int(self.x - camera_x), int(self.y - camera_y)))
        screen.blit(sprite, rect)
        
        if self.debug:
            pygame.draw.rect(screen, (255, 0, 0), 
                           (self.hitbox.x - camera_x, self.hitbox.y - camera_y, 
                            self.hitbox.width, self.hitbox.height), 1)
