import time
import json
import os
import random
from collections import deque

PROFILE_FILE = "player_profile.json"

# Podrazumevani čisti profil od nule
USER_PROFILE = {
    "name": "Alchemist Apprentice",
    "stars": 0,
    "level": 1,
    "avatar_index": 0,
    "last_week_checked": time.time(),
    "games_played": 0,
    "puzzles_solved": 0,
    "best_moves": 0
}

def load_profile():
    global USER_PROFILE
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in data.items():
                    USER_PROFILE[k] = v
        except Exception as e:
            print("[GREŠKA] Neuspešno učitavanje profila:", e)
    else:
        save_profile()

def save_profile():
    try:
        with open(PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(USER_PROFILE, f, indent=4)
    except Exception as e:
        print("[GREŠKA] Neuspešno čuvanje profila:", e)

load_profile()

TITLES_LIST = [
    ("Apprentice Era", "Potion Apprentice I"),
    ("Apprentice Era", "Potion Apprentice II"),
    ("Apprentice Era", "Potion Apprentice III"),
    ("Alchemist Era", "Junior Alchemist"),
    ("Alchemist Era", "Alchemist"),
    ("Alchemist Era", "Senior Alchemist"),
    ("Brewer Era", "Potion Brewer"),
    ("Brewer Era", "Master Brewer"),
    ("Brewer Era", "Grand Brewer"),
    ("Arcane Era", "Arcane Adept"),
    ("Arcane Era", "Mystic Adept"),
    ("Arcane Era", "Rune Alchemist"),
    ("Sage Era", "Elder Alchemist"),
    ("Sage Era", "Alchemy Sage"),
    ("Sage Era", "Grand Sage"),
    ("Legendary Era", "Legendary Alchemist"),
    ("Legendary Era", "Transmutation Master"),
    ("Legendary Era", "Elixir Archmage"),
    ("Divine Era", "Celestial Alchemist"),
    ("Divine Era", "Eternal Alchemist"),
    ("Divine Era", "Primordial Alchemist"),
    ("Ascension Era", "Ascended Alchemist"),
    ("Ascension Era", "Alchemical Sovereign"),
    ("Ascension Era", "The Infinite Alchemist")
]

def get_rank_and_era():
    stars = USER_PROFILE.get("stars", 0)
    index = stars // 20
    if index >= len(TITLES_LIST):
        index = len(TITLES_LIST) - 1
    return TITLES_LIST[index]

def _check_min_moves(capacities, target):
    """Pomoćna BFS funkcija koja vraća minimalan broj poteza za rješenje nivoa."""
    start_state = [capacities[0]] + [0] * (len(capacities) - 1)
    queue = deque([(start_state, 0)])
    visited = {tuple(start_state)}
    
    while queue:
        curr, dist = queue.popleft()
        if target in curr:
            return dist
            
        for i in range(len(capacities)):
            for j in range(len(capacities)):
                if i != j:
                    next_state = list(curr)
                    space = capacities[j] - next_state[j]
                    amount = min(next_state[i], space)
                    if amount > 0:
                        next_state[i] -= amount
                        next_state[j] += amount
                        t_state = tuple(next_state)
                        if t_state not in visited:
                            visited.add(t_state)
                            queue.append((next_state, dist + 1))
    return -1

def generate_level_data(lvl):
    # FIKSIRAN PRVI NIVO KAO 8, 5, 3
    if lvl == 1:
        return [8, 5, 3], [8, 0, 0], 4
        
    rng = random.Random(lvl + 1000)
    
    # Određivanje broja boca (od 3 do 6 boca kako nivoi rastu)
    if lvl < 5:
        num_jugs = 3
    elif lvl < 15:
        num_jugs = rng.choice([3, 4])
    elif lvl < 30:
        num_jugs = rng.choice([4, 5])
    else:
        num_jugs = rng.choice([4, 5, 6])
        
    attempts = 0
    while attempts < 1000:
        attempts += 1
        capacities = []
        
        if num_jugs == 3:
            max_cap = rng.randint(8, 24)
            c2 = rng.randint(4, max_cap - 2)
            c3 = rng.randint(2, c2 - 1)
            capacities = [max_cap, c2, c3]
        elif num_jugs == 4:
            capacities = [rng.randint(12, 30), rng.randint(8, 14), rng.randint(5, 9), rng.randint(2, 4)]
        elif num_jugs == 5:
            capacities = [rng.randint(16, 35), rng.randint(12, 18), rng.randint(8, 11), rng.randint(4, 7), rng.randint(2, 3)]
        else: # 6 boca
            capacities = [rng.randint(20, 40), rng.randint(15, 22), rng.randint(11, 14), rng.randint(7, 10), rng.randint(4, 6), rng.randint(2, 3)]

        # Ciljna litraža ne smije biti veća od prve boce i mora biti logična
        target = rng.randint(2, capacities[0] - 1)
        
        # Provjera rješivosti: Mora zahtijevati makar 2 poteza!
        min_moves = _check_min_moves(capacities, target)
        if min_moves >= 2:
            start_volumes = [capacities[0]] + [0] * (num_jugs - 1)
            return capacities, start_volumes, target

    # Fallback u slučaju neočekivane greške u petlji
    return [12, 7, 5, 2], [12, 0, 0, 0], 6