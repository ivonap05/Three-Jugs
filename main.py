import pygame
import sys
import os
import time
import math

# Uvoz konstanti i logike iz novih modularnih fajlova
from constants import WIDTH, HEIGHT, BLACK, WHITE, GOLD, PURPLE
from config import USER_PROFILE, get_rank_and_era
from oracle import get_oracle_hint

class Game:
    def __init__(self):
        pygame.init()
        self.is_fullscreen = False
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Three Jugs: Alchemist's Trial")
        self.clock = pygame.time.Clock()
        
        # --- PODEŠAVANJE FANTASY FONTA ---
        base_dir = os.path.dirname(os.path.abspath(__file__))
        font_dir = os.path.join(base_dir, "assets")
        custom_font = os.path.join(font_dir, "Vecna Bold.ttf") 
        
        if os.path.exists(custom_font):
            self.font_title = pygame.font.Font(custom_font, 45)
            self.font_ui = pygame.font.Font(custom_font, 26)
            self.font_oracle_text = pygame.font.Font(custom_font, 24)
            self.font_btn = pygame.font.Font(custom_font, 18)
            self.font_popup = pygame.font.Font(custom_font, 28)
            self.font_small = pygame.font.Font(custom_font, 16)
        else:
            print("[UPOZORENJE] 'Vecna Bold.ttf' nije pronađen u assets folderu! Koristi se sistemski.")
            self.font_title = pygame.font.SysFont("Georgia", 32, bold=True)
            self.font_ui = pygame.font.SysFont("Georgia", 20, italic=True)
            self.font_oracle_text = pygame.font.SysFont("Georgia", 22, italic=True)
            self.font_btn = pygame.font.SysFont("Georgia", 18, bold=True)
            self.font_popup = pygame.font.SysFont("Georgia", 26, bold=True)
            self.font_small = pygame.font.SysFont("Georgia", 14)
        
        self.state = "MENU"
        self.music_on = True
        
        # Potrebne varijable za profil i help tabove
        self.editing_name = False
        self.help_tab = "OBJECTIVE"
        if "avatar_index" not in USER_PROFILE:
            USER_PROFILE["avatar_index"] = 0
        if "name" not in USER_PROFILE:
            USER_PROFILE["name"] = "Alchemist Apprentice"
        if "games_played" not in USER_PROFILE:
            USER_PROFILE["games_played"] = 0
        if "puzzles_solved" not in USER_PROFILE:
            USER_PROFILE["puzzles_solved"] = 0
        
        self.jug_capacities = []
        self.jug_volumes = [] 
        self.selected_jug = None
        self.moves_count = 0
        self.target_volume = 4
        
        self.is_animating = False
        self.anim_from = None
        self.anim_to = None
        self.anim_amount = 0.0
        self.anim_current = 0.0
        self.display_volumes = [] 
        
        self.hint_clicks = 0  
        self.show_hint_text = False
        self.hint_text_timer = 0
        self.current_hint_msg = ""
        self.earned_stars = 0
        self.level_start_time = 0
        
        self.load_assets()
        self.load_sounds()
        self.generate_procedural_avatars()
        self.apply_weekly_degradation()
        self.init_game_level()

    def safe_load(self, folder, filename, use_alpha=False, is_optional=False):
        full_path = os.path.join(folder, filename)
        if not os.path.exists(full_path):
            print(f"\n[UPOZORENJE] Fajl ne postoji: {filename} na lokaciji {full_path}")
            if is_optional:
                return None
            pygame.quit()
            sys.exit()
        return pygame.image.load(full_path).convert_alpha() if use_alpha else pygame.image.load(full_path).convert()

    def load_assets(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        img_dir = os.path.join(base_dir, "assets")
        
        self.bg_menu = self.safe_load(img_dir, "pocetni_ekran_background.png")
        self.bg_menu = pygame.transform.scale(self.bg_menu, (WIDTH, HEIGHT))
        
        self.bg_game = self.safe_load(img_dir, "background.png")
        self.bg_game = pygame.transform.scale(self.bg_game, (WIDTH, HEIGHT))
        
        self.logo = self.safe_load(img_dir, "logoo.jpg", use_alpha=False)
        self.logo.set_colorkey((0, 0, 0))
        self.logo = pygame.transform.scale(self.logo, (470, 260))
        
        self.btn_play_raw = self.safe_load(img_dir, "PLAY_btn.jpg", use_alpha=False)
        self.btn_play_raw.set_colorkey((0, 0, 0)) 
        self.btn_profile_raw = self.safe_load(img_dir, "PROFILE_btn.jpg", use_alpha=False)
        self.btn_profile_raw.set_colorkey((0, 0, 0))
        self.btn_exit_raw = self.safe_load(img_dir, "EXIT_btn.jpg", use_alpha=False)
        self.btn_exit_raw.set_colorkey((0, 0, 0))
        
        self.icon_sound_on = self.safe_load(img_dir, "viber_image_2026-06-24_12-53-38-926.jpg", use_alpha=False)
        self.icon_sound_on.set_colorkey((0, 0, 0))
        self.icon_sound_on = pygame.transform.scale(self.icon_sound_on, (55, 55))
        
        self.icon_sound_off = self.safe_load(img_dir, "viber_image_2026-06-24_12-53-38-940.jpg", use_alpha=False)
        self.icon_sound_off.set_colorkey((0, 0, 0))
        self.icon_sound_off = pygame.transform.scale(self.icon_sound_off, (55, 55))
        
        self.icon_help = self.safe_load(img_dir, "viber_image_2026-06-24_12-56-27-915.jpg", use_alpha=False)
        self.icon_help.set_colorkey((0, 0, 0))
        self.icon_help = pygame.transform.scale(self.icon_help, (65, 65))
        
        self.icon_oracle = self.safe_load(img_dir, "viber_image_2026-06-24_12-56-27-933.jpg", use_alpha=False)
        self.icon_oracle.set_colorkey((0, 0, 0))
        self.icon_oracle = pygame.transform.scale(self.icon_oracle, (100, 100))

        # Učitavanje i skaliranje specifične pozadine za profilni ekran
        self.bg_profile = self.safe_load(img_dir, "pozadina.png")
        self.bg_profile = pygame.transform.scale(self.bg_profile, (WIDTH, HEIGHT))

        # --- POPRAVLJENO: Učitavanje svih help slika u rječnik ---
        self.help_images = {}
        image_mapping = {
            "OBJECTIVE": "prvaa.jpg",
            "CONTROLS": "drugaa.jpg",
            "ORACLE HINT": "trecaa.jpg",
            "SCORING": "cetvrtaa.jpg",
            "TIPS": "petaaa.jpg"  
        }
        
        target_w = WIDTH - 380 - 10
        target_h = HEIGHT - 220 - 10
        
        for tab_name, filename in image_mapping.items():
            img_path = os.path.join(img_dir, filename)
            if os.path.exists(img_path):
                raw_img = pygame.image.load(img_path).convert_alpha()
                self.help_images[tab_name] = pygame.transform.smoothscale(raw_img, (target_w, target_h))
            else:
                self.help_images[tab_name] = None
        # --------------------------------------------------------
        
        star_loaded = self.safe_load(img_dir, "star.jpg", use_alpha=False, is_optional=True)
        if star_loaded:
            self.img_star = star_loaded
            self.img_star.set_colorkey((0, 0, 0))
            self.img_star_render = pygame.transform.scale(self.img_star, (45, 45))
        else:
            self.img_star_render = pygame.Surface((45, 45), pygame.SRCALPHA)
            pygame.draw.circle(self.img_star_render, (255, 215, 0), (22, 22), 20)
        
        self.all_bottle_textures = []
        for i in range(1, 7):
            filename = f"bottle{i}.png"
            bottle_raw = self.safe_load(img_dir, filename, use_alpha=True)
            bottle_scaled = pygame.transform.scale(bottle_raw, (120, 180))
            self.all_bottle_textures.append(bottle_scaled)


    def load_sounds(self):
        pygame.mixer.init()
        base_dir = os.path.dirname(os.path.abspath(__file__))
        sound_dir = os.path.join(base_dir, "assets")
        
        # Učitavanje zvučnih efekata (koristi se pygame.mixer.Sound)
        self.snd_click = pygame.mixer.Sound(os.path.join(sound_dir, "click.wav"))
        self.snd_pour = pygame.mixer.Sound(os.path.join(sound_dir, "pour.wav"))

        # DODAJ NOVI ZVUK POBJEDE OVDJE
        self.snd_victory = pygame.mixer.Sound(os.path.join(sound_dir, "victory.wav"))
        self.snd_victory.set_volume(0.6) # Podesi jačinu po želji
        
        # Podešavanje jačine zvuka (opciono, od 0.0 do 1.0)
        self.snd_click.set_volume(0.5)
        self.snd_pour.set_volume(0.6)
        
        # Učitavanje pozadinske muzike (koristi se pygame.mixer.music)
        pygame.mixer.music.load(os.path.join(sound_dir, "ambient_music.mp3"))
        pygame.mixer.music.set_volume(0.5)
        
        # Ako je muzika uključena u profilu, pusti je da ide u krug (-1 znači beskonačno)
        if self.music_on:
            pygame.mixer.music.play(-1)        

    def generate_procedural_avatars(self):
        self.avatars = []
        colors = [(145, 70, 220), (40, 160, 230), (220, 60, 90), (40, 190, 110), (240, 160, 20), (220, 200, 40)]
        for idx, col in enumerate(colors):
            surf = pygame.Surface((120, 120), pygame.SRCALPHA)
            pygame.draw.circle(surf, (25, 15, 35), (60, 60), 55)
            pygame.draw.circle(surf, col, (60, 60), 55, 4)
            points = []
            steps = 3 + idx
            for s in range(steps):
                angle = s * (2 * math.pi / steps) - math.pi/2
                px = 60 + int(30 * math.cos(angle))
                py = 60 + int(30 * math.sin(angle))
                points.append((px, py))
            if len(points) > 2:
                pygame.draw.polygon(surf, col, points, 2)
            pygame.draw.circle(surf, (255, 255, 255), (60, 60), 6)
            self.avatars.append(surf)

    def apply_weekly_degradation(self):
        current_time = time.time()
        one_week = 7 * 24 * 60 * 60
        if current_time - USER_PROFILE["last_week_checked"] >= one_week:
            USER_PROFILE["stars"] = max(0, USER_PROFILE["stars"] - 60)
            USER_PROFILE["last_week_checked"] = current_time

    def init_game_level(self):
        lvl = USER_PROFILE["level"]
        
        # Povećavamo broj odigranih partija čim se pokrene nivo
        if self.state == "GAME":
            USER_PROFILE["games_played"] += 1
            from config import save_profile
            save_profile()
            
        # POZIVAMO TVOJU LOGIKU IZ CONFIG.PY ZA GENERISANJE NIVOA
        from config import generate_level_data
        caps, vols, target = generate_level_data(lvl)
        
        self.jug_capacities = caps
        self.jug_volumes = vols
        self.target_volume = target

        # Ostatak inicijalizacije ostaje potpuno isti
        num_bottles = len(self.jug_capacities)
        self.active_bottle_shapes = self.all_bottle_textures[:num_bottles]
        self.display_volumes = [float(v) for v in self.jug_volumes]
        self.selected_jug = None
        self.moves_count = 0
        self.hint_clicks = 0
        self.level_start_time = time.time()
        self.show_hint_text = False
        self.is_animating = False

    def update_animations(self):
        if self.is_animating:
            speed = 0.20  # Brzina pražnjenja/punjenja tečnosti
            self.display_volumes[self.anim_from] -= speed
            self.display_volumes[self.anim_to] += speed
            self.anim_current += speed
            
            # Kada se animacija pretakanja završi
            if self.anim_current >= self.anim_amount:
                # Osiguravamo fiksne i tačne cijele vrijednosti nakon matematike sa u pokretnom zarezu
                self.display_volumes = [float(v) for v in self.jug_volumes]
                self.is_animating = False

                # LAGANO UTIŠAJ ZVUK (trajanje 200ms)
                self.snd_pour.fadeout(200)
                
                # Provera da li je nivo uspješno riješen (da li neka boca ima ciljnu litražu)
                if self.target_volume in self.jug_volumes:
                    
                    # --- OVAJ DIO JE PROMIJENJEN PREMA TVOJIM PRAVILIMA ---
                    elapsed_time = int(time.time() - self.level_start_time)
                    
                    # Logika za bazne zvjezdice na osnovu sekundi
                    if elapsed_time <= 20:
                        base_stars = 3
                    elif elapsed_time <= 40:
                        base_stars = 2
                    else:
                        base_stars = 1
                        
                    # Primjena limita na osnovu hintova
                    if self.hint_clicks == 1:
                        self.earned_stars = min(base_stars, 2)
                    elif self.hint_clicks >= 2:
                        self.earned_stars = min(base_stars, 1)
                    else:
                        self.earned_stars = base_stars
                        
                    if self.earned_stars < 1:
                        self.earned_stars = 1
                    # -----------------------------------------------------
                        
                    # Pravilno ažuriranje profila i statistika iz igre
                    USER_PROFILE["stars"] += self.earned_stars
                    USER_PROFILE["puzzles_solved"] += 1  # Dodajemo riješenu zagonetku
                    
                    # Bilježenje najboljeg rezultata (ako je 0 ili ako je trenutni broj poteza manji od starog rekorda)
                    if USER_PROFILE["best_moves"] == 0 or self.moves_count < USER_PROFILE["best_moves"]:
                        USER_PROFILE["best_moves"] = self.moves_count
                        
                    # Automatsko čuvanje osvježenih podataka u JSON fajl
                    from config import save_profile
                    save_profile()

                    if self.music_on:
                        self.snd_victory.play()
                    
                    # Prebacivanje stanja igre na popup ekran za kraj nivoa
                    self.state = "LEVEL_COMPLETED" 

    def draw_button(self, img, center_pos, scale_factor=0.22, hover=False):
        w, h = img.get_size()
        new_w = int(w * scale_factor)
        new_h = int(h * scale_factor)
        resized = pygame.transform.scale(img, (int(new_w * 1.05), int(new_h * 1.05))) if hover else pygame.transform.scale(img, (new_w, new_h))
        rect = resized.get_rect(center=center_pos)
        self.screen.blit(resized, rect)
        return rect

    def draw_menu(self):
        self.screen.blit(self.bg_menu, (0, 0))
        t = time.time() * 3
        bounce_y = int(math.sin(t) * 8)
        self.screen.blit(self.logo, (WIDTH // 2 - 230, 35 + bounce_y))
        
        mx, my = pygame.mouse.get_pos()
        sound_icon = self.icon_sound_on if self.music_on else self.icon_sound_off
        self.rect_sound = sound_icon.get_rect(topright=(WIDTH - 110, 30))
        self.screen.blit(sound_icon, self.rect_sound)
        
        self.rect_help = self.icon_help.get_rect(topright=(WIDTH - 25, 25))
        self.screen.blit(self.icon_help, self.rect_help)
        
        play_center = (WIDTH // 2 + 4, 360)
        profile_center = (WIDTH // 2 + 6, 485)
        exit_center = (WIDTH // 2 + 8, 610)
        
        hover_play = self.rect_play.collidepoint((mx, my)) if hasattr(self, 'rect_play') else False
        hover_profile = self.rect_profile.collidepoint((mx, my)) if hasattr(self, 'rect_profile') else False
        hover_exit = self.rect_exit.collidepoint((mx, my)) if hasattr(self, 'rect_exit') else False
        
        self.rect_play = self.draw_button(self.btn_play_raw, play_center, scale_factor=0.21, hover=hover_play)
        self.rect_profile = self.draw_button(self.btn_profile_raw, profile_center, scale_factor=0.21, hover=hover_profile)
        self.rect_exit = self.draw_button(self.btn_exit_raw, exit_center, scale_factor=0.21, hover=hover_exit)

    def draw_jug(self, index, x, y):
        cap = self.jug_capacities[index]
        disp_vol = self.display_volumes[index]
        potion_color = (186, 85, 211) # Lijepa alhemijska ljubičasta tečnost
        current_y = y
        angle = 0
        
        if self.selected_jug == index:
            current_y -= 30  
            
        if self.is_animating and self.anim_from == index:
            current_y -= 30
            if self.anim_to > self.anim_from:
                angle = -35  
            else:
                angle = 35   

        bw, bh = 120, 180
        final_bottle_surface = pygame.Surface((bw, bh), pygame.SRCALPHA)
        
        if disp_vol > 0:
            fill_pct = min(disp_vol / cap, 1.0)
            fluid_h = int(bh * fill_pct)
            
            raw_texture = self.active_bottle_shapes[index]
            mask = pygame.mask.from_surface(raw_texture)
            mask_surf = mask.to_surface(setcolor=(*potion_color, 255), unsetcolor=(0,0,0,0))
            
            fluid_only = pygame.Surface((bw, bh), pygame.SRCALPHA)
            fluid_rect = pygame.Rect(0, bh - fluid_h, bw, fluid_h)
            fluid_only.blit(mask_surf, (0, bh - fluid_h), fluid_rect)
            
            final_bottle_surface.blit(fluid_only, (0, 0))
            
            glass_overlay = raw_texture.copy()
            final_bottle_surface.blit(glass_overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            empty_glass = raw_texture.copy()
            empty_glass.set_alpha(110) 
            final_bottle_surface.blit(empty_glass, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        else:
            final_bottle_surface.blit(self.active_bottle_shapes[index], (0, 0))

        if angle != 0:
            rotated_surface = pygame.transform.rotate(final_bottle_surface, angle)
            new_rect = rotated_surface.get_rect(center=(x + bw // 2, current_y + bh // 2))
            self.screen.blit(rotated_surface, new_rect.topleft)
        else:
            self.screen.blit(final_bottle_surface, (x, current_y))
            
        rect = pygame.Rect(x, y, bw, bh)
        
        txt_vol = self.font_title.render(f"{self.jug_volumes[index]}/{cap}L", True, (255, 225, 100))
        self.screen.blit(txt_vol, txt_vol.get_rect(center=(x + bw // 2, y + bh + 25)))
        return rect

    def draw_game(self):
        self.screen.blit(self.bg_game, (0, 0))
        mx, my = pygame.mouse.get_pos()
        elapsed_time = int(time.time() - self.level_start_time)
        
        num_bottles = len(self.jug_capacities)
        era, title = get_rank_and_era()
        
        txt_level = self.font_title.render(f"LEVEL {USER_PROFILE['level']} - {era}", True, (255, 215, 0))
        level_rect = txt_level.get_rect(center=(WIDTH // 2, 75))
        self.screen.blit(txt_level, level_rect)
        
        txt_goal = self.font_ui.render(f"Goal: Exact {self.target_volume}L in one flask", True, (135, 206, 250))
        txt_stats = self.font_ui.render(f"Moves: {self.moves_count}  |  Time: {elapsed_time}s", True, (240, 240, 240))
        
        self.screen.blit(txt_goal, (45, 85))
        self.screen.blit(txt_stats, (45, 120))
        
        self.rect_back_to_menu = pygame.Rect(WIDTH - 160, 40, 100, 33)
        back_hover = self.rect_back_to_menu.collidepoint((mx, my))
        pygame.draw.rect(self.screen, (55, 20, 75) if back_hover else (30, 15, 40), self.rect_back_to_menu, border_radius=8)
        pygame.draw.rect(self.screen, (255, 215, 0), self.rect_back_to_menu, 2, border_radius=8)
        txt_menu = self.font_btn.render("MENU", True, (255, 255, 255))
        self.screen.blit(txt_menu, txt_menu.get_rect(center=self.rect_back_to_menu.center))
        
        if self.show_hint_text and time.time() < self.hint_text_timer:
            txt_whisper = self.font_oracle_text.render("The Oracle whispers...", True, (245, 240, 250))
            txt_hint_content = self.font_oracle_text.render(self.current_hint_msg, True, (255, 255, 255))
            self.screen.blit(txt_whisper, (WIDTH // 2 - 110, 150))
            self.screen.blit(txt_hint_content, (WIDTH // 2 - 200, 180))
        else:
            self.show_hint_text = False
            
        self.rect_jugs = []
        jug_width = 120
        spacing = 35 if num_bottles > 4 else 85
        total_width = (num_bottles * jug_width) + ((num_bottles - 1) * spacing)
        start_x = (WIDTH - total_width) // 2
        
        for i in range(num_bottles):
            rect = self.draw_jug(i, start_x + i * (jug_width + spacing), HEIGHT // 2 + 50)
            self.rect_jugs.append(rect)
            
        # Pozicioniranje Oracle ikonice
        self.rect_oracle = self.icon_oracle.get_rect(bottomright=(WIDTH - 45, HEIGHT - 45))
        
        # === MISTIČNI, TRANSPARENTNI SJAJ KOJI "DIŠE" ===
        cx, cy = self.rect_oracle.center
        
        # Glatko pulsiranje (od 0.0 do 1.0)
        pulse = (math.sin(time.time() * 3.5) + 1.0) / 2.0
        
        # Dinamički radijus koji se širi i skuplja prateći puls (od 80 do 110 piksela)
        max_radius = int(80 + pulse * 30)
        
        # Kreiramo JEDNU privremenu površinu za čitav sjaj
        glow_surf = pygame.Surface((max_radius * 2, max_radius * 2), pygame.SRCALPHA)
        glow_surf.fill((0, 0, 0, 0))
        surf_center = (max_radius, max_radius)
        
        # Slojevito crtanje sa niskim alfa vrijednostima za prelijep prozirni gradijent
        for radius in range(max_radius, 10, -4):
            # Linearni prelaz, ali je maksimalni alfa samo 35 (nema više "prženja" i bijele boje)
            alpha = int((1.0 - (radius / max_radius)) * 35)
            
            if alpha > 0:
                # Topla, magična ljubičasta (RGB: 160, 50, 230)
                pygame.draw.circle(glow_surf, (160, 50, 230, alpha), surf_center, radius)
        
        # Blitujemo na ekran sa STANDARDNIM stapanjem (uklonjen BLEND_RGBA_ADD)
        # Sjaj je sada savršeno transparentan i propušta detalje drveta u pozadini
        self.screen.blit(glow_surf, (cx - max_radius, cy - max_radius))
        
        # Iscrtavanje same Oracle ikonice preko finog sjaja
        self.screen.blit(self.icon_oracle, self.rect_oracle)
        
        if self.rect_oracle.collidepoint((mx, my)):
            txt_hover = self.font_oracle_text.render("Consult the Oracle", True, (255, 235, 150))
            self.screen.blit(txt_hover, (self.rect_oracle.x - 85, self.rect_oracle.y - 23))

    def draw_congrats_popup(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        popup_rect = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 150, 440, 300)
        pygame.draw.rect(self.screen, (40, 20, 60), popup_rect, border_radius=15)
        pygame.draw.rect(self.screen, (255, 215, 0), popup_rect, 3, border_radius=15)
        
        self.rect_popup_close_x = pygame.Rect(popup_rect.right - 35, popup_rect.top + 10, 25, 25)
        mx, my = pygame.mouse.get_pos()
        x_color = (255, 100, 100) if self.rect_popup_close_x.collidepoint((mx, my)) else (255, 215, 0)
        txt_x = self.font_btn.render("X", True, x_color)
        self.screen.blit(txt_x, txt_x.get_rect(center=self.rect_popup_close_x.center))
        
        txt_congrats = self.font_popup.render("ALCHEMICAL TRIUMPH!", True, (255, 215, 0))
        txt_sub = self.font_ui.render(f"Level completed in {self.moves_count} moves!", True, (255, 255, 255))
        self.screen.blit(txt_congrats, (popup_rect.x + 74, popup_rect.y + 40))
        self.screen.blit(txt_sub, (popup_rect.x + 78, popup_rect.y + 90))
        
        star_y = popup_rect.y + 140
        start_star_x = popup_rect.x + (220 - (self.earned_stars * 55) // 2)
        for i in range(self.earned_stars):
            self.screen.blit(self.img_star_render, (start_star_x + i * 55, star_y))
            
        self.rect_popup_continue = pygame.Rect(WIDTH // 2 - 80, popup_rect.y + 220, 160, 40)
        pygame.draw.rect(self.screen, (100, 30, 120) if self.rect_popup_continue.collidepoint((mx, my)) else (70, 20, 90), self.rect_popup_continue, border_radius=8)
        pygame.draw.rect(self.screen, (255, 255, 255), self.rect_popup_continue, 1, border_radius=8)
        txt_continue = self.font_btn.render("CONTINUE", True, (255, 255, 255))
        self.screen.blit(txt_continue, txt_continue.get_rect(center=self.rect_popup_continue.center))

    def draw_profile_screen(self):
        self.screen.fill((20, 12, 28))
        self.screen.blit(self.bg_profile, (0, 0))
        mx, my = pygame.mouse.get_pos()
        era, title = get_rank_and_era()
        
        pygame.draw.rect(self.screen, (212, 175, 55), (40, 40, WIDTH - 80, HEIGHT - 80), 3, border_radius=16)
        
        self.rect_profile_back = pygame.Rect(60, 60, 130, 42)
        p_back_hov = self.rect_profile_back.collidepoint((mx, my))
        pygame.draw.rect(self.screen, (60, 25, 45) if p_back_hov else (35, 15, 25), self.rect_profile_back, border_radius=8)
        pygame.draw.rect(self.screen, (212, 175, 55), self.rect_profile_back, 1, border_radius=8)
        self.screen.blit(self.font_btn.render("<- BACK", True, WHITE), (85, 71))
        
        txt_header = self.font_title.render("ALCHEMIST PROFILE", True, (212, 175, 55))
        self.screen.blit(txt_header, txt_header.get_rect(center=(WIDTH // 2, 80)))
        
        left_center_x = 260
        pygame.draw.circle(self.screen, (212, 175, 55), (left_center_x, 240), 75, 3)
        current_av = self.avatars[USER_PROFILE["avatar_index"]]
        self.screen.blit(pygame.transform.scale(current_av, (130, 130)), (left_center_x - 65, 175))
        
        self.rect_name_input = pygame.Rect(left_center_x - 150, 340, 300, 45)
        pygame.draw.rect(self.screen, (45, 25, 60) if self.editing_name else (25, 15, 35), self.rect_name_input, border_radius=8)
        pygame.draw.rect(self.screen, (212, 175, 55) if self.editing_name else (100, 80, 120), self.rect_name_input, 2, border_radius=8)
        
        name_text = USER_PROFILE["name"] + ("|" if (time.time() % 1 > 0.5 and self.editing_name) else "")
        txt_name_surf = self.font_ui.render(name_text, True, WHITE)
        self.screen.blit(txt_name_surf, txt_name_surf.get_rect(center=self.rect_name_input.center))
        
        txt_edit_hint = self.font_small.render("(Click box to rename, press Enter to save)", True, (160, 150, 170))
        self.screen.blit(txt_edit_hint, txt_edit_hint.get_rect(center=(left_center_x, 405)))
        
        panel_rect = pygame.Rect(480, 130, 740, 130)
        pygame.draw.rect(self.screen, (32, 20, 42), panel_rect, border_radius=12)
        pygame.draw.rect(self.screen, (70, 50, 90), panel_rect, 1, border_radius=12)
        
        self.screen.blit(self.font_small.render("CURRENT TITLE", True, (170, 150, 190)), (500, 145))
        txt_main_title = self.font_popup.render(title, True, (185, 130, 235))
        self.screen.blit(txt_main_title, (500, 170))
        
        stars_in_era = USER_PROFILE["stars"] % 20
        bar_width = 500
        pygame.draw.rect(self.screen, (15, 10, 20), (500, 215, bar_width, 16), border_radius=8)
        pygame.draw.rect(self.screen, (145, 60, 220), (500, 215, int(bar_width * (stars_in_era / 20.0)), 16), border_radius=8)
        self.screen.blit(self.font_small.render(f"{stars_in_era} / 20 Stars", True, WHITE), (1020, 212))
        
        stats_rect = pygame.Rect(480, 280, 740, 150)
        pygame.draw.rect(self.screen, (32, 20, 42), stats_rect, border_radius=12)
        pygame.draw.rect(self.screen, (70, 50, 90), stats_rect, 1, border_radius=12)
        
        self.screen.blit(self.font_ui.render(f"Total Stars: {USER_PROFILE['stars']}", True, GOLD), (510, 305))
        self.screen.blit(self.font_ui.render(f"Highest Level Reached: Trial {USER_PROFILE['level']}", True, (135, 206, 250)), (510, 345))
        self.screen.blit(self.font_ui.render(f"Puzzles Solved: {USER_PROFILE['puzzles_solved']}  |  Games Played: {USER_PROFILE['games_played']}", True, WHITE), (510, 385))
        
        txt_select_av = self.font_ui.render("CHOOSE YOUR AVATAR ICON", True, GOLD)
        self.screen.blit(txt_select_av, (60, 460))
        
        self.rect_avatar_options = []
        for idx, av_surf in enumerate(self.avatars):
            ax = 60 + idx * 115
            ay = 500
            a_rect = pygame.Rect(ax, ay, 90, 90)
            self.rect_avatar_options.append(a_rect)
            
            if USER_PROFILE["avatar_index"] == idx:
                pygame.draw.circle(self.screen, GOLD, (ax + 45, ay + 45), 48, 3)
            elif a_rect.collidepoint((mx, my)):
                pygame.draw.circle(self.screen, WHITE, (ax + 45, ay + 45), 46, 2)
                
            self.screen.blit(pygame.transform.scale(av_surf, (80, 80)), (ax + 5, ay + 5))
    
    

    def draw_help_screen(self):
        
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.fill((15, 10, 25)) # Duboka, tamna fantasy boja
        self.screen.blit(overlay, (0, 0))
        
        mx, my = pygame.mouse.get_pos()
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        panel_bg_color = (30, 20, 35)      # Unutrašnjost panela
        panel_border_color = (180, 130, 70) # Antikno zlato za spoljni okvir
        
        # Boje za dugmad (Normalno i Hover stanje)
        btn_normal_bg = (45, 25, 50)      # Tamna ljubičasta unutrašnjost
        btn_normal_border = (110, 80, 50) # Prigušeno zlato
        btn_normal_text = (170, 150, 190)  # Sivkasto-ljubičasti tekst
        
        btn_active_bg = (80, 40, 120)      # Jarka ljubičasta za aktivno/hover stanje
        btn_active_border = (239, 196, 64)  # Jarko zlato (GOLD konstanta)
        btn_active_text = (255, 255, 255)  # Bijeli tekst
        
        text_white = (220, 220, 220)       # Glavni tekst
        text_gold = GOLD                   # Naslovi i naglašeni tekst
        text_cyan = (135, 206, 250)         # Primjeri
        text_hint_penalty = (216, 191, 216) # Tekst za penal hintova
        
        # 2. GLAVNI UKRASNI PANEL (Sličan pergamentu/kutiji na slici)
        main_panel_rect = pygame.Rect(40, 40, WIDTH - 80, HEIGHT - 80)
        # Crtamo podlogu panela
        pygame.draw.rect(self.screen, panel_bg_color, main_panel_rect, border_radius=12)
        # Crtamo bogati zlatni okvir
        pygame.draw.rect(self.screen, panel_border_color, main_panel_rect, 4, border_radius=12)
        
        # Unutrašnje sjenčenje za 3D efekat "udubljenja"
        inner_shadow = pygame.Rect(main_panel_rect.x + 4, main_panel_rect.y + 4, main_panel_rect.width - 8, main_panel_rect.height - 8)
        pygame.draw.rect(self.screen, (10, 5, 15), inner_shadow, 2, border_radius=10)
        
        # 3. DUGME ZA ZATVARANJE (X)
        self.rect_help_close = pygame.Rect(WIDTH - 90, 55, 35, 35)
        x_hov = self.rect_help_close.collidepoint((mx, my))
        
        # Crtamo krug oko X
        pygame.draw.circle(self.screen, panel_border_color, self.rect_help_close.center, 18, 2)
        
        txt_x = self.font_popup.render("X", True, (255, 100, 100) if x_hov else panel_border_color)
        txt_x_rect = txt_x.get_rect(center=self.rect_help_close.center)
        self.screen.blit(txt_x, txt_x_rect)
        
        # 4. GLAVNI NASLOV SA UKRASNOM LINIJOM
        txt_title = self.font_title.render("HOW TO PLAY", True, text_gold)
        title_rect = txt_title.get_rect(center=(WIDTH // 2, 75))
        self.screen.blit(txt_title, title_rect)
        
        # Podnaslov ("Three Jugs: Alchemist's Trial")
        txt_subtitle = self.font_ui.render("Three Jugs: Alchemist's Trial", True, text_white)
        subtitle_rect = txt_subtitle.get_rect(center=(WIDTH // 2, 110))
        self.screen.blit(txt_subtitle, subtitle_rect)
        
        # Ukrasna zlatna linija ispod naslova
        pygame.draw.line(self.screen, panel_border_color, (main_panel_rect.x + 50, 130), (main_panel_rect.right - 50, 130), 2)
        pygame.draw.circle(self.screen, panel_border_color, (WIDTH // 2, 130), 4) # Mali krug u sredini
        
        # 5. MENI SA LIJEVE STRANE (TABOVI) - UKLONJEN GAMEPLAY, RASPORED PRILAGOĐEN
        tabs = ["OBJECTIVE", "CONTROLS", "ORACLE HINT", "SCORING", "TIPS"]
        self.rect_help_tabs = {}
        
        tab_start_y = 175
        tab_height = 52
        tab_spacing = 18
        tab_width = 230
        
        # Sigurnosni filter ukoliko je aktivni tab ostao na obrisanom GAMEPLAY-u
        if self.help_tab == "GAMEPLAY":
            self.help_tab = "OBJECTIVE"
        
        for idx, tab in enumerate(tabs):
            ty = tab_start_y + idx * (tab_height + tab_spacing)
            t_rect = pygame.Rect(60, ty, tab_width, tab_height)
            self.rect_help_tabs[tab] = t_rect
            
            is_active = (self.help_tab == tab)
            is_hov = t_rect.collidepoint((mx, my))
            
            # Odabir boja na osnovu stanja (Normalno vs Aktivno/Hover)
            bg_col = btn_active_bg if (is_active or is_hov) else btn_normal_bg
            border_col = btn_active_border if (is_active or is_hov) else btn_normal_border
            text_col = btn_active_text if (is_active or is_hov) else btn_normal_text
            
            # --- CRTANJE UKRAŠENOG DUGMETA NA OSNOVU SLIKE ---
            # 1. Podloga dugmeta
            pygame.draw.rect(self.screen, bg_col, t_rect, border_radius=8)
            # 2. Zlatni okvir sa sjenčenjem (kao na slici)
            pygame.draw.rect(self.screen, border_col, t_rect, 2, border_radius=8)
            # 3. Unutrašnje sjenčenje za "utonuli" izgled
            shadow_rect = pygame.Rect(t_rect.x + 2, t_rect.y + 2, t_rect.width - 4, t_rect.height - 4)
            pygame.draw.rect(self.screen, (10, 5, 15), shadow_rect, 1, border_radius=6)
            
            # 4. Ako je aktivno, dodajemo ljubičasti sjaj unutar okvira
            if is_active:
                glow_rect = pygame.Rect(t_rect.x + 3, t_rect.y + 3, t_rect.width - 6, t_rect.height - 6)
                pygame.draw.rect(self.screen, (150, 80, 200, 100), glow_rect, 3, border_radius=5)
            
            # 5. Tekst na dugmetu
            txt_tab = self.font_btn.render(tab, True, text_col)
            txt_tab_rect = txt_tab.get_rect(center=t_rect.center)
            self.screen.blit(txt_tab, txt_tab_rect)
            
        # 6. GLAVNI PANEL SA SADRŽAJEM (Udesno od menija)
        content_rect = pygame.Rect(320, 160, WIDTH - 380, HEIGHT - 220)
        # Crtamo podlogu panela sa sadržajem
        pygame.draw.rect(self.screen, (32, 22, 42), content_rect, border_radius=10)
        # Crtamo bogati okvir
        pygame.draw.rect(self.screen, panel_border_color, content_rect, 2, border_radius=10)
        
        # --- MAPIRANJE TABOVA SA ODGOVARAJUĆIM SLIKAMA ---
        image_mapping = {
            "OBJECTIVE": "prvaa.jpg",
            "CONTROLS": "drugaa.jpg",
            "ORACLE HINT": "trecaa.jpg",
            "SCORING": "cetvrtaa.jpg",
            "TIPS": "petaaa.jpg"
        }
        
        current_img_name = image_mapping.get(self.help_tab, "prvaa.jpg")
        img_path = os.path.join(base_dir, "assets", current_img_name)
        
        # Dinamičko učitavanje, skaliranje i blitovanje slike tačno unutar uokvirenog desnog polja
        if os.path.exists(img_path):
            try:
                raw_img = pygame.image.load(img_path).convert_alpha()
                # Dimenzije unutrašnjeg uokvirenog polja sa tačno 5px odmaka sa svake strane da ne pređe preko zlatnog okvira
                target_w = content_rect.width - 10
                target_h = content_rect.height - 10
                scaled_img = pygame.transform.smoothscale(raw_img, (target_w, target_h))
                
                # Crtanje slike tačno na poziciju unutrašnjeg polja
                self.screen.blit(scaled_img, (content_rect.x + 5, content_rect.y + 5))
            except Exception:
                # Sigurnosni fallback tekst ako se desi problem tokom samog renderovanja slike
                txt_err = self.font_ui.render("Error loading image content.", True, (255, 100, 100))
                self.screen.blit(txt_err, txt_err.get_rect(center=content_rect.center))
        else:
            # Fallback tekst ukoliko fajl ne postoji u folderu
            txt_missing = self.font_ui.render(f"IMAGE NOT FOUND: {current_img_name}", True, text_gold)
            self.screen.blit(txt_missing, txt_missing.get_rect(center=content_rect.center))
    
    def handle_jug_pouring(self, from_idx, to_idx):
        if from_idx == to_idx or self.is_animating:
            return
        
        space = self.jug_capacities[to_idx] - self.jug_volumes[to_idx]
        amount = min(self.jug_volumes[from_idx], space)
        
        if amount > 0:
            self.is_animating = True
            if self.music_on:
                self.snd_pour.play(-1) # <-- Pušta zvuk sipanja tečnosti

            self.is_animating = True
            self.anim_from = from_idx
            self.anim_to = to_idx
            self.anim_amount = float(amount)
            self.anim_current = 0.0
            
            self.jug_volumes[from_idx] -= amount
            self.jug_volumes[to_idx] += amount
            self.moves_count += 1

    def run(self):
        while True:
            self.update_animations()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                # Unos teksta za ime unutar profila
                if self.state == "PROFILE" and self.editing_name and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.editing_name = False
                    elif event.key == pygame.K_BACKSPACE:
                        USER_PROFILE["name"] = USER_PROFILE["name"][:-1]
                    else:
                        if len(USER_PROFILE["name"]) < 18 and event.unicode.isalnum() or event.unicode in " _-":
                            USER_PROFILE["name"] += event.unicode
                
                # Prebacivanje u Full Screen i nazad pritiskom na taster F
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.is_fullscreen = not self.is_fullscreen
                        if self.is_fullscreen:
                            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
                        else:
                            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = pygame.mouse.get_pos()
                    if self.music_on:
                        self.snd_click.play() # <-- Pušta zvuk klika na bilo koji lijevi klik
                    
                    if self.state == "MENU":
                        if self.rect_play.collidepoint(pos):
                            self.state = "GAME"
                            USER_PROFILE["games_played"] += 1
                            self.init_game_level()
                        elif self.rect_profile.collidepoint(pos):
                            self.state = "PROFILE"
                        elif self.rect_exit.collidepoint(pos):
                            pygame.quit()
                            sys.exit()
                        elif self.rect_sound.collidepoint(pos):
                            self.music_on = not self.music_on
                            if self.music_on:
                                pygame.mixer.music.play(-1)
                            else:
                                pygame.mixer.music.stop()
                        elif self.rect_help.collidepoint(pos):
                            self.state = "HELP"
                            self.help_tab = "OBJECTIVE"
                            
                    elif self.state == "GAME" and not self.is_animating:
                        if self.rect_back_to_menu.collidepoint(pos):
                            self.state = "MENU"
                        elif self.rect_oracle.collidepoint(pos):
                            self.hint_clicks += 1
                            self.current_hint_msg = get_oracle_hint(self.jug_volumes, self.jug_capacities, self.target_volume)
                            self.show_hint_text = True
                            self.hint_text_timer = time.time() + 4.5
                        else:
                            for idx, rect in enumerate(self.rect_jugs):
                                if rect.collidepoint(pos):
                                    if self.selected_jug is None:
                                        if self.jug_volumes[idx] > 0:
                                            self.selected_jug = idx
                                    else:
                                        self.handle_jug_pouring(self.selected_jug, idx)
                                        self.selected_jug = None
                                        
                    elif self.state == "LEVEL_COMPLETED":
                        if self.rect_popup_continue.collidepoint(pos):
                            USER_PROFILE["level"] += 1
                            self.init_game_level()
                            self.state = "GAME"
                        elif self.rect_popup_close_x.collidepoint(pos):
                            self.state = "GAME"
                            
                    elif self.state == "PROFILE":
                        if self.rect_profile_back.collidepoint(pos):
                            self.editing_name = False
                            self.state = "MENU"
                        elif self.rect_name_input.collidepoint(pos):
                            self.editing_name = True
                        else:
                            self.editing_name = False
                            
                        for idx, a_rect in enumerate(self.rect_avatar_options):
                            if a_rect.collidepoint(pos):
                                USER_PROFILE["avatar_index"] = idx
                                
                    elif self.state == "HELP":
                        if self.rect_help_close.collidepoint(pos):
                            self.state = "MENU"
                        for tab_name, t_rect in self.rect_help_tabs.items():
                            if t_rect.collidepoint(pos):
                                self.help_tab = tab_name
            
            if self.state == "MENU":
                self.draw_menu()
            elif self.state in ["GAME", "LEVEL_COMPLETED"]:
                self.draw_game()
                if self.state == "LEVEL_COMPLETED":
                    self.draw_congrats_popup()
            elif self.state == "PROFILE":
                self.draw_profile_screen()
            elif self.state == "HELP":
                self.draw_help_screen()
                
            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()