# constants.py
import pygame

# Ekran
WIDTH = 1280
HEIGHT = 720
FPS = 60

# Boje
WHITE = (255, 255, 255)
GOLD = (239, 196, 64)
PURPLE = (110, 39, 153)
GREEN = (34, 139, 34)
RED = (178, 34, 34)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)

# Titule po erama (Svaka nosi raspon od 20 zvjezdica)
TITLES = [
    # Apprentice Era
    "Potion Apprentice I", "Potion Apprentice II", "Potion Apprentice III",
    # Alchemist Era
    "Junior Alchemist", "Alchemist", "Senior Alchemist",
    # Brewer Era
    "Potion Brewer", "Master Brewer", "Grand Brewer",
    # Arcane Era
    "Arcane Adept", "Mystic Adept", "Rune Alchemist",
    # Sage Era
    "Elder Alchemist", "Alchemy Sage", "Grand Sage",
    # Legendary Era
    "Legendary Alchemist", "Transmutation Master", "Elixir Archmage",
    # Divine Era
    "Celestial Alchemist", "Eternal Alchemist", "Primordial Alchemist",
    # Ascension Era
    "Ascended Alchemist", "Alchemical Sovereign", "The Infinite Alchemist"
]

# Mapiranje tečnosti u bočicama (izrezivanje iz potions.png)
# Slika ima 3 reda i 8 kolona bočica
POTION_ROWS = 3
POTION_COLS = 8