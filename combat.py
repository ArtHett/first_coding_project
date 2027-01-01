from time import sleep
from random import randint, random
from functools import partial

from combat_interface import *
from abilities import *
from enemies import *
from buttons_clog import *


def start_fight(hero, stage, screen, clock):
    enemy = random_enemy(hero, stage)
    combat_start_screen(enemy, screen), sleep(1.5)
    enemy_defeated = main_fight(hero, enemy, screen, stage, clock)
    return enemy_defeated


def start_elite(hero, stage, screen, clock):
    enemy = random_elite(hero, stage)
    combat_start_screen(enemy, screen), sleep(2.5)
    enemy_defeated = main_fight(hero, enemy, screen, stage, clock)
    return enemy_defeated


def start_boss(hero, stage, screen, clock):
    enemy = random_boss(hero, stage)
    combat_start_screen(enemy, screen), sleep(3.5)
    main_fight(hero, enemy, screen, stage, clock)


def main_fight(hero, enemy, screen, stage, clock):
    
    font = pygame.font.SysFont(None, 20)
    combat_log = CombatLog(screen, font)
    step, action = 0, ''

    while enemy.life > 0 and hero.life > 0 and action != 'escape':

        screen.fill((150, 100, 0))
        cooldown_and_passive_trigger(hero, combat_log)
        hero_interface(hero, screen)
        enemy_interface(enemy, screen)
        combat_log.draw()

        action, key = combat_inputs(hero, enemy, screen, step) # STOP
        action = pre_hero_turn(hero, action, combat_log, screen)
        attack_order = who_first(hero, enemy, key, action, combat_log, screen)
        
        # *** FIRST MOVE ***
        action_1 = attack_order[0]()
        if action_1 != None and action_1 != 'escape':
            action = action_1
        screen.fill((150,100,0)), combat_log.draw(), dummy_buttons(screen)
        hero_interface(hero, screen), enemy.blitme(screen)
        enemy_interface(enemy, screen), pygame.display.flip()
        # *** FIRST MOVE ***

        # *** SECONDE MOVE ***
        action_2 = None # is needed for first turn instant kills
        if not action_1 == 'escape':
            if hero.life > 0 and enemy.life > 0:
                action_2 = attack_order[1]()
                if action_2 != None and action_2 != 'escape':
                    action = action_2
        screen.fill((150,100,0)), combat_log.draw(), dummy_buttons(screen)
        hero_interface(hero, screen), enemy.blitme(screen)
        enemy_interface(enemy, screen), pygame.display.flip()
        # *** SECONDE MOVE ***

        debuff_hero_enemy(hero, enemy)
        undo(hero, enemy, action)# must be action != 'escape'
        step += 1

        if action_1 == 'escape' or action_2 == 'escape':
            action = 'escape' # undo() needs the original action

        hero_interface(hero, screen), pygame.display.flip()
        clock.tick(30)

    hero_alive = after_combat(hero, enemy, combat_log)
    if not hero_alive:
        return None
    elif action == 'escape':
        return False
    sleep(1), learn_ability(hero, screen, stage), sleep(1)
    return True


def sort_inventory(hero):
    '''Very important for item usage'''
    active = [item for item in hero.inventory if not item.gear]
    inactive = []

    for item in hero.inventory:
        if item.gear and item.active:
            active.append(item)
        elif item.gear:
            inactive.append(item)
        
    hero.inventory = active + inactive


def cooldown_and_passive_trigger(hero, combat_log):

    for spell in hero.abilities:#cooldown -1
        spell.reduce_cool_down()
        
    for item in hero.inventory:# triggers items with
        if item.passive_effekt:# passive_effekt 
            item.trigger_passive(hero, combat_log)


def pre_hero_turn(hero, action, combat_log, screen):

    match action:
        case "0":  #Angriff
            hero.mana += round(hero.max_mana / 75)
            if hero.mana > hero.max_mana:  #minor mana
                hero.mana = hero.max_mana  #recovery

        case "1":  #Abwehr
            hero.instant_defend()

        case "2":  #Fähigkeiten
            if hero.abilities == []:
                text = "Du kannst doch garnichts."
                combat_log.add(text)
                
        case "3":  #Gegenstände
            hero.instant_item(combat_log)
        
    sleep(1)
    return action


def who_first(hero, enemy, key, action, combat_log, screen):
    '''Determines who moves first'''
    attack_order = list()

    # Speed 0–100+, Verhältnis entscheidet (skaleninvariant)
    s_hero = max(hero.speed, 0.1)
    s_enemy = max(enemy.speed, 0.1)

    # k = 2: 2-fach = 80/20, 1.067-fach ≈ 53/47
    k = 2.0
    p_hero = (s_hero ** k) / (s_hero ** k + s_enemy ** k)

    # Deckelung auf 95/5 (Extremfall)
    p_hero = min(max(p_hero, 0.05), 0.95)

    if random.random() < p_hero:
        attack_order.append(partial(hero_turn, hero, enemy, action, combat_log, screen))
        attack_order.append(partial(enemy_turn, hero, enemy, key, combat_log))
        text = f"{hero.name} ist schneller!"
        combat_log.add(text)
    else:
        attack_order.append(partial(enemy_turn, hero, enemy, key, combat_log))
        attack_order.append(partial(hero_turn, hero, enemy, action, combat_log, screen))
        text = f"{enemy.name} ist schneller!"
        combat_log.add(text, True)

    return attack_order


def enemy_turn(hero, enemy, key, combat_log):

    if enemy.life > 0:
        if enemy.stunned_or_not():
            text = f'{enemy.name} ist BENOMMEN und kann nichts tun.'
            combat_log.add(text, True)
        else:
            enemy_action = enemy.enemy_ai(hero, key, combat_log)
            return enemy_action


def hero_turn(hero, enemy, action, combat_log, screen):

    previous_action = ''
    if action == '1' or action == '3':
        previous_action = action

    if hero.stunned_or_not():
        action = "4"

    match action:
        case "0":
            magic_attack = False
            for item in hero.inventory:
                if item.gear and item.magic_attack:
                    magic_attack = True
                    break
            if magic_attack:
                if enemy_mental_dodge(hero,hero.magic_power,enemy,combat_log):
                    abilities.inflating_circle(screen)#VISUAL
            else:
                if enemy_block_dodge(hero, enemy, combat_log):
                    abilities.vertical_beam(screen)#VISUAL

        case "1":
            hero.defend(combat_log)
            abilities.defend_symbol(screen)#VISUAL

        case "a":
            casted = hero.abilities[0].use_ability(hero, enemy, combat_log, screen)
            if casted:
                action = "z"
        case "b":
            casted = hero.abilities[1].use_ability(hero, enemy, combat_log, screen)
            if casted:
                action = "y"
        case "c":
            casted = hero.abilities[2].use_ability(hero, enemy, combat_log, screen)
            if casted:
                action = "x"
        case "d":
            casted = hero.abilities[3].use_ability(hero, enemy, combat_log, screen)
            if casted:
                action = "w"

        case "3":
            abilities.lightning_symbol(screen, 600, 660)#VISUAL
            hero.item_use()#only extra dodge for a round 
            active_items = [item for item in hero.inventory if item.active]
            if active_items or hero.pockets:
                pygame.draw.rect(screen, (150,100,0),       #is drawn to
                (830, 550, 370, 250)), pygame.display.flip()#cover buttons

                choice = item_in_combat(hero, screen)
                if choice < len(active_items):
                    action = hero.inventory[choice].use_item(
                                    hero, enemy, combat_log, screen)
                else:
                    action = hero.pockets[
                        choice - len(active_items)].use_item(
                                    hero, enemy, combat_log, screen)
                    
                if action == None:#almost all items have no return-value
                    action = "3"

                sort_inventory(hero)

        case "4":
                text = f'{hero.name} ist BENOMMEN und kann nichts tun'
                combat_log.add(text)

    if previous_action and action == '4':
        action = previous_action
    
    return action


def undo(hero, enemy, action):
    
    match action:
        case "0":
            return None
        case "1":
            hero.undo_defend()
        case "z":
            hero.abilities[0].undo_ability(hero, enemy)
        case "y":
            hero.abilities[1].undo_ability(hero, enemy)
        case "x":
            hero.abilities[2].undo_ability(hero, enemy)
        case "w":
            hero.abilities[3].undo_ability(hero, enemy)
        case "3":
            hero.undo_instant_item()


def debuff_hero_enemy(hero, enemy):

    if hero.over_hp > 0:
        hero.decay_over_hp()

    if enemy.over_hp > 0:
        enemy.decay_over_hp()

    for buff in reversed(hero.buffs):
        if buff.active:
            buff.effekt(hero)
        buff.count_down(hero)

    for buff in reversed(enemy.buffs):
        if buff.active:
            buff.effekt(enemy)
        buff.count_down(enemy)


def after_combat(hero, enemy, combat_log):

    if hero.life <= 0:
        text = f"{hero.name} wurde von {enemy.name} erschlagen."
        combat_log.add(text), sleep(2)
        return False
    
    elif enemy.life <= 0:
        text = f"***Du hast {enemy.name} niedergestreckt***"
        combat_log.add(text)
    
    for spell in hero.abilities:#strip cooldowns after fight
        while spell.cool_down > 0:
            spell.reduce_cool_down()

    while hero.buffs != []: #strip buffs without pain
        for buff in hero.buffs:
            buff.count_down(hero)
    
    hero.over_hp = 0 # strip remaining block after fight

    for item in hero.inventory:# triggers items if item has
        if item.after_combat_effekt:# after_combat_effekt
            item.after_combat(hero)

    return True

