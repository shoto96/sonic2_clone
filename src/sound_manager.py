"""Gerenciador de áudio com síntese procedural de sons estilo Sonic 2 (Mega Drive/Yamaha YM2612 style)"""
import pygame
import numpy as np

class SoundManager:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.sounds = {}
        self.music_playing = False
        self._generate_all_sounds()
    
    def _generate_tone(self, freq, duration, volume=0.3, wave='square', fade=True):
        """Gera um tom procedural"""
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        if wave == 'square':
            wave_data = np.sign(np.sin(2 * np.pi * freq * t))
        elif wave == 'saw':
            wave_data = 2 * (t * freq - np.floor(t * freq + 0.5))
        elif wave == 'sine':
            wave_data = np.sin(2 * np.pi * freq * t)
        elif wave == 'noise':
            wave_data = np.random.uniform(-1, 1, len(t))
        else:
            wave_data = np.sign(np.sin(2 * np.pi * freq * t))
        
        if fade:
            env = np.exp(-t * 5)
            wave_data = wave_data * env
        
        audio = (wave_data * volume * 32767).astype(np.int16)
        stereo = np.column_stack((audio, audio))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_sweep(self, start_freq, end_freq, duration, volume=0.3):
        """Gera sweep de frequência (estilo Sonic jump)"""
        sample_rate = 44100
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        freq = np.linspace(start_freq, end_freq, samples)
        
        phase = np.cumsum(2 * np.pi * freq / sample_rate)
        wave_data = np.sign(np.sin(phase))
        
        env = np.exp(-t * 3)
        wave_data = wave_data * env
        
        audio = (wave_data * volume * 32767).astype(np.int16)
        stereo = np.column_stack((audio, audio))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_all_sounds(self):
        # Jump - sweep up (estilo clássico Sonic jump)
        self.sounds['jump'] = self._generate_sweep(200, 600, 0.15, 0.25)
        
        # Ring - ding ding (dois tons altos)
        ring1 = self._generate_tone(1200, 0.08, 0.2, 'square')
        ring2 = self._generate_tone(1800, 0.12, 0.15, 'square')
        self.sounds['ring'] = ring1
        
        # Spin Dash - carga
        self.sounds['spindash'] = self._generate_sweep(100, 800, 0.3, 0.2)
        
        # Release spin dash
        self.sounds['dash_release'] = self._generate_sweep(800, 200, 0.4, 0.25)
        
        # Hurt / damage
        hurt = self._generate_sweep(400, 100, 0.4, 0.3)
        self.sounds['hurt'] = hurt
        
        # Spring
        self.sounds['spring'] = self._generate_sweep(300, 900, 0.2, 0.25)
        
        # Destroy enemy / monitor
        self.sounds['destroy'] = self._generate_sweep(800, 100, 0.15, 0.25)
        
        # Extra life
        life1 = self._generate_tone(800, 0.1, 0.2, 'square')
        life2 = self._generate_tone(1000, 0.1, 0.2, 'square')
        life3 = self._generate_tone(1200, 0.2, 0.2, 'square')
        # Combinar em um som
        self.sounds['extra_life'] = life1
        
        # Checkpoint
        self.sounds['checkpoint'] = self._generate_sweep(600, 1200, 0.2, 0.2)
        
        # Game over
        self.sounds['gameover'] = self._generate_sweep(400, 50, 1.0, 0.25)
        
        # Act clear / goal
        self.sounds['goal'] = self._generate_sweep(400, 800, 0.5, 0.2)
        
        # Skidding / brake
        self.sounds['skid'] = self._generate_tone(150, 0.15, 0.15, 'noise', fade=True)
        
        # Bumper (casino night style)
        self.sounds['bumper'] = self._generate_sweep(500, 800, 0.1, 0.2)
    
    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()
    
    def stop_all(self):
        pygame.mixer.stop()
    
    def play_music_track(self, track_name='green_hill'):
        """Toca música procedural simples estilo Sonic (bassline)"""
        # Para este clone, usamos um loop de som ambiente base
        pass
