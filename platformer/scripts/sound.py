"""
Système de son — musique de fond + effets sonores.
"""
import pygame
import os

_AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

_sounds = {}
_music_volume = 0.5
_sfx_volume   = 0.7
_current_music = None


def init():
    """Initialise le mixer pygame."""
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.mixer.init()
    _load_sounds()


def _load_sounds():
    global _sounds
    sfx_files = {
        "jump": "sound_jump.mp3",
        "dash": "sounds_dash.mp3",
    }
    for key, filename in sfx_files.items():
        path = os.path.join(_AUDIO_DIR, filename)
        if os.path.exists(path):
            _sounds[key] = pygame.mixer.Sound(path)
            _sounds[key].set_volume(_sfx_volume)
        else:
            print(f"[sound] Fichier manquant: {filename}")


def play_music(name: str, loop: bool = True):
    """Joue une musique de fond. name = 'bg' ou 'gameover'."""
    global _current_music
    files = {
        "bg":       "music_bg.mp3",
        "gameover": "music_gameover.mp3",
    }
    filename = files.get(name)
    if not filename:
        return
    path = os.path.join(_AUDIO_DIR, filename)
    if not os.path.exists(path):
        print(f"[sound] Musique manquante: {filename}")
        return
    if _current_music == name:
        return  # déjà en cours
    pygame.mixer.music.stop()
    pygame.mixer.music.load(path)
    pygame.mixer.music.set_volume(_music_volume)
    pygame.mixer.music.play(-1 if loop else 0)
    _current_music = name


def stop_music():
    pygame.mixer.music.stop()
    global _current_music
    _current_music = None


def play_sfx(name: str):
    """Joue un effet sonore. name = 'jump' ou 'dash'."""
    if name in _sounds:
        _sounds[name].play()


def set_music_volume(vol: float):
    global _music_volume
    _music_volume = max(0.0, min(1.0, vol))
    pygame.mixer.music.set_volume(_music_volume)


def set_sfx_volume(vol: float):
    global _sfx_volume
    _sfx_volume = max(0.0, min(1.0, vol))
    for s in _sounds.values():
        s.set_volume(_sfx_volume)
