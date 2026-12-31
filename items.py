from random import choice

import pygame

from buffs import *
from animations import *
from abilities import overhp_before_hp
from abilities import enemy_block_dodge
from abilities import enemy_mental_dodge

consumable_pool, consumable_pool_2, consumable_pool_3 = [], [], []
gear_pool, gear_pool_2, gear_pool_3 = [], [], []
tome_pool = []


def register(type='gear', act=1):

    def decorate(item):

        if type == 'item' and act == 1:
            consumable_pool.append(item)
        elif type == 'item' and act == 2:
            consumable_pool_2.append(item)
        elif type == 'item' and act == 3:
            consumable_pool_3.append(item)

        elif type == 'gear' and act == 1:
            gear_pool.append(item)
        elif type == 'gear' and act == 2:
            gear_pool_2.append(item)
        elif type == 'gear' and act == 3:
            gear_pool_3.append(item)

        elif type == 'tome':
            tome_pool.append(item)

        return item
    
    return decorate


def random_item(stage):

    match stage:
        case 0 | 1 | 2:
            items = consumable_pool
        case 4 | 5:
            items = consumable_pool_2
        case 7 | 8:
            items = consumable_pool_3

    magic_number = random.choice((range(5)))
    if magic_number < 3:
        item = choice(items)
        return item()
    elif magic_number < 4:
        return None
    else:
        item = choice(tome_pool)
        return item()


def random_gear(stage):

    match stage:
        case 0 | 1 | 2:
            items = gear_pool
        case 4 | 5:
            items = gear_pool_2
        case 7 | 8:
            items = gear_pool_3

    item = choice(items)
    return item()


class Consumable:

    def __init__(self, name, power, charges, xp,
                  symbol, image):
        self.name = name
        self.power = power
        self.charges = charges
        self.xp = xp
        self.symbol = symbol
        self.image = image
        
        self.gear = False
        self.tome = False
        self.active = True
        self.cool_down = False
        self.dungeon = False
        self.passive_effekt = False
        self.after_combat_effekt = False

        self.execution_10 = False
        self.execution_15 = False
        self.execution_20 = False

        self.image = pygame.image.load(
            image)
        self.image =pygame.transform.scale(self.image, (50, 50))
        self.rect = self.image.get_rect()
    
    def __repr__(self):
        return self.name
    
    def __str__(self):
        return self.name
    
    def _append(self, hero):
        if len(hero.pockets) < hero.pocket_size:
            hero.pockets.append(self)
        else:
            hero.inventory.append(self)

    def _remove(self, hero):
        try:
            hero.pockets.remove(self)
        except ValueError:
            hero.inventory.remove(self)


class Gear:

    def __init__(self, name, power, xp, symbol, image):
        self.name = name
        self.power = power
        self.xp = xp
        self.symbol = symbol

        self.gear = True
        self.active = False
        self.cool_down = False
        self.passive_effekt = False
        self.magic_attack = False
        self.after_combat_effekt = False
        self.dungeon = False

        self.execution_10 = False
        self.execution_15 = False
        self.execution_20 = False
    
        self.image = pygame.image.load(image)
        self.image =pygame.transform.scale(self.image, (50, 50))
        self.rect = self.image.get_rect()

    def __repr__(self):
        return self.name
    
    def use_item(self, hero, enemy, combat_log, screen=None):
        text = 'ETWAS STIMMT MIT DEM CODE NICHT'
        combat_log.add(text)
        print(text)


#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
simple_health_potion = 'images/items/simple_health_potion.png'
simple_mana_potion = 'images/items/simple_mana_potion.png'
simple_fire_bomb = 'images/items/simple_fire_bomb.png'
moderate_health_potion = 'images/items/moderate_health_potion.png'
berserk_blood = 'images/items/berserk_blood.png'
moderate_fire_bomb = 'images/items/moderate_fire_bomb.png'
good_mana_potion = 'images/items/good_mana_potion.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE


@register(type='item')
class Item1(Consumable):#HEILTRANK

    def __init__(self):
        super().__init__("EINFACHER \n HEILTRANK",
                        60, 1, 60,
                        '', simple_health_potion)
        self.dungeon = True
        self.tool_tip = f'''
        EINFACHER HEILTRANK: \n
        Heilt {self.power} HP \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen '''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.life += self.power
        if hero.life >= hero.max_life:
            hero.life = hero.max_life
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,230,0), (0,0,0))
            text = "Du nimmst einen kräftigen Schluck"
            combat_log.add(text)
            text = f"+{self.power} HP"
            combat_log.add(text)

@register(type='item')
class Item2(Consumable):#ODEM-ESSENZ

    def __init__(self):
        super().__init__("EINFACHE \n ODEM-ESSENZ",
                        60, 1, 60,
                        '', simple_mana_potion)
        self.dungeon = True
        self.tool_tip = f'''
        EINFACHER ODEM-ESSENZ: \n
        Stellt {self.power} ODEM her \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen '''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.mana += self.power
        if hero.mana >= hero.max_mana:
            hero.mana = hero.max_mana
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#for usage in dungeon
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,0,230), (0,0,0))
            text = "Die ODEM-ESSENZ erhöht deine Macht."
            combat_log.add(text)
            text = f"+{self.power} ODEM"
            combat_log.add(text)

@register(type='item')
class Item3(Consumable):#BRANDBOMBE

    def __init__(self):
        super().__init__("KLEINE \n BRANDBOMBE",
                        20, 1, 70, '', simple_fire_bomb)
        self.tool_tip = f'''
        KLEINE BRANDBOMBE: \n
        Verursacht {self.power} physischen
        Und {self.power} magischen Schaden \n
        Gegner wird in Brand gesetzt '''
        
    def use_item(self, hero, enemy, combat_log, screen=None):
        block = (1 - enemy.reduction / 100)
        if block > 1:
            block = 1
        damage_taken1 = round(self.power*block)
        if damage_taken1 < 0:
            damage_taken1 = 0
        block = (1 - enemy.mental_reduction / 100)
        if block > 1:
            block = 1
        damage_taken2 = round(self.power*block)
        if damage_taken2 < 0:
            damage_taken2 = 0
        damage_taken = damage_taken1 + damage_taken2
        damage_taken = overhp_before_hp(enemy, damage_taken)
        enemy.life -= damage_taken
        if damage_taken >= 0:
            impact_marks(screen, 680, 280, impact=70) # VISUAL
            inflating_circle(screen, pos=(680,245), # VISUAL
                              color=(250,40,40), power=20)
            Fire(3, 2).buff(enemy)
        text = f"{enemy.name} erleidet {damage_taken} Schaden!"
        combat_log.add(text)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)
@register(type='item')
class Item4(Consumable):#prakt. HEILTRANK

    def __init__(self):
        super().__init__("PRAKTISCHER \n HEILTRANK",
                          60, 2, 110, "", moderate_health_potion)
        self.dungeon = True
        self.update_symbol()
        self.tool_tip = f'''
        PRAKTISCHER HEILTRANK: \n
        Heilt {self.power} HP \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen \n
        {self.charges} LADUNGEN '''

    def update_symbol(self):
        self.symbol = f"{self.charges}"

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.life += self.power
        if hero.life >= hero.max_life:
            hero.life = hero.max_life
        self.charges -= 1
        self.update_symbol()
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,230,0), (0,0,0))
            text = "Du nimmst einen kräftigen Schluck"
            combat_log.add(text)
            text = f"+{self.power} HP"
            combat_log.add(text)
            text = f"{self.charges} Ladungen noch übrig."
            combat_log.add(text)

@register(type='item')
class Item5(Consumable):#BERSERKER BLUT
    item_name = "BERSERKER-BLUT" #needed for an event

    def __init__(self):
        super().__init__("BERSERKER-BLUT",
                        0, 1, 80, "", berserk_blood)
        self.tool_tip = f'''
        BERSERKER-BLUT: \n
        Erhöht phys. Macht \n
        des Nutzers (10 Runden) '''
        
    def use_item(self, hero, enemy, combat_log, screen=None):
        draw_arrow(screen, 690, 660, color=(255,0,0))
        Empowered(3, 10).buff(hero)
        Deadly(7, 10).buff(hero)
        text = f"Die Macht der Ahnen übermannt {hero.name}."
        combat_log.add(text)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)
@register(type='item')
class Item6(Consumable):#verb. BRANDBOMBE

    def __init__(self):
        super().__init__("VERBESSERTE \n BRANDBOMBE",
                          21, 2, 110, '', moderate_fire_bomb)
        self.update_symbol()
        self.tool_tip = f'''
        VERBESSERTE BRANDBOMBE: \n
        Verursacht {self.power} physischen \n
        Und {self.power} magischen Schaden \n
        Gegner wird in Brand gesetzt \n
        {self.charges} LADUNGEN '''

    def update_symbol(self):
        self.symbol = f"{self.charges}"

    def use_item(self, hero, enemy, combat_log, screen=None):
        block = (1 - enemy.reduction / 100)
        if block > 1:
            block = 1
        damage_taken1 = round(self.power * block)
        if damage_taken1 < 0:
            damage_taken1 = 0
        block = (1 - enemy.mental_reduction / 100)
        if block > 1:
            block = 1
        damage_taken2 = round(self.power * block)
        if damage_taken2 < 0:
            damage_taken2 = 0
        damage_taken = damage_taken1 + damage_taken2
        damage_taken = overhp_before_hp(enemy, damage_taken)
        enemy.life -= damage_taken
        if damage_taken >= 0:
            impact_marks(screen, 680, 280, impact=80) # VISUAL
            inflating_circle(screen, pos=(680,250), # VISUAL
                              color=(250,40,40), power=30)
            Fire(4, 3).buff(enemy)
        text = f"{enemy.name} erleidet {damage_taken} Schaden!"
        combat_log.add(text)
        self.charges -= 1
        self.update_symbol()
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)
@register(type='item')
class Item7(Consumable):#GUTE ODEM-ESSENZ

    def __init__(self):
        super().__init__("GUTE \n ODEM-ESSENZ",
                        45, 1, 110,
                        '', good_mana_potion)
        self.dungeon = True
        self.tool_tip = f'''
        GUTE ODEM-ESSENZ: \n
        Stellt {self.power} ODEM her \n
        und {16*3} ODEM über ZEIT \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen '''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.mana += self.power
        if combat_log == None:
            hero.mana += self.power
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana
        if combat_log != None:
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,0,230), (0,0,0))
            text = "Die gute ODEM-ESSENZ sorgt für Klarheit."
            combat_log.add(text)
            text = f"+{self.power} ODEM"
            combat_log.add(text)
            Clarity(16, 3).buff(hero)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)


#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
short_sword = 'images/items/gear/short_sword.png'
long_sword = 'images/items/gear/long_sword.png'
shattered_runes = 'images/items/gear/shattered_runes.png'
simple_armor = 'images/items/gear/simple_armor.png'
boots = 'images/items/gear/boots.png'
simple_warmogs = 'images/items/gear/simple_warmogs.png'
mana_mantle = 'images/items/gear/mana_mantle.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
life_stone = 'images/items/gear/life_Stone.png'
khans_hat = 'images/items/gear/khans_hat.png'
elven_boots = 'images/items/gear/elven_boots.png'
ritual_dagger = 'images/items/gear/ritual_dagger.png'
soul_stealer = 'images/items/gear/soul_stealer.png'
old_pistole = 'images/items/gear/old_pistole.png'
moon_stone = 'images/items/gear/moon_stone.png'
magic_key = 'images/items/gear/magic_key.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE


@register()
class ShortSword(Gear):

    def __init__(self):
        super().__init__("KURZSCHWERT",
                          4, 140, '', short_sword)
        self.tool_tip = f'''
        KURZSCHWERT: \n
        + {self.power} Damage \n
        + {self.power} Speed \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power
        hero.speed += self.power

    def unequip(self, hero):
        hero.speed -= self.power
        hero.damage -= self.power
        hero.inventory.remove(self)

@register()
class LongSword(Gear):

    def __init__(self):
        super().__init__("LANGSCHWERT",
                          7, 140, '', long_sword)
        self.tool_tip = f'''
        LANGSCHWERT: \n
        + {self.power} Damage \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power

    def unequip(self, hero):
        hero.damage -= self.power
        hero.inventory.remove(self)

@register()
class ShatteredRunes(Gear):

    def __init__(self):
        super().__init__("VERWITTERTE RUNE",
                          4, 140, '', shattered_runes)
        self.tool_tip = f'''
        VERWITTERTE RUNE: \n
        + {self.power} Damage \n
        + {self.power*3} Max-ODEM \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.max_mana += self.power * 3
        hero.mana += self.power * 3
        hero.damage += self.power

    def unequip(self, hero):
        hero.damage -= self.power
        hero.max_mana -= self.power * 3
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana
        hero.inventory.remove(self)

@register()
class SimpleArmor(Gear):

    def __init__(self):
        super().__init__("LEDERHARNISCH",
                         10, 135, '', simple_armor)
        self.tool_tip = f'''
        LEDERHARNISCH: \n
        + {self.power} Armor \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.reduction += self.power

    def unequip(self, hero):
        hero.reduction -= self.power
        hero.inventory.remove(self)

@register()
class Boots(Gear):

    def __init__(self):
        super().__init__("WANDERSTIEFEL",
                        8, 135, '', boots)
        self.tool_tip = f'''
        WANDERSTIEFEL: \n
        + {self.power} Speed \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.speed += self.power

    def unequip(self, hero):
        hero.speed -= self.power
        hero.inventory.remove(self)

@register()
class SimpleWarmogs(Gear):

    def __init__(self):
        super().__init__("RÜSTUNG DER \n LEBENSKRAFT",
                          30, 135, '', simple_warmogs)
        self.tool_tip = f'''
        RÜSTUNG DER LEBENSKRAFT: \n
        + {self.power} Max-HP \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.max_life += self.power
        hero.life += self.power

    def unequip(self, hero):
        hero.max_life -= self.power
        if hero.life > hero.max_life:
            hero.life = hero.max_life
        hero.inventory.remove(self)

@register()
class ManaMantle(Gear):

    def __init__(self):
        super().__init__("MANTEL DER \n INTELLIGENZ",
                        40, 135, '', mana_mantle)
        self.tool_tip = f''' 
        MANTEL DER INTELLIGENZ: \n
        + {self.power} Max-ODEM \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.max_mana += self.power
        hero.mana += self.power

    def unequip(self, hero):
        hero.max_mana -= self.power
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana
        hero.inventory.remove(self)


#^^^ UNDER 150 XP | obtainable from normal enemies ^^^


@register()
class LifeStone(Gear):

    def __init__(self):
        super().__init__("STEIN DES \n LEBENS",
                         2, 200, '', life_stone)
        self.passive_effekt = True
        self.tool_tip = f'''
        STEIN DES LEBENS: \n
        Regeneriert pro Runde
        + {self.power} HP \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)

    def unequip(self, hero):
        hero.inventory.remove(self)

    def trigger_passive(self, hero, combat_log):
        hero.life += self.power
        if hero.life > hero.max_life:
            hero.life = hero.max_life

@register()
class KhansHat(Gear):

    def __init__(self):
        super().__init__("HELM DES \n EROBERERS", 
                        5, 190, '', khans_hat)
        self.tool_tip = f'''
        HELM DES EROBERERS: \n
        + {self.power} Damage \n
        + {self.power*2} Crit \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power
        hero.critical += self.power * 2

    def unequip(self, hero):
        hero.critical -= self.power * 2
        hero.damage -= self.power
        hero.inventory.remove(self)

@register()
class ElvenBoots(Gear):

    def __init__(self):
        super().__init__("ELEFEN-STIEFEL", 
                        9, 185, '', elven_boots)
        self.tool_tip = f'''
        ELEFEN-STIEFEL: \n
        + {self.power} Dodge \n
        + {self.power} Speed \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.dodge += self.power
        hero.speed += self.power

    def unequip(self, hero):
        hero.speed -= self.power
        hero.dodge -= self.power
        hero.inventory.remove(self)

@register()
class RitualDagger(Gear):

    def __init__(self):
        super().__init__("RITUAL-DOLCH",
                         4, 190, '', ritual_dagger)
        self.execution_10 = True
        self.tool_tip = f'''
        RITUAL-DOLCH: \n
        + {self.power} Damage \n
        + {self.power*2} Magic \n
        Der Gegner wird exekutiert
        Wenn ein phyischer Angriff
        Ihn unter 10% HP bringt\n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power
        hero.magic_power += self.power * 2

    def unequip(self, hero):
        hero.magic_power -= self.power * 2
        hero.damage -= self.power
        hero.inventory.remove(self)

@register()
class SoulStealer(Gear):

    def __init__(self):
        super().__init__("SEELEN-DIEB",
                        38, 175, '', soul_stealer)
        self.after_combat_effekt = True
        self.tool_tip = f'''
        SEELEN-DIEB: \n
        Nach einem Kampf werden 
        HP und ODEM auf {self.power}
        Wiederhergestellt \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)

    def unequip(self, hero):
        hero.inventory.remove(self)

    def after_combat(self, hero):
        if hero.life < self.power:
            hero.life = self.power
        if hero.mana < self.power:
            hero.mana = self.power

@register()
class OldPistole(Gear):

    def __init__(self):
        super().__init__("ALTE-PISTOLE",
                         5, 200, '', old_pistole)
        self.tool_tip = f'''
        ALTE-PISTOLE: \n
        + {self.power*2} Damage \n
        - {self.power} Speed \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power * 2
        hero.speed -= self.power

    def unequip(self, hero):
        hero.speed += self.power
        hero.damage -= self.power * 2
        hero.inventory.remove(self)

@register()
class MoonStone(Gear):

    def __init__(self):
        super().__init__('MONDFRAGMENT',
                         20, 180, '', moon_stone)
        self.active = True
        self.after_combat_effekt = True
        self.tool_tip = f'''
        MONDFRAGMENT: \n
        + {self.power} Mental-Res. \n
        Einmal pro Kampf:
        Bis zum Ende des Kampfes
        FRAGMENT verliert Schutz
        Held stellt {self.power*3} ODEM her \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.mental_reduction += self.power

    def unequip(self, hero):
        hero.mental_reduction -= self.power
        hero.inventory.remove(self)

    def use_item(self, hero, enemy, combat_log, screen=None):
        text = f'{hero.name} ergreift den Stein und drückt ihn fest!'
        combat_log.add(text)
        draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,0,230), (0,0,0))
        draw_arrow(screen, 650, 620, color=(255,255,50), reverse=True)
        self.active = False
        self.cool_down = True
        hero.mental_reduction -= self.power
        hero.mana += self.power * 3
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana
        text = 'Der Stein hat seinen Schimmer temporär verloren.'
        combat_log.add(text)

    def after_combat(self, hero):
        if not self.active:
            hero.mental_reduction += self.power
            self.active = True
            self.cool_down = False

@register()
class MagicWand(Gear):

    def __init__(self):
        super().__init__('MYSTERIÖSER \n SCHLÜSSEL',
                    17, 200, '', magic_key)
        self.magic_attack = True
        self.tool_tip = f'''
        MYSTERIÖSER SCHLÜSSEL: \n
        + {self.power} Magic \n
        Standart Angriff ist nun
        Ein magischer Angriff\n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) \n
        Wozu dieser Schlüssel
        Sonst noch gut ist? '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.magic_power += self.power

    def unequip(self, hero):
        hero.magic_power -= self.power
        hero.inventory.remove(self)


#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
smoke_bomb = 'images/items/smoke_bomb.png'
healing_salve = 'images/items/healing_salve.png'
acid_bomb = 'images/items/acid_bomb.png'
metallic_potion = 'images/items/metallic_potion.png'
purge_elixir = 'images/items/purge_elixir.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE


@register(type='item', act=1)
@register(type='item', act=2)
class SmokeBomb(Consumable):

    def __init__(self):
        super().__init__("RAUCHBOMBE",
                        0, 1, 20,
                        '', smoke_bomb)
        self.tool_tip = f'''
        RAUCHBOMBE: \n
        Während des Kampfes zünden
        Um sich zurückzuziehen\n
        Der Held kann nicht
        Vor einem Boss flüchten '''
        
    def use_item(self, hero, enemy, combat_log, screen=None):
        text = 'In einem Augenblick zündet und wirft'
        combat_log.add(text)
        text = f'{hero.name} eine Rauchbombe'
        combat_log.add(text)
        if not enemy.boss:
            inflating_circle(screen, (670, 700), (150,150,150), 25)
            inflating_circle(screen, (710, 660), (150,150,150), 20)
            inflating_circle(screen, (630, 710), (150,150,150), 20)
            text = f'{hero.name} konnte erfolgreich entkommen'
            combat_log.add(text)
        else:
            text = f'{hero.name} konnte {enemy.name} nicht entkommen'
            combat_log.add(text, True)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if enemy.boss == True:
            return ' '
        return 'escape'

@register(type='item', act=2)
class HealingSalve(Consumable):

    def __init__(self):
        super().__init__("HEILSALBE",
                        30, 2, 200,
                        '', healing_salve)
        self.dungeon = True
        self.update_symbol()
        self.tool_tip = f'''
        HEILSALBE: \n
        Heilt {self.power} HP \n
        Über Zeit: heilt {7*8} HP \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen \n
        {self.charges} LADUNGEN '''

    def update_symbol(self):
        self.symbol = f"{self.charges}"

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.life += self.power
        if combat_log == None:
            hero.life += self.power
        if hero.life >= hero.max_life:
            hero.life = hero.max_life
        if combat_log != None:
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,230,0), (0,0,0))
            Regeneration(7, 8).buff(hero)
            text = "Du Salbe legt sich über die Haut"
            combat_log.add(text)
            text = "wie Honig über einen Apfel"
            combat_log.add(text)
        self.charges -= 1
        self.update_symbol()
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)#IMAGEPATH FROM ACT 1
class HandyManaPotion(Consumable):#reused and altered for act 2

    def __init__(self):
        super().__init__("PRAKTISCHE \n ODEM-ESSENZ",
                        45, 2, 200,
                        '', good_mana_potion)#icon png from act 1
        self.dungeon = True
        self.update_symbol()
        self.tool_tip = f'''
        PRAKTISCHE ODEM-ESSENZ: \n
        Stell {self.power} ODEM her \n
        Über Zeit: stellt {16*3} ODEM her \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen \n
        {self.charges} LADUNGEN '''

    def update_symbol(self):
        self.symbol = f"{self.charges}"

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.mana += self.power
        if combat_log == None:
            hero.mana += self.power
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana
        if combat_log != None:
            draw_cross(screen, 720, 620, 50, # VISUAL
                       (0,0,230), (0,0,0))
            text = "Die gute ODEM-ESSENZ sorgt für Klarheit."
            combat_log.add(text)
            text = f"+{self.power} ODEM"
            combat_log.add(text)
            Clarity(16, 3).buff(hero)
        self.charges -= 1
        self.update_symbol()
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)
class AcidBomb(Consumable):

    def __init__(self):
        super().__init__('SÄUREBOMBE',
                        35, 1, 255, '', acid_bomb)
        self.tool_tip = f'''
        SÄUREBOMBE: \n
        Verursacht {self.power} phys. Schaden \n
        Über Zeit: +{6*6} Schaden \n
        Gegner wird stark verlangsamt '''

    def use_item(self, hero, enemy, combat_log, screen=None):
        block = (1 - enemy.reduction / 100)
        if block > 1:
            block = 1
        damage_taken = round(self.power*block)
        if damage_taken < 0:
            damage_taken = 0
        if enemy.over_hp > 0:#over_hp strip
            text = f"Die Bombe ätzt durch {enemy.name}'s Verteidigung"
            combat_log.add(text)
            enemy.over_hp -= self.power
            if enemy.over_hp < 0:
                enemy.over_hp = 0#over_hp strip
        damage_taken = overhp_before_hp(enemy, damage_taken)
        enemy.life -= damage_taken
        text = f"{enemy.name} hat {damage_taken} Schaden erlitten"
        combat_log.add(text)
        impact_marks(screen, 680, 330) # VISUAL
        inflating_circle(screen, pos=(680,280), # VISUAL
                              color=(0,255,0), power=7)
        if damage_taken > 0:
            poison_bubbles(screen)
            Slow(14, 6).buff(enemy)
            Poison(6, 6).buff(enemy)
            text = f"DIe Säure beeinträchtigt {enemy.name}"
            combat_log.add(text)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=2)
class MetallicPotion(Consumable):

    def __init__(self):
        super().__init__("METAL-TRANK",
            10, 1, 320, "", metallic_potion)
        self.tool_tip = f'''
        METAL-TRANK: \n
        Generiert über Zeit Schild
        Für den Helden '''

    def use_item(self, hero, enemy, combat_log, screen=None): 
        text = f'{hero.name} öffnet die Flasche und ein'
        combat_log.add(text)
        text = 'stark beißender Geruch kommt Ihm entgegen'
        combat_log.add(text)
        draw_cross(screen, 720, 620, 50, # VISUAL
                       (150,150,150), (0,0,0))
        hero.over_hp += self.power * 2
        IronMan(self.power, self.power).buff(hero)
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)

@register(type='item', act=3)
@register(type='item', act=2)
class PurgeElixir(Consumable):

    def __init__(self):
        super().__init__("LÄUTERUNGS-ELIXIER",
            5, 2, 330, "", purge_elixir)
        self.update_symbol()
        self.tool_tip = f'''
        LÄUTERUNGS-ELIXIER: \n
        Stellt über Zeit
        {self.power*2} HP und ODEM her \n
        Baut unmittelbar negative Buffs
        Ab und baut über die nächsten 
        Züge weiter negative Buffs ab '''

    def update_symbol(self):
        self.symbol = f"{self.charges}"

    def use_item(self, hero, enemy, combat_log, screen=None):
        text = 'Ein Hauch von Minze und nassem Stein.'
        combat_log.add(text)
        text = 'Ein Schluck. Die Schatten weichen.'
        combat_log.add(text)
        defend_symbol(screen) # VISUAL
        draw_hexagram(screen, (700, 590), 
                    (200, 200, 255), size=30) # VISUAL
        for buff in reversed(hero.buffs):
            if buff.negative_buff is True:
                buff.count_down(hero, 3)
        hero.over_hp += self.power
        Regeneration(self.power, 2).buff(hero)
        Clarity(self.power, 2).buff(hero)
        MeltingNegativeBuffs(2, 3).buff(hero)
        self.charges -= 1
        self.update_symbol()
        if self.charges == 0:
            self._remove(hero)


#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
shuko_claws = 'images/items/gear/shuko_claws.png'
sobi_mask = 'images/items/gear/sobi_mask.png'
item_belt = 'images/items/gear/item_belt.png'
magi_robe = 'images/items/gear/magi_robe.png'
magic_haste_ring = 'images/items/gear/magic_haste_ring.png'
cursed_artefact = 'images/items/gear/cursed_artefact.png'
buckler = 'images/items/gear/buckler.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
back_pack = 'images/items/gear/back_pack.png'
war_bow = 'images/items/gear/war_bow.png'
shield = 'images/items/gear/shield.png'
mage_wand = 'images/items/gear/mage_wand.png'
warden_plate = 'images/items/gear/waechter_panzer.png'
ceremony_dagger = 'images/items/gear/ceremony_dagger.png'
champion_sword = 'images/items/gear/champion_sword.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE


@register(act=2)
class ShukoClaws(Gear):

    def __init__(self):
        super().__init__("SHUKO-KRALLEN", 
                        0, 400, '', shuko_claws)
        self.tool_tip = f'''
        SHUKO-KRALLEN: \n
        Beim Ausrüsten gewährt Helden
        Extraschaden abhängig vom 
        Speed des Helden \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        self.power = 2 + round(hero.speed / 4)#Set power for Item
        hero.inventory.append(self)#only once by equiping
        hero.damage += self.power

    def unequip(self, hero):
        hero.damage -= self.power
        hero.inventory.remove(self)

@register(act=2)
class SobiMask(Gear):

    def __init__(self):
        super().__init__("SOBI-MASKE",
                        8, 390, '', sobi_mask)
        self.tool_tip = f'''
        SOBI-MASKE: \n
        + {self.power} Mental-res. \n
        + {self.power} Dodge \n
        + {self.power} Max-HP \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.mental_reduction += self.power
        hero.dodge += self.power
        hero.max_life += self.power

    def unequip(self, hero):
        hero.max_life -= self.power
        if hero.life > hero.max_life:
            hero.life = hero.max_life
        hero.dodge -= self.power
        hero.mental_reduction -= self.power
        hero.inventory.remove(self)

@register(act=2)
class ItemBelt(Gear):

    def __init__(self):
        super().__init__('PRAKTISCHER GÜRTEL',
                         7, 400, '', item_belt)
        self.item_dodge = self.power
        self.item_spd = self.power
        self.tool_tip = f'''
        PRAKTISCHER GÜRTEL: \n
        + 1 Inventarplatz
        Für Verbauchsgegenstände \n
        Erhöht Dodge und Speed
        Während Itemgebrauchs \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.pocket_size += 1

    def unequip(self, hero):
        hero.pocket_size -= 1
        while not len(hero.pockets) <= hero.pocket_size:
            del hero.pockets[-1]
        hero.inventory.remove(self)

@register(act=2)
class MagiRobe(Gear):

    def __init__(self):
        super().__init__('MAGIER-ROBE',
                         10, 420, '', magi_robe)
        self.tool_tip = f'''
        MAGIER-ROBE: \n
        + {self.power} Magic \n
        + {self.power*3} Max-ODEM \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.magic_power += self.power
        hero.max_mana += self.power * 3

    def unequip(self, hero):
        hero.max_mana -= self.power * 3
        hero.magic_power -= self.power
        hero.inventory.remove(self)

@register(act=2)
class MagicHasteRing(Gear):

    def __init__(self):
        super().__init__('RING DER \n MAGISCHEN EILE',
                         8, 400, '', magic_haste_ring)
        self.tool_tip = f'''
        RING DER MAGISCHEN EILE: \n
        + {self.power} Mental-Res \n
        + {self.power} Speed \n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.mental_reduction += self.power
        hero.speed += self.power

    def unequip(self, hero):
        hero.speed -= self.power
        hero.mental_reduction -= self.power
        hero.inventory.remove(self)

@register(act=2)
class CursedArtefact(Gear):

    def __init__(self):
        super().__init__('VERFLUCHTES \n ARTEFAKT',
                        5, 420, '', cursed_artefact)
        self.execution_10 = True
        self.tool_tip = f'''
        VERFLUCHTES ARTEFAKT: \n
        + {self.power*2} Damage \n
        + {self.power} Speed \n
        - {self.power*2} Armor \n
        Der Gegner wird exekutiert
        Wenn ein phyischer Angriff
        Ihn unter 10% HP bringt\n
        Beim Auflösen + {round(self.xp*0.6)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power * 2
        hero.speed += self.power
        hero.reduction -= self.power * 2

    def unequip(self, hero):
        hero.reduction += self.power * 2
        hero.speed -= self.power
        hero.damage -= self.power * 2
        hero.inventory.remove(self)

@register(act=2)
class Buckler(Gear):

    def __init__(self):
        super().__init__('BEWÄHRTER BUCKLER',
                         5, 440, '', buckler)
        self.defend_mental_reduction = self.power
        self.defend_mana = self.power
        self.active = True
        self.after_combat_effekt = True
        self.tool_tip = f'''
        BEWÄHRTER BUCKLER: \n
        + {self.power} Armor \n
        Beim Verteidigen generiert
        Der Held mehr ODEM
        Und Mental-Res \n
        Einmal pro Kampf:
        Der Held investiert ODEM und
        Schild um seine Kampfkraft
        Zu steigern \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.reduction += self.power

    def unequip(self, hero):
        hero.reduction -= self.power
        hero.inventory.remove(self)

    def use_item(self, hero, enemy, combat_log, screen=None):
        text = f'{hero.name} ändert seine Taktik und nutzt'
        combat_log.add(text)
        text = 'den Schild für offensive Manöver'
        combat_log.add(text)

        if hero.mana > self.power:
            power_up = 10
            hero.mana -= self.power
        elif hero.mana == 0:
            power_up = 2
        else:
            power_up = 5
            hero.mana = 0

        power_up += hero.over_hp
        hero.over_hp = 0
        draw_arrow(screen, 650, 660, color=(150,150,0), reverse=True)
        draw_arrow(screen, 700, 660, color=(250,0,0))

        Empowered(round(power_up / 2), self.power).buff(hero)
        power_up /= 2
        Accuracy(round(power_up / 2), round(power_up / 2)).buff(hero)
        power_up /= 2
        Agile(round(power_up), self.power).buff(hero)
        self.active = False
        self.cool_down = True
        self.extra_dodge = 0
        self.extra_mana = 0

    def after_combat(self, hero):
        if not self.active:
            self.active = True
            self.cool_down = False
            self.extra_dodge = self.power
            self.extra_mana = self.power


#^^^ UNDER 450 XP | obtainable from normal enemies ^^^
        

@register(act=2)
class BackPack(Gear):

    def __init__(self):
        super().__init__('RUCKSACK',
                        2, 580, '', back_pack)
        self.tool_tip = f'''
        RUCKSACK: \n
        + 2 Inventarplätze
        Für Verbauchsgegenstände \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.pocket_size += self.power

    def unequip(self, hero):
        hero.pocket_size -= self.power
        while not len(hero.pockets) <= hero.pocket_size:
            del hero.pockets[-1]
        hero.inventory.remove(self)

@register(act=2)
class WarBow(Gear):
    """Has active ability once usable per battle
    where the hero performs an auto-attack with 2x damage"""
    def __init__(self):
        super().__init__('KRIEGSBOGEN',
                         4, 580, '', war_bow)
        self.spell_cost = 10
        self.active = True
        self.after_combat_effekt = True
        self.tool_tip = f'''
        KRIEGSBOGEN: \n
        + {self.power*2} Damage \n
        + {self.power} Crit \n
        Einmal pro Kampf:
        Kosten mind 10 max 40 ODEM
        Der Held führt einen Angriff
        mit doppeltem Schaden aus \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''

        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power * 2
        hero.critical += self.power

    def unequip(self, hero):
        hero.critical -= self.power
        hero.damage -= self.power * 2
        hero.inventory.remove(self)

    def use_item(self, hero, enemy, combat_log, screen=None):
        if hero.mana >= self.spell_cost and self.active:
            text = f'{hero.name} spannt den den Bogen so weit er kann'
            combat_log.add(text)
            self.active = False
            self.cool_down = True
            hero.mana - self.spell_cost * 4
            if hero.mana < 0:
                hero.mana = 0
            text = f'Der Pfeil zischt in Richtung {enemy.name}'
            combat_log.add(text)
            hero.damage *= 2
            dmg = enemy_block_dodge(hero, enemy, combat_log)
            hero.damage /= 2
            draw_beam(screen, (255,50, 50))
            if dmg:
                impact_marks(screen, 680, 240, 45, (255,100,100))

    def after_combat(self, hero):
        if not self.active:
            self.active = True
            self.cool_down = False

@register(act=2)
class Shield(Gear):
    """Buffs defend move of hero"""
    def __init__(self):
        super().__init__('WÄCHTERSCHILD',
                        10, 580, '', shield)
        self.defend_armor = self.power
        self.defend_shield = round(self.power / 2)
        self.tool_tip = f'''
        WÄCHTERSCHILD: \n
        Beim Verteidigen generiert
        Der Held mehr ARMOR
        und SCHILD \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)

    def unequip(self, hero):
        hero.inventory.remove(self)

@register(act=2)
class HighMageRod(Gear):
    """Changes physical auto-attacks
    to magical auto-attacks"""
    def __init__(self):
        super().__init__('STAB DES \n ZAUBERERS',
                    24, 570, '', mage_wand)
        self.magic_attack = True
        self.tool_tip = f'''
        STAB DES ZAUBERERS: \n
        + {self.power} Magic \n
        + {self.power*2} Max-ODEM \n
        Standart Angriff ist nun
        Ein magischer Angriff \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.magic_power += self.power
        hero.max_mana += self.power * 2

    def unequip(self, hero):
        hero.max_mana -= self.power * 2
        hero.magic_power -= self.power
        hero.inventory.remove(self)

@register(act=2)
class WardenPlate(Gear):
    """If during the fight the current hero.life drops
    below 50%, hero gets hp_shield as big as current self.life"""
    def __init__(self):
        super().__init__('WÄCHTER-PANZER',
                        8, 550, '', warden_plate)
        self.charged = True
        self.after_combat_effekt = True
        self.passive_effekt = True
        self.initial_life = 0
        self.tool_tip = f'''
        WÄCHTER-PANZER: \n
        + {self.power} Armor \n
        Einmal pro Kampf:
        Wenn im Kampf die HP
        Des Helden um 25 % sinkt
        Generiert der Held SCHILD \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.reduction += self.power

    def unequip(self, hero):
        hero.reduction -= self.power
        hero.inventory.remove(self)

    def trigger_passive(self, hero, combat_log):
        if self.initial_life == 0:
            self.initial_life = hero.life
        elif self.charged and hero.life * 1.33 < self.initial_life:
            text = f'{self.name} erwacht zum Leben'
            combat_log.add(text)
            text = f'und hüllt {hero.name} in einen Panzer'
            power = self.initial_life - hero.life + self.power * 2
            hero.over_hp += power
            self.charged = False
            self.cool_down = True

    def after_combat(self, hero):
        self.initial_life = 0
        self.charged = True
        self.cool_down = False

@register(act=2)
class CeremonyDagger(Gear):

    def __init__(self):
        super().__init__('ZEREMONIE-DOLCH',
                        6, 560, '', ceremony_dagger)
        self.execution_15 = True
        self.tool_tip = f'''
        ZEREMONIE-DOLCH: \n
        + {self.power} Damage \n
        + {self.power} Crit \n
        + {self.power} Magic \n
        Der Gegner wird exekutiert
        Wenn ein phyischer Angriff
        Ihn unter 15% HP bringt \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''
        
    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power
        hero.critical += self.power
        hero.magic_power += self.power

    def unequip(self, hero):
        hero.magic_power -= self.power
        hero.critical -= self.power
        hero.damage -= self.power
        hero.inventory.remove(self)

@register(act=2)
class ChampionSword(Gear):
    #heavy boost for normal attacks with minor malus
    def __init__(self):
        super().__init__('SCHWERT DES \n CHAMPION',
                        16, 600, '', champion_sword)
        self.tool_tip = f'''
        SCHWERT DES CHAMPION: \n
        + {self.power} Damage \n
        + {round(self.power/2)} Crit \n
        + {round(self.power/4)} Acc \n
        - {round(self.power/2)} Mental-Res \n
        Beim Auflösen + {round(self.xp*0.65)}
        Magisches Erz (XP) '''

    def equip(self, hero):
        hero.inventory.append(self)
        hero.damage += self.power
        hero.critical += self.power / 2
        hero.accuracy += self.power / 4
        hero.mental_reduction -= self.power / 2
        hero.max_mana -= self.power
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana

    def unequip(self, hero):
        hero.max_mana += self.power
        hero.mental_reduction += self.power / 2
        hero.accuracy -= self.power / 4
        hero.critical -= self.power / 2
        hero.damage -= self.power
        hero.inventory.remove(self)


#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE
act1_reward = 'images/items/act1_reward.png'
tome_strength = 'images/items/tome/tome_strength.png'
tome_technique = 'images/items/tome/tome_technique.png'
tome_precision = 'images/items/tome/tome_precision.png'
tome_magic = 'images/items/tome/tome_magic.png'
tome_speed = 'images/items/tome/tome_speed.png'
#IMAGES LOADED, EVERY ITEM INSTANCE POITNS TO THESE


#BOSSREWARD
class TalismasOfTheRighteous(Consumable):

    def __init__(self):
        super().__init__('TALISMAN DES AUFRICHTIGEN',
                        80, 1, 0, '', act1_reward)
        self.dungeon = True
        self.passive_effekt = True
        self.tool_tip = f'''
        TALISMAN DES AUFRICHTIGEN: \n
        Regeneriert pro Runde
        + {self.charges} HP \n
        Heilt {self.power} HP \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen \n
        Beim Auflösen + 250
        Magisches Erz (XP) '''

    def use_item(self, hero, enemy, combat_log):
        hero.life += self.power
        if hero.life >= hero.max_life:
            hero.life = hero.max_life
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            text = "Du verbrauchst den Talisman"
            combat_log.add(text)
            text = f"+{self.power} HP"
            combat_log.add(text)

    def trigger_passive(self, hero, combat_log):
        hero.life += self.charges
        if hero.life > hero.max_life:
            hero.life = hero.max_life

    def _remove(self, hero):
        try:
            hero.pockets.remove(self)
        except ValueError:
            hero.inventory.remove(self)
        if self.charges > 0:
            hero.xp += 250

@register(type='tome')
class TomeOfStrength(Consumable):

    def __init__(self):
        super().__init__('FOLIANT DER STÄRKE',
                        1, 1, 0, '', tome_strength)
        self.dungeon = True
        self.tome = True
        self.tool_tip = f'''
        FOLIANT DER STÄRKE: \n
        Gewährt dem Helden +{self.power} Damage \n
        Gewährt im Kampf temporär
        zusätzlichen Damage \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen'''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.damage += self.power
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            Empowered(self.power*2, 10).buff(hero)
            text = "Die Weisheit und Stärke"
            combat_log.add(text)
            text = "Der antiken Schriften"
            combat_log.add(text)
            text = f'Geht auf {hero.name} über'
            combat_log.add(text)

@register(type='tome')
class TomeOfTechnnique(Consumable):

    def __init__(self):
        super().__init__('FOLIANT DER TECHNIK',
                        1, 1, 0, '', tome_technique)
        self.dungeon = True
        self.tome = True
        self.tool_tip = f'''
        FOLIANT DER TECHNIK: \n
        Gewährt dem Helden +{self.power} Crit \n
        Gewährt im Kampf temporär
        zusätzlichen Crit \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen'''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.critical += self.power
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            Deadly(self.power*3, 10).buff(hero)
            text = "Die Kunst des rechten Augenblicks"
            combat_log.add(text)
            text = "Und die Hand, die ihn nicht verfehlt"
            combat_log.add(text)
            text = f'{hero.name} wird diese Lektion verinnerlichen'
            combat_log.add(text)

@register(type='tome')
class TomeOfPrecision(Consumable):

    def __init__(self):
        super().__init__('FOLIANT DER PRÄZISION',
                        2, 1, 0, '', tome_precision)
        self.dungeon = True
        self.tome = True
        self.tool_tip = f'''
        FOLIANT DER PRÄZISION: \n
        Gewährt dem Helden +{self.power} Acc \n
        Gewährt im Kampf temporär
        zusätzliche Acc \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen'''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.accuracy += self.power
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            Accuracy(self.power*2, 10).buff(hero)
            text = "Wie ein tiefer See, der Geist"
            combat_log.add(text)
            text = "Wie ein Turmfalke, die Augen"
            combat_log.add(text)
            text = f'{hero.name} fixiert {enemy.name}'
            combat_log.add(text)

@register(type='tome')
class TomeOfMagic(Consumable):

    def __init__(self):
        super().__init__('FOLIANT DER MAGIE',
                        2, 1, 0, '', tome_magic)
        self.dungeon = True
        self.tome = True
        self.tool_tip = f'''
        FOLIANT DER MAGIE: \n
        Gewährt dem Helden +{self.power} Magic \n
        Gewährt im Kampf temporär
        zusätzliche Magic \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen'''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.magic_power += self.power
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            AbilityPower(self.power*3, 10).buff(hero)
            text = "Die Schriften der arkanen Kunst"
            combat_log.add(text)
            text = f"Werden von {hero.name} studiert"
            combat_log.add(text)
            text = f'Seine Macht wächst'
            combat_log.add(text)

@register(type='tome')
class TomeOfSpeed(Consumable):

    def __init__(self):
        super().__init__('FOLIANT DER EILE',
                        2, 1, 0, '', tome_speed)
        self.dungeon = True
        self.tome = True
        self.tool_tip = f'''
        FOLIANT DER EILE: \n
        Gewährt dem Helden +{self.power} Speed \n
        Gewährt im Kampf temporär
        zusätzlichen Speed \n
        Ausserhalb des Kampfes
        mit KLICKEN nutzen'''

    def use_item(self, hero, enemy, combat_log, screen=None):
        hero.speed += self.power
        self.charges -= 1
        if self.charges == 0:
            self._remove(hero)
        if combat_log != None:#For usage in dungeon
            Haste(self.power*3, 10).buff(hero)
            text = f"Es wird {hero.name} offenbar"
            combat_log.add(text)
            text = "Wer zuerst zuschlägt"
            combat_log.add(text)
            text = f'Der wird wahrscheinlich obsiegen'
            combat_log.add(text)