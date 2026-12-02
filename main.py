import pygame
import json
import os
import random
import time

random.seed(time.time())


pygame.init()

#saves game to gamesave.json by calling function and using parameter game_state
def game_save(data, filename="gamesave.json"):
    with open(filename, 'w') as file:
        json.dump(data, file, indent=4)
# same as above but for loading
def game_load(filename="gamesave.json"):
    if os.path.exists(filename):
        with open(filename) as file:
            return json.load(file)
    else: 
        return {
            "boss_armor_difficulty" : 1,
            "boss_heal_difficlty" : 1,
            "boss_weapon_difficulty" : 1,
            "player_armor_level" : 1,
            "player_heal_level" : 1,
            "player_weapon_level" : 1,
            "money" : 100,
            "level" : 1,
            "first_time" : True
            }

game_state = game_load()

first_time = game_state["first_time"]
level = game_state["level"]
money = game_state["money"]
player_armor_level = game_state["player_armor_level"]
player_heal_level = game_state["player_heal_level"]
player_weapon_level = game_state["player_weapon_level"]

window = pygame.display.set_mode([800,600])
pygame.display.set_caption("RPG")
white = (255,255,255)
black = (0,0,0)
light_grey = (97,95,95)
border_thickness = 5
start_title_font = pygame.font.Font("Minecraft.ttf",100)
start_choice_font = pygame.font.Font("Minecraft.ttf", 50)
menu_title_font = pygame.font.Font("Minecraft.ttf", 80)
menu_subtitle_font = pygame.font.Font("Minecraft.ttf",30)
menu_choice_font = pygame.font.Font("Minecraft.ttf", 40)
exit_choice_font = pygame.font.Font("Minecraft.ttf",20)

#player image definition
player_image = pygame.image.load('player.png').convert_alpha()

#shield image definition
shield_image = pygame.image.load('shield.png').convert_alpha()

#healing image definition
healing_image = pygame.image.load('healing.png').convert_alpha()

#weapon image definition
weapon_image = pygame.image.load('weapon.png').convert_alpha()


def battle_frame(isArcade):
    global level, money

    player_max_armor = 75 + (player_armor_level * 25)
    player_heal = 25 * player_heal_level
    player_weapon = 25 * player_weapon_level
    player_max_stamina = 100
    enemy_max_stamina = 100

    # Initialize persistent stats
    player_armor = player_max_armor
    player_stamina = player_max_stamina
    enemy_armor = 100 if isArcade else 75 + (level * 25)
    enemy_max_armor = enemy_armor
    enemy_stamina = enemy_max_stamina
    enemy_heal = 25 if isArcade else 25 * level
    enemy_weapon = 25 if isArcade else 25 * level

    # Load enemy image and name
    if isArcade:
        enemy_image = pygame.image.load(random.choice([
            'arena_enemy1.png', 'arena_enemy2.png', 'arena_enemy3.png',
            'arena_enemy4.png', 'arena_enemy5.png'
        ])).convert_alpha()
        with open('arenaNames.txt') as f:
            enemy_name = random.choice([line.strip() for line in f])
    else:
        boss_names = [
        "Mad Man", "Lovey Dovey", "Ninja", "Physic Psycho", "Fireman",
        "The Scientist", "Lax", "Chill Guy", "Surfer Bro", "Money Man"
        ]
        boss_images = [
        'boss1.png', 'boss2.png', 'boss3.png', 'boss4.png', 'boss5.png',
        'boss6.png', 'boss7.png', 'boss8.png', 'boss9.png', 'boss10.png'
        ]

        # Clamp level to valid range
        boss_index = min(level - 1, 9)
        enemy_name = boss_names[boss_index]
        enemy_image = pygame.image.load(boss_images[boss_index]).convert_alpha()


    # UI text
    intro_text = menu_subtitle_font.render(f"Let's fight, {enemy_name}!", True, white)
    intro_text_start_time = pygame.time.get_ticks()
    choice1_text = menu_subtitle_font.render("1. Attack", True, white)
    choice2_text = menu_subtitle_font.render("2. Attempt Dodge", True, white)
    choice3_text = menu_subtitle_font.render("3. Heal", True, white)
    choice4_text = menu_subtitle_font.render("4. Recharge Stamina", True, white)

    # Turn state
    turn_phase = "intro"
    phase_start_time = pygame.time.get_ticks()
    choice = 0
    

    player_alive = True
    enemy_alive = True
    player_dodged = False
    attack_choice_message = None
    dodge_choice_message = None
    heal_choice_message = None
    recharge_choice_message = None
    attack_error_message = None
    dodge_error_message = None
    heal_error_message = None
    recharge_error_message = None
    enemy_action_message = None
    victory_message = None
    defeat_message = None
    attack_error_message = None
    dodge_error_message = None
    heal_error_message = None
    recharge_error_message = None


    def enemy_turn():
        nonlocal enemy_stamina, player_armor, enemy_armor, enemy_action_message, player_alive
        action = random.choice(['attack', 'heal', 'recharge'])
        if action == 'attack' and enemy_stamina >= 20:
            if player_dodged:
                enemy_action_message = menu_subtitle_font.render("Enemy attacks, but you dodged!", True, white)
            else:
                player_armor = max(0, player_armor - enemy_weapon)
                enemy_action_message = menu_subtitle_font.render("Enemy attacks you!", True, white)
            enemy_stamina -= 20
            if player_armor <= 0:
                player_alive = False
        elif action == 'heal' and enemy_armor < enemy_max_armor:
            heal_amt = min(enemy_heal, enemy_max_armor - enemy_armor)
            enemy_armor += heal_amt
            enemy_action_message = menu_subtitle_font.render("Enemy heals itself!", True, white)
        elif action == 'recharge' and enemy_stamina < enemy_max_stamina:
            enemy_stamina = min(enemy_max_stamina, enemy_stamina + 30)
            enemy_action_message = menu_subtitle_font.render("Enemy recharges stamina!", True, white)
        else:
            enemy_action_message = menu_subtitle_font.render("Enemy hesitates...", True, white)

    running = True
    while running:
        window.fill(black)

        # Phase transitions
        current_time = pygame.time.get_ticks()

        # Info box
        info_box = pygame.draw.rect(window, black, (20, 400, 760, 180), 0)
        pygame.draw.rect(window, white, (10, 390, 780, 200), 3)
        
        if turn_phase == "intro":
            if current_time - intro_text_start_time < 1000:
                window.blit(intro_text, (275, 475))
            else:
                turn_phase = "waiting_for_input"

        if turn_phase == "error" and current_time - phase_start_time > 2000:
            turn_phase = "waiting_for_input"


        if turn_phase == "player" and current_time - phase_start_time > 3000:
            if not enemy_alive:
        # Enemy defeated — go straight to result
                if isArcade:
                    money += 50
                    victory_message = menu_subtitle_font.render("Victory! +50 coins", True, white)
                else:
                    money += 100
                    level += 1
                    victory_message = menu_subtitle_font.render("Boss defeated! +100 coins, Level up!", True, white)
                phase_start_time = current_time
                turn_phase = "result"

            elif enemy_alive and player_alive:
                # Continue to enemy turn
                enemy_turn()
                phase_start_time = current_time
                turn_phase = "enemy"

        elif turn_phase == "enemy" and current_time - phase_start_time > 2000:
            if not player_alive:
                defeat_message = menu_subtitle_font.render("You were defeated... No rewards earned.", True, white)
                phase_start_time = current_time
                turn_phase = "result"

            elif not enemy_alive:
                if isArcade:
                    money += 50
                    victory_message = menu_subtitle_font.render("Victory! +50 coins", True, white)
                else:
                    money += 100
                    level += 1
                    victory_message = menu_subtitle_font.render("Boss defeated! +100 coins, Level up!", True, white)
                phase_start_time = current_time
                turn_phase = "result"

            else:
                # No one defeated — continue battle
                turn_phase = "waiting_for_input"

            player_dodged = False

        elif turn_phase == "result" and current_time - phase_start_time > 3000:
            choice = 0
            main_menu()
            return

        # Draw player and enemy stats
        player_armor_text = exit_choice_font.render(f"Health: {player_armor}/{player_max_armor}", True, white)
        player_stamina_text = exit_choice_font.render(f"Stamina: {player_stamina}/{player_max_stamina}", True, white)
        enemy_armor_text = exit_choice_font.render(f"Health: {enemy_armor}/{enemy_max_armor}", True, white)
        enemy_stamina_text = exit_choice_font.render(f"Stamina: {enemy_stamina}/{enemy_max_stamina}", True, white)

        window.blit(player_image, (100, 190))
        window.blit(player_armor_text, (130, 125))
        window.blit(player_stamina_text, (120, 155))
        if isArcade:
            window.blit(enemy_image, (500, 140))
            window.blit(enemy_armor_text, (540, 70))
            window.blit(enemy_stamina_text, (530, 100))
        else:
            window.blit(enemy_image, (450, 70))
            window.blit(enemy_armor_text, (550, 15))
            window.blit(enemy_stamina_text, (540, 45))


        if turn_phase == "waiting_for_input":
            window.blit(choice1_text, (200, 425))
            window.blit(choice2_text, (125, 500))
            window.blit(choice3_text, (500, 425))
            window.blit(choice4_text, (425, 500))

        elif turn_phase == "error":
            if choice == 1:
                window.blit(attack_error_message, (100, 475))
            elif choice == 2:
                window.blit(dodge_error_message, (100, 475))
            elif choice == 3:
                window.blit(heal_error_message, (100, 475))
            elif choice == 4:
                window.blit(recharge_error_message, (100, 475))

        
        elif turn_phase == "player":
            if choice == 1:
                window.blit(attack_choice_message, (250, 450))
            elif choice == 2:
                window.blit(dodge_choice_message, (250, 450))
            elif choice == 3:
                window.blit(heal_choice_message, (250, 450))
            elif choice == 4:
                window.blit(recharge_choice_message, (200, 450))

        elif turn_phase == "enemy":
            if enemy_action_message:
                window.blit(enemy_action_message, (250, 450))

        elif turn_phase == "result":
            if not player_alive and defeat_message:
                window.blit(defeat_message, (175, 450))
            elif not enemy_alive and victory_message:
                window.blit(victory_message, (225, 450))

        # Handle input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and player_alive and enemy_alive and turn_phase == "waiting_for_input":
                if event.key == pygame.K_1:
                    if player_stamina >= 20:
                        player_stamina -= 20
                        enemy_armor = max(0, enemy_armor - player_weapon)
                        choice = 1
                        attack_choice_message = menu_subtitle_font.render("You decided to attack...", True, white)
                        phase_start_time = pygame.time.get_ticks()
                        turn_phase = "player"
                        if enemy_armor == 0:
                            enemy_alive = False
                    else:
                        choice = 1
                        attack_error_message = menu_subtitle_font.render("Not enough stamina to attack!", True, white)
                        turn_phase = "error"
                        phase_start_time = pygame.time.get_ticks()
                elif event.key == pygame.K_2:
                    if player_stamina >= 10:
                        player_stamina -= 10
                        choice = 2
                        dodge_choice_message = menu_subtitle_font.render("You decided to dodge...", True, white)
                        player_dodged = True
                        phase_start_time = pygame.time.get_ticks()
                        turn_phase = "player"

                    else:
                        choice = 2
                        dodge_error_message = menu_subtitle_font.render("Not enough stamina to dodge!", True, white)
                        turn_phase = "error"
                        phase_start_time = pygame.time.get_ticks()
                elif event.key == pygame.K_3:
                    if player_armor < player_max_armor:
                        heal_amt = min(player_heal, player_max_armor - player_armor)
                        player_armor += heal_amt
                        choice = 3
                        heal_choice_message = menu_subtitle_font.render("You decided to heal...", True, white)
                        phase_start_time = pygame.time.get_ticks()
                        turn_phase = "player"

                    else:
                        choice = 3
                        heal_error_message = menu_subtitle_font.render("You're already at max health!", True, white)
                        turn_phase = "error"
                        phase_start_time = pygame.time.get_ticks()
                elif event.key == pygame.K_4:
                    if player_stamina < player_max_stamina:
                        player_stamina = min(player_max_stamina, player_stamina + 30)
                        choice = 4
                        recharge_choice_message = menu_subtitle_font.render("You decided to recharge stamina...", True, white)
                        phase_start_time = pygame.time.get_ticks()
                        turn_phase = "player"

                    else:
                        choice = 4
                        recharge_error_message = menu_subtitle_font.render("You're already at max stamina!", True, white)
                        turn_phase = "error"
                        phase_start_time = pygame.time.get_ticks()


        pygame.display.flip()

    pygame.quit()


def shop():
    global player_armor_level, player_heal_level, player_weapon_level, money 
    running = True
    while running:
        player_armor_cost = (player_armor_level + 1) * 50
        player_heal_cost = (player_heal_level + 1) * 50
        player_weapon_cost = (player_weapon_level + 1) * 50
        #text for the upgrade info
        armor_caption_text = exit_choice_font.render("Armor", True, white)
        armor_cost_text = exit_choice_font.render(f"Cost: {player_armor_cost}", True, white)
        armor_level_text = exit_choice_font.render(f"Level {player_armor_level}/10", True, white)
        heal_caption_text = exit_choice_font.render("Healing", True, white)
        heal_cost_text = exit_choice_font.render(f"Cost: {player_heal_cost}", True, white)
        heal_level_text = exit_choice_font.render(f"Level {player_heal_level}/10", True, white)
        weapon_caption_text = exit_choice_font.render("Weapon", True, white)
        weapon_cost_text = exit_choice_font.render(f"Cost: {player_weapon_cost}", True, white)
        weapon_level_text = exit_choice_font.render(f"Level {player_weapon_level}/10", True, white)
    
        #money display
        money_text = exit_choice_font.render(f"Money: {money}", True, white)

        #armor upgrade button definition
        armor_upgrade_text = menu_choice_font.render("Upgrade", True, white)
        armor_upgrade_text_rect = armor_upgrade_text.get_rect(center=(550,230))
        armor_upgrade_button_rect = armor_upgrade_text_rect.inflate(30,30)

        #healing power upgrade button definition
        heal_upgrade_text = menu_choice_font.render("Upgrade", True, white)
        heal_upgrade_text_rect = heal_upgrade_text.get_rect(center=(550,365))
        heal_upgrade_button_rect = heal_upgrade_text_rect.inflate(30,30)

        #weapon upgrade button definition
        weapon_upgrade_text = menu_choice_font.render("Upgrade", True, white)
        weapon_upgrade_text_rect = weapon_upgrade_text.get_rect(center=(550,500))
        weapon_upgrade_button_rect = weapon_upgrade_text_rect.inflate(30,30)

        #shop exit button definition
        shop_exit_text = exit_choice_font.render("Exit", True, white)
        shop_exit_text_rect = shop_exit_text.get_rect(center=(50,50))
        shop_exit_button_rect = shop_exit_text_rect.inflate(30,30)
        window.fill(black)
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if shop_exit_button_rect.collidepoint(mouse_pos):
                    main_menu()
                elif armor_upgrade_button_rect.collidepoint(mouse_pos):
                    if player_armor_level <= 9 and money >= player_armor_cost:
                        player_armor_level += 1
                        money -= player_armor_cost

                elif heal_upgrade_button_rect.collidepoint(mouse_pos):
                    if player_heal_level <= 9 and money >= player_heal_cost:
                        player_heal_level += 1
                        money -= player_heal_cost

                elif weapon_upgrade_button_rect.collidepoint(mouse_pos):
                    if player_weapon_level <= 9 and money >= player_weapon_cost:
                        player_weapon_level += 1
                        money -= player_weapon_cost

        if armor_upgrade_button_rect.collidepoint(mouse_pos):
            armor_upgrade_button_color = light_grey
        else:
            armor_upgrade_button_color = black
        
        if heal_upgrade_button_rect.collidepoint(mouse_pos):
            heal_upgrade_button_color = light_grey
        else:
            heal_upgrade_button_color = black
        
        if weapon_upgrade_button_rect.collidepoint(mouse_pos):
            weapon_upgrade_button_color = light_grey
        else:
            weapon_upgrade_button_color = black

        if shop_exit_button_rect.collidepoint(mouse_pos):
            shop_exit_button_color = light_grey
        else:
            shop_exit_button_color = black

        #top of shop text
        window.blit(menu_title_font.render("The Shop:", True, white), (200,40))
        window.blit(menu_subtitle_font.render("What would you like to upgrade?", True, white),(180,130))

        #shield icon + info graphic
        window.blit(shield_image, (175,180))
        window.blit(armor_caption_text,(330,190))
        window.blit(armor_cost_text, (320, 215))
        window.blit(armor_level_text, (315,240))

        #health icon + info graphic
        window.blit(healing_image, (175,320))
        window.blit(heal_caption_text, (330,330))
        window.blit(heal_cost_text, (320, 355))
        window.blit(heal_level_text, (315, 380))
        #weapon icon + info graphic
        window.blit(weapon_image, (175,450))
        window.blit(weapon_caption_text, (330,470))
        window.blit(weapon_cost_text, (320,495))
        window.blit(weapon_level_text,(315, 520))
        
        #graphics for armor upgrade button
        pygame.draw.rect(window, armor_upgrade_button_color, armor_upgrade_button_rect, 0)
        pygame.draw.rect(window, white, armor_upgrade_button_rect, 3)
        window.blit(armor_upgrade_text, (465,215))

        #graphics for heal upgrade button
        pygame.draw.rect(window, heal_upgrade_button_color, heal_upgrade_button_rect, 0)
        pygame.draw.rect(window, white, heal_upgrade_button_rect, 3)
        window.blit(heal_upgrade_text, (465,350))

        #graphics for weapon upgrade button
        pygame.draw.rect(window, weapon_upgrade_button_color, weapon_upgrade_button_rect, 0)
        pygame.draw.rect(window, white, weapon_upgrade_button_rect, 3)
        window.blit(weapon_upgrade_text, (465, 485))

        #graphics for exit button
        pygame.draw.rect(window, shop_exit_button_color, shop_exit_button_rect,0)
        pygame.draw.rect(window, white, shop_exit_button_rect,3)
        window.blit(shop_exit_text, (32,42))

        #graphics for money amount display
        window.blit(money_text, (380,560))

        pygame.display.flip()
    pygame.quit()



def main_menu():
    #choice 1 button definition
    choice_1_text = menu_choice_font.render(f"Boss Fights: Level 0{level}/10", True, white)
    choice_1_text_alt = menu_choice_font.render(f"Boss Fights: Level {level}/10", True,white)
    choice_1_text_rect = choice_1_text.get_rect(center=(410,210))
    choice_1_button_rect = choice_1_text_rect.inflate(35,30)
    
    #choice 2 button definition
    choice_2_text = menu_choice_font.render("Arena Fights", True, white)
    choice_2_text_rect = choice_2_text.get_rect(center=(410,300))
    choice_2_button_rect = choice_2_text_rect.inflate(260,30)

    #choice 3 button definition
    choice_3_text = menu_choice_font.render("Shop", True, white)
    choice_3_text_rect = choice_3_text.get_rect(center=(410,390))
    choice_3_button_rect = choice_3_text_rect.inflate(410,30)
    
    
    
    running = True
    while running:
        window.fill(black)
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if choice_1_button_rect.collidepoint(mouse_pos):
                    battle_frame(False)
                elif choice_2_button_rect.collidepoint(mouse_pos):
                    battle_frame(True)
                elif choice_3_button_rect.collidepoint(mouse_pos):
                    shop()
            


        if choice_1_button_rect.collidepoint(mouse_pos):
            choice_1_color = light_grey
        else:
            choice_1_color = black
        
        if choice_2_button_rect.collidepoint(mouse_pos):
            choice_2_color = light_grey
        else:
            choice_2_color = black

        if choice_3_button_rect.collidepoint(mouse_pos):
            choice_3_color = light_grey
        else:
            choice_3_color = black


        #top of screen text on main menu
        window.blit(menu_title_font.render("Main Menu:", True, white), (200,40))
        window.blit(menu_subtitle_font.render("What would you like to do?",True,white),(220,130))

        #graphics for button 1: boss fights
        pygame.draw.rect(window, choice_1_color, choice_1_button_rect,0)
        pygame.draw.rect(window, white, choice_1_button_rect,3)
        if level <= 9:
            window.blit(choice_1_text, (175,195))
        else:
            window.blit(choice_1_text_alt, (175,195))

        #graphics for button 2:arena fights
        pygame.draw.rect(window, choice_2_color, choice_2_button_rect,0)
        pygame.draw.rect(window, white, choice_2_button_rect,3)
        window.blit(choice_2_text, (290,285))

        #graphics for button 3:shop
        pygame.draw.rect(window, choice_3_color, choice_3_button_rect,0)
        pygame.draw.rect(window, white, choice_3_button_rect,3)
        window.blit(choice_3_text, (365,375))

        pygame.display.flip()

    pygame.quit()

    game_state["first_time"] = False
    game_state["level"] = level
    game_state["money"] = money
    game_state["player_armor_level"] = player_armor_level
    game_state["player_heal_level"] = player_heal_level
    game_state["player_weapon_level"] = player_weapon_level

    game_save(game_state)

def tutorial():
    global first_time
    tutorial_text1 = menu_subtitle_font.render("Welcome to RPG. In this game, the goal is to beat all", True, white)
    tutorial_text2 = menu_subtitle_font.render("10 boss levels. In order to do this, you must use skill",True,white)
    tutorial_text3 = menu_subtitle_font.render("and also upgrade you attributes in the shop in order",True,white)
    tutorial_text4 = menu_subtitle_font.render("to make it easier. To unlock higher level attributes,",True,white)
    tutorial_text5 = menu_subtitle_font.render("you must save enough currency, which is earned in",True,white)
    tutorial_text6 = menu_subtitle_font.render("larger amounts for beating a boss and you can play",True,white)
    tutorial_text7 = menu_subtitle_font.render("in the arena to fight easier opponents and get some",True,white)
    tutorial_text8 = menu_subtitle_font.render("money from it. You start with 100 currency which",True,white)
    tutorial_text9 = menu_subtitle_font.render("allows you one upgrade. Good luck! (note: the game",True,white)
    tutorial_text10 = menu_subtitle_font.render("will only save by exiting the main menu, exiting in the",True,white)
    tutorial_text11 = menu_subtitle_font.render("middle of a battle will not be saved.", True, white)

    continue_text = start_choice_font.render("CONTINUE", True, white)
    continue_text_rect = continue_text.get_rect(center=(400,525))
    continue_button_rect = continue_text_rect.inflate(20,20)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        window.fill(black)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if continue_button_rect.collidepoint(mouse_pos):
                    main_menu()
                    first_time = False
        
        if continue_button_rect.collidepoint(mouse_pos):
            color = light_grey
        else: 
            color = black
        
        window.blit(tutorial_text1, (20,20))
        window.blit(tutorial_text2, (20, 60))
        window.blit(tutorial_text3, (20, 100))
        window.blit(tutorial_text4, (20, 140))
        window.blit(tutorial_text5, (20, 180))
        window.blit(tutorial_text6, (20,220))
        window.blit(tutorial_text7, (20,260))
        window.blit(tutorial_text8, (20,300))
        window.blit(tutorial_text9, (20,340))
        window.blit(tutorial_text10, (20,380))
        window.blit(tutorial_text11, (20, 420))

        pygame.draw.rect(window, color, continue_button_rect,0)
        pygame.draw.rect(window, white, continue_button_rect, 3)
        window.blit(continue_text, (265,505))

        pygame.display.flip()
    pygame.quit()

def main():
    
    #start button definition
    start_text = start_choice_font.render("START", True, white)
    start_text_rect = start_text.get_rect(center=(382,270))
    start_button_rect = start_text_rect.inflate(20,20)
    
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        window.fill(black)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            #allows button to be clickable to send you to the main menu
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_button_rect.collidepoint(mouse_pos):
                    if first_time:
                        tutorial()
                    else:
                        main_menu()
        
        

        #if else creates highlight of button when hovering over
        if start_button_rect.collidepoint(mouse_pos):
            color = light_grey
        else:
            color = black
            
        #rpg title text
        window.blit(start_title_font.render("RPG", True, white), (280,100))
        
        #start button, button border, and text
        pygame.draw.rect(window, color, start_button_rect,0)
        pygame.draw.rect(window, white, start_button_rect, 3)
        window.blit(start_text, (300,250))


        pygame.display.flip()
    
    pygame.quit()





if __name__ == "__main__":
    main()