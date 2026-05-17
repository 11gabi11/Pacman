import pygame
import os

class SoundManager:
    eat_sound = None
    death_sound = None
    levelup_sound = None
    gameover_sound = None
    ghost_death_sound = None
    current_volume = 0.5

    @staticmethod
    def init():
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
                pygame.mixer.set_num_channels(32)
            except:
                print("Nu s-a putut initializa driverul de sunet.")
                return

        base_path = os.path.dirname(__file__)
        sounds_path = os.path.join(base_path, 'assets', 'sounds')

        try:
            #incarc muzica de fundal
            pygame.mixer.music.load(os.path.join(sounds_path, 'basic.mp3'))
            pygame.mixer.music.set_volume(0.4)

            #incarc restul efectelor sonore
            SoundManager.eat_sound = pygame.mixer.Sound(os.path.join(sounds_path, 'eat.mp3'))
            SoundManager.death_sound = pygame.mixer.Sound(os.path.join(sounds_path, 'death.mp3'))
            SoundManager.levelup_sound = pygame.mixer.Sound(os.path.join(sounds_path, 'levelup.mp3'))
            SoundManager.gameover_sound = pygame.mixer.Sound(os.path.join(sounds_path, 'gameover.mp3'))
            SoundManager.ghost_death_sound = pygame.mixer.Sound(os.path.join(sounds_path, 'ghost_death.mp3'))
            
            SoundManager.update_volumes()
        except Exception as e:
            print(f"Eroare la incarcarea fisierelor audio: {e}")

    @staticmethod
    #setez volumul in functie de muzica de fundal
    def update_volumes():
        vol = SoundManager.current_volume
        pygame.mixer.music.set_volume(vol * 0.4)
        if SoundManager.eat_sound: SoundManager.eat_sound.set_volume(vol * 0.2)
        if SoundManager.death_sound: SoundManager.death_sound.set_volume(vol * 0.8)
        if SoundManager.levelup_sound: SoundManager.levelup_sound.set_volume(vol * 0.8)
        if SoundManager.gameover_sound: SoundManager.gameover_sound.set_volume(vol * 0.8)
        if SoundManager.ghost_death_sound: SoundManager.ghost_death_sound.set_volume(vol * 0.6)

    #actualizez volumul general
    @staticmethod
    def set_volume_level(level_idx):
        from settings import SOUND_LEVELS
        if 0 <= level_idx < len(SOUND_LEVELS):
            SoundManager.current_volume = SOUND_LEVELS[level_idx]
            SoundManager.update_volumes()

    @staticmethod
    def play_background():
        if pygame.mixer.get_init():
            pygame.mixer.music.play(-1)

    @staticmethod
    def stop_background():
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    @staticmethod
    def play_eat():
        if SoundManager.eat_sound:
            SoundManager.eat_sound.stop() #opresc sunetul anterior in cazul in care pacman mananca 2 puncte la rand
            SoundManager.eat_sound.play()

    @staticmethod
    def play_death():
        SoundManager.stop_background()
        pygame.mixer.stop()
        if SoundManager.death_sound:
            SoundManager.death_sound.play()

    @staticmethod
    def play_levelup():
        SoundManager.stop_background()
        pygame.mixer.stop()
        if SoundManager.levelup_sound:
            SoundManager.levelup_sound.play()

    @staticmethod
    def play_gameover():
        SoundManager.stop_background()
        pygame.mixer.stop()
        if SoundManager.gameover_sound:
            SoundManager.gameover_sound.play()

    @staticmethod
    def play_ghost_death():
        if SoundManager.ghost_death_sound:
            SoundManager.ghost_death_sound.stop()
            SoundManager.ghost_death_sound.play()
