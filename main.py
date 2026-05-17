import sys
import pygame
import os
import random

from settings import *
from map_manager import MapManager
from entities import Pacman, Ghost
from sound_manager import SoundManager
from sprite_manager import SpriteManager
from translations import TEXTS

#constante pentru starile jocului
STATE_MENU = "MENU"
STATE_SETTINGS = "SETTINGS"
STATE_RULES = "RULES"
STATE_PLAYING = "PLAYING" 

#afisez cate vieti are pacman
def draw_hearts(surface, heart_count, anim_state=None, animating_idx=None):
    start_x = WIDTH - 3 * (TILE_SIZE + 5) - 10
    start_y = 10
    for i in range(3):
        x = start_x + i * (TILE_SIZE + 5)
        img = SpriteManager.heart_empty
        #determin daca inima trebuie sa fie plina sau goala
        if i >= 3 - heart_count:
            img = SpriteManager.heart_full
        
        #gestionarea starii animatiei pentru inima care se schimba
        if anim_state and i == animating_idx:
            if anim_state == 'full': img = SpriteManager.heart_full
            elif anim_state == 'half': img = SpriteManager.heart_half
            elif anim_state == 'empty': img = SpriteManager.heart_empty
            
        if img:
            surface.blit(img, (x, start_y))

def main():
    pygame.init()
    SoundManager.init()

    #incarcare font
    font_path = os.path.join(os.path.dirname(__file__), 'assets', 'letters.ttf')
    try:
        ui_font = pygame.font.Font(font_path, 20)
        rules_font = pygame.font.Font(font_path, 16)
        large_font = pygame.font.Font(font_path, 36)
        title_font = pygame.font.Font(font_path, 60)
    except Exception as e:
        print(f"Eroare incarcare font: {e}")
        ui_font = pygame.font.SysFont('Arial', 24, bold=True)
        rules_font = pygame.font.SysFont('Arial', 18, bold=True)
        large_font = pygame.font.SysFont('Arial', 40, bold=True)
        title_font = pygame.font.SysFont('Arial', 64, bold=True)
    
    #setari fereastra
    HUD_HEIGHT = 44
    screen = pygame.display.set_mode((WIDTH, HEIGHT + HUD_HEIGHT))
    game_surface = screen.subsurface((0, HUD_HEIGHT, WIDTH, HEIGHT))
    
    SpriteManager.init()
    pygame.display.set_caption("PACMAN")
    clock = pygame.time.Clock()

    #variabile de stare ale jocului
    current_state = STATE_MENU
    game_in_progress = False
    selected_difficulty = 'MEDIUM'
    sound_level_idx = 1
    SoundManager.set_volume_level(sound_level_idx)
    SoundManager.play_background()

    selected_language = 'EN' 
    menu_options = ["MENU_START", "MENU_SETTINGS", "MENU_RULES", "MENU_QUIT"]
    menu_idx = 0

    settings_options = ["SETTINGS_LEVEL", "SETTINGS_SOUND", "SETTINGS_LANGUAGE", "SETTINGS_BACK"]
    settings_idx = 0
    
    diff_options = ["EASY", "MEDIUM", "HARD"]
    
    #variabile pentru confirmarea restartului la schimbarea dificultatii
    confirm_restart = False
    confirm_idx = 1 #default pe nu
    initial_difficulty = 'MEDIUM'
    
    #initializare manager harta
    map_manager = MapManager(os.path.join(os.path.dirname(__file__), 'map.csv'))

    def draw_background(surface):
        #deseneaz fundalul cu efectul de flash pentru power mode
        if SpriteManager.map_image:
            if power_mode and (pygame.time.get_ticks() // 150) % 2 == 0 and SpriteManager.map_image_flash:
                surface.blit(SpriteManager.map_image_flash, (0, 0))
            else:
                surface.blit(SpriteManager.map_image, (0, 0))
        else:
            surface.fill((0, 0, 0))

    def reset_level(full_restart=False):
        #reseteaz pozitiile entitatilor si starea nivelului
        nonlocal pacman, ghosts, score, heart, power_mode, power_timer
        
        map_manager.load_map(selected_difficulty)
        
        diff = DIFFICULTY_LEVELS[selected_difficulty]
        p_speed = diff['pacman_speed']
        g_speed = diff['ghost_speed']
        c_radius = diff['chase_radius']
        
        #spawn pacman si fantome
        pr, pc = map_manager.pacman_spawn if map_manager.pacman_spawn else (25, 14)
        pacman = Pacman(pr, pc, speed=p_speed) 
        
        ghost_colors = ['red', 'pink', 'cyan', 'orange']
        ghosts = []
        for i, color in enumerate(ghost_colors):
            if i < len(map_manager.ghost_spawns):
                gr, gc = map_manager.ghost_spawns[i]
                ghosts.append(Ghost(gr, gc, color, speed=g_speed, chase_radius=c_radius))
            else:
                ghosts.append(Ghost(12 + i, 15, color, speed=g_speed, chase_radius=c_radius))
        
        if full_restart:
            score = 0
            heart = 3
            
        power_mode = False
        power_timer = 0
        SoundManager.play_background()

    #variabile de gameplay
    score = 0
    heart = 3
    pacman = None
    ghosts = []
    power_mode = False
    power_timer = 0

    def draw_text_centered(text, font, color, y_offset):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(WIDTH // 2, (HEIGHT + HUD_HEIGHT) // 2 + y_offset))
        screen.blit(surf, rect)

    running = True
    while running:
        clock.tick(FPS)
        
        #MENIU PRINCIPAL 
        if current_state == STATE_MENU:
            screen.fill((0, 0, 0))
            draw_text_centered("PACMAN", title_font, (255, 255, 0), -150)
            
            #ajustez optiunile meniului daca jocul e in desfasurare
            if game_in_progress:
                menu_options = ["MENU_CONTINUE", "MENU_RESTART", "MENU_SETTINGS", "MENU_RULES", "MENU_QUIT"]
            else:
                menu_options = ["MENU_START", "MENU_SETTINGS", "MENU_RULES", "MENU_QUIT"]

            if menu_idx >= len(menu_options): menu_idx = 0
            
            for i, option_key in enumerate(menu_options):
                color = (255, 255, 255) if i == menu_idx else (100, 100, 100)
                text = TEXTS[selected_language].get(option_key, option_key)
                draw_text_centered(text, large_font, color, -20 + i * 50)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        menu_idx = (menu_idx - 1) % len(menu_options)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        menu_idx = (menu_idx + 1) % len(menu_options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        sel_opt = menu_options[menu_idx]
                        if sel_opt in ["MENU_START", "MENU_RESTART"]:
                            reset_level(full_restart=True)
                            game_in_progress = True
                            current_state = STATE_PLAYING
                        elif sel_opt == "MENU_CONTINUE":
                            current_state = STATE_PLAYING
                        elif sel_opt == "MENU_SETTINGS":
                            initial_difficulty = selected_difficulty
                            current_state = STATE_SETTINGS
                        elif sel_opt == "MENU_RULES":
                            current_state = STATE_RULES
                        elif sel_opt == "MENU_QUIT":
                            running = False

        #SETARI
        elif current_state == STATE_SETTINGS:
            screen.fill((0, 0, 0))
            lang_data = TEXTS[selected_language]
            draw_text_centered(lang_data['SETTINGS_TITLE'], large_font, (255, 255, 0), -150)
            
            for i, option_key in enumerate(settings_options):
                color = (255, 255, 255) if i == settings_idx else (100, 100, 100)
                text = lang_data.get(option_key, option_key)
                if option_key == "SETTINGS_LEVEL": text = f"{text}: < {selected_difficulty} >"
                elif option_key == "SETTINGS_SOUND": text = f"{text}: < {sound_level_idx} >"
                elif option_key == "SETTINGS_LANGUAGE": text = f"{text}: < {selected_language} >"
                draw_text_centered(text, large_font, color, -20 + i * 50)
            
            #afisare dialog de confirmare restart daca se schimba dificultatea
            if confirm_restart:
                pygame.draw.rect(screen, (0, 0, 0), (WIDTH//2 - 250, (HEIGHT+HUD_HEIGHT)//2 - 100, 500, 200))
                pygame.draw.rect(screen, (255, 255, 0), (WIDTH//2 - 250, (HEIGHT+HUD_HEIGHT)//2 - 100, 500, 200), 2)
                draw_text_centered(lang_data['CONFIRM_TITLE1'], rules_font, (255, 255, 255), -70)
                draw_text_centered(lang_data['CONFIRM_TITLE2'], rules_font, (255, 255, 255), -45)
                draw_text_centered(lang_data['CONFIRM_QUESTION'], rules_font, (255, 255, 255), -20)
                
                da_color = (255, 255, 0) if confirm_idx == 0 else (100, 100, 100)
                nu_color = (255, 255, 0) if confirm_idx == 1 else (100, 100, 100)
                da_surf = large_font.render(lang_data['CONFIRM_YES'], True, da_color)
                nu_surf = large_font.render(lang_data['CONFIRM_NO'], True, nu_color)
                screen.blit(da_surf, (WIDTH//2 - 160, (HEIGHT+HUD_HEIGHT)//2 + 20))
                screen.blit(nu_surf, (WIDTH//2 + 80, (HEIGHT+HUD_HEIGHT)//2 + 20))
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN:
                    if confirm_restart:
                        if event.key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN]: confirm_idx = (confirm_idx + 1) % 2
                        elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                            if confirm_idx == 0: #DA
                                reset_level(full_restart=True)
                                game_in_progress = True
                                current_state = STATE_PLAYING
                            else: #NU : revin la dificultatea initiala si ies din setari
                                selected_difficulty = initial_difficulty
                                current_state = STATE_MENU
                            confirm_restart = False
                        elif event.key == pygame.K_ESCAPE: confirm_restart = False
                        continue

                    if event.key == pygame.K_UP: settings_idx = (settings_idx - 1) % len(settings_options)
                    elif event.key == pygame.K_DOWN: settings_idx = (settings_idx + 1) % len(settings_options)
                    elif event.key == pygame.K_LEFT:
                        if settings_options[settings_idx] == "SETTINGS_LEVEL":
                            idx = diff_options.index(selected_difficulty)
                            selected_difficulty = diff_options[(idx - 1) % len(diff_options)]
                        elif settings_options[settings_idx] == "SETTINGS_SOUND":
                            sound_level_idx = (sound_level_idx - 1) % len(SOUND_LEVELS)
                            SoundManager.set_volume_level(sound_level_idx)
                        elif settings_options[settings_idx] == "SETTINGS_LANGUAGE":
                            selected_language = 'EN' if selected_language == 'RO' else 'RO'
                    elif event.key == pygame.K_RIGHT:
                        if settings_options[settings_idx] == "SETTINGS_LEVEL":
                            idx = diff_options.index(selected_difficulty)
                            selected_difficulty = diff_options[(idx + 1) % len(diff_options)]
                        elif settings_options[settings_idx] == "SETTINGS_SOUND":
                            sound_level_idx = (sound_level_idx + 1) % len(SOUND_LEVELS)
                            SoundManager.set_volume_level(sound_level_idx)
                        elif settings_options[settings_idx] == "SETTINGS_LANGUAGE":
                            selected_language = 'EN' if selected_language == 'RO' else 'RO'
                    elif event.key in [pygame.K_RETURN, pygame.K_ESCAPE]:
                        if settings_options[settings_idx] == "SETTINGS_BACK" or event.key == pygame.K_ESCAPE:
                            #verific daca s-a schimbat dificultatea in timpul jocului
                            if game_in_progress and selected_difficulty != initial_difficulty:
                                confirm_restart = True
                                confirm_idx = 1
                            else: current_state = STATE_MENU

        #REGULI
        elif current_state == STATE_RULES:
            screen.fill((0, 0, 0))
            lang_data = TEXTS[selected_language]
            draw_text_centered(lang_data['RULES_TITLE'], large_font, (255, 255, 0), -150)
            rules_text = [lang_data[f'RULES_LINE{i}'] for i in range(1, 7)] + ["", lang_data['RULES_CONTROLS'], lang_data['RULES_MOVE'], lang_data['RULES_MENU']]
            for i, line in enumerate(rules_text): draw_text_centered(line, rules_font, (255, 255, 255), -80 + i * 22)
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key in [pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE]:
                    current_state = STATE_MENU

        #GAMEPLAY
        elif current_state == STATE_PLAYING:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        current_state = STATE_MENU
                        SoundManager.play_background()
                    #controale pacman
                    if event.key in [pygame.K_a, pygame.K_LEFT]: pacman.set_direction((0, -1))
                    elif event.key in [pygame.K_w, pygame.K_UP]: pacman.set_direction((-1, 0))
                    elif event.key in [pygame.K_d, pygame.K_RIGHT]: pacman.set_direction((0, 1))
                    elif event.key in [pygame.K_s, pygame.K_DOWN]: pacman.set_direction((1, 0))

            # update logica entitati
            pacman.update(map_manager)
            
            #gestionare expirare super-putere
            p_dur = DIFFICULTY_LEVELS[selected_difficulty].get('power_duration', 0)
            if power_mode and pygame.time.get_ticks() - power_timer > p_dur:
                power_mode = False

            #detectare colectare puncte
            eat_result = map_manager.try_eat_food(pacman.r, pacman.c)
            if eat_result == "dot":
                score += 1
                SoundManager.play_eat()
            elif eat_result == "fruit":
                score += 50
                SoundManager.play_eat()
                power_mode = True
                power_timer = pygame.time.get_ticks()
                
            if eat_result is not None:
                #verificare castig nivel
                if map_manager.get_remaining_food() <= 0:
                    SoundManager.play_levelup()
                    #animatie level up
                    if SpriteManager.circle_sprites:
                        for frame in SpriteManager.circle_sprites:
                            screen.fill((0, 0, 0)); draw_background(game_surface); map_manager.draw(game_surface)
                            for g in ghosts: g.draw(game_surface, power_mode)
                            pacman.draw(game_surface)
                            game_surface.blit(frame, (pacman.x - 6, pacman.y - 6))
                            pygame.display.flip(); pygame.time.wait(150)
                    #crestere viata la final de nivel
                    if heart < 3: heart += 1
                    reset_level()

            #detectare coliziuni cu fantome
            for ghost in ghosts:
                if ghost.is_dead: continue
                ghost.update(map_manager, pacman.r, pacman.c, power_mode, ghosts)
                
                ghost_rect = pygame.Rect(ghost.x, ghost.y, TILE_SIZE, TILE_SIZE)
                pacman_rect = pygame.Rect(pacman.x, pacman.y, TILE_SIZE, TILE_SIZE)
                
                if ghost_rect.colliderect(pacman_rect):
                    if power_mode:
                        #fantoma este mancata
                        ghost.is_dead = True; 
                        score += 200; 
                        SoundManager.play_ghost_death()
                        if SpriteManager.plasm_sprites:
                            for frame in SpriteManager.plasm_sprites:
                                screen.fill((0, 0, 0)); draw_background(game_surface); map_manager.draw(game_surface)
                                pacman.draw(game_surface); game_surface.blit(frame, (ghost.x, ghost.y))
                                pygame.display.flip(); pygame.time.wait(100)
                    else:
                        #pacman este omorat
                        SoundManager.play_death()
                        #determin indexul inimii care se pierde
                        #inimile sunt afisate: 0=stanga, 1=mijloc, 2=dreapta
                        #heart e numarul curent de vieti inainte de moarte
                        losing_heart_idx = 3 - heart  #indexul inimii care se pierde

                        die_frames = SpriteManager.pacman_die_sprites
                        total_die = len(die_frames) if die_frames else 1

                        #impart animatia in 3 parti: full, half, empty
                        third = max(1, total_die // 3)

                        def draw_death_frame(die_frame, heart_anim_state):
                            screen.fill((0, 0, 0))
                            draw_background(game_surface)
                            map_manager.draw(game_surface)
                            for g in ghosts: g.draw(game_surface, power_mode)
                            if die_frame:
                                game_surface.blit(die_frame, (pacman.x, pacman.y))
                            
                            #afisez scor
                            lang_data = TEXTS[selected_language]
                            screen.blit(ui_font.render(f"{lang_data['HUD_SCORE']}: {score}", True, (255, 255, 255)), (10, 10))
                            
                            #afisez vieti
                            draw_hearts(screen, heart, anim_state=heart_anim_state, animating_idx=losing_heart_idx)
                            pygame.display.flip()

                        if die_frames:
                            for fi, frame in enumerate(die_frames):
                                if fi < third:
                                    heart_anim = 'full'
                                elif fi < third * 2:
                                    heart_anim = 'half'
                                else:
                                    heart_anim = 'empty'
                                draw_death_frame(frame, heart_anim)
                                pygame.time.wait(100)
                        else:
                            for heart_anim in ['full', 'half', 'empty']:
                                draw_death_frame(None, heart_anim)
                                pygame.time.wait(400)

                        heart -= 1
                        if heart <= 0:
                            #GAME OVER
                            SoundManager.play_gameover()
                            
                            #durata pentru a zgudui ecranul in cazul in care nu se incarca sunetul
                            duration_ms = 2000
                            if SoundManager.gameover_sound:
                                duration_ms = int(SoundManager.gameover_sound.get_length() * 1000)
                            
                            start_shake = pygame.time.get_ticks()
                            #salvez o copie a ecranului pentru a o folosi la zguduire
                            screen_copy = screen.copy()
                            
                            while pygame.time.get_ticks() - start_shake < duration_ms:
                                ox = random.choice([-10, 10])
                                screen.fill((0, 0, 0))
                                screen.blit(screen_copy, (ox, 0)) #desenez copia mutata cu ox pixeli
                                pygame.display.flip()
                                pygame.time.wait(30)
                                #spun sistemului de operare ca programul inca ruleaza
                                pygame.event.pump()
                            
                            msg = TEXTS[selected_language]['GAME_OVER_SHAKE']
                            draw_text_centered(msg, title_font, (255, 0, 0), 0)
                            pygame.display.flip()
                            pygame.time.wait(2000)
                            
                            #intru inapoi in meniu
                            current_state = STATE_MENU
                            game_in_progress = False
                            SoundManager.play_background()
                        else: reset_level()
                        break


            #randare finala cadru gameplay
            screen.fill((0, 0, 0)); draw_background(game_surface); map_manager.draw(game_surface)
            pacman.draw(game_surface); [g.draw(game_surface, power_mode) for g in ghosts]
            lang_data = TEXTS[selected_language]
            hud_text = f"{lang_data['HUD_SCORE']}: {score}"
            if power_mode:
                rem = max(0, p_dur - (pygame.time.get_ticks() - power_timer)) // 1000 + 1
                hud_text += f"  {lang_data['HUD_POWER']}: {rem}s"
            screen.blit(ui_font.render(hud_text, True, (255, 255, 255)), (10, 10))
            draw_hearts(screen, heart)

        pygame.display.flip()

    pygame.quit(); sys.exit()

if __name__ == "__main__": main()
