import random

import pygame

import abilities

easy_pool,normal_pool,elite_pool,boss_pool=list(),list(),list(),list()
normal_pool_2, elite_pool_2, boss_pool_2 = list(), list(), list()
normal_pool_3, elite_pool_3 = list(), list()


def register(rank='normal', act=1):

    def decorate(enemy):
        
        if rank == 'easy':
            easy_pool.append(enemy)

        elif rank == 'normal' and act==1:
            normal_pool.append(enemy)
        elif rank == 'normal' and act==2:
            normal_pool_2.append(enemy)
        elif rank == 'normal' and act==3:
            normal_pool_3.append(enemy)

        elif rank == 'elite' and act==1:
            elite_pool.append(enemy)
        elif rank == 'elite' and act==2:
            elite_pool_2.append(enemy)
        elif rank == 'elite' and act==3:
            elite_pool_3.append(enemy)

        elif rank == 'boss' and act==1:
            boss_pool.append(enemy)
        elif rank == 'boss' and act==2:
            boss_pool_2.append(enemy)

    return decorate


def random_enemy(hero, stage):

    match stage:
        case 0:
            enemies = easy_pool
        case 1 | 2:
            enemies = normal_pool
        case 4 | 5:
            enemies = normal_pool_2
        case 7 | 8:
            enemies = normal_pool_3

    enemy = random.choice(enemies)
    #no b2b the same enemy
    while enemy is hero.game_state.last_enemy:
        enemy = random.choice(enemies)
    hero.game_state.last_enemy = enemy # saves last enemy 
    hero.game_state.events_in_row = 0 # reset event counter
    hero.game_state.enemy_counter += 1 # increase enemy streak
    return enemy()


def random_elite(hero, stage):

    match stage:
        case 1 | 2:
            enemies = elite_pool
        case 4 | 5:
            enemies = elite_pool_2
        case 7 | 8:
            enemies = elite_pool_3

    enemy = random.choice(enemies)
    #no b2b the same enemy
    while enemy is hero.game_state.last_enemy:
        enemy = random.choice(enemies)
    hero.game_state.last_enemy = enemy # saves last enemy 
    hero.game_state.events_in_row = 0 # reset event counter
    hero.game_state.enemy_counter = 0 # reset enemy counter
    return enemy()


def random_boss(hero, stage):
    
    match stage:
        case 3:
            enemies = boss_pool
        case 6:
            enemies = boss_pool_2
        case 9:
            enemies = ()#FINAL BOSS

    enemy = random.choice(enemies)
    hero.game_state.events_in_row = 0 # reset event counter
    hero.game_state.enemy_counter = 0 # reset enemy counter
    return enemy()


class Enemy:

    def __init__(self, name, life, max_life, damage, speed,
                 image_path,
                 reduction=0, dodge=5, mental_reduction=0,
                 magic_power=0, critical=0, accuracy=0):
        
        self.name = name
        self.life, self.max_life = life, max_life
        self.damage = damage
        self.speed = speed
        self.reduction, self.dodge = reduction, dodge
        self.mental_reduction = mental_reduction
        self.magic_power = magic_power
        self.critical = critical
        self.accuracy = accuracy
        self.boss = False #needed for smoke bomb check
        self.over_hp = int()
        self.buffs = list()

        if image_path != None:
            self.image = pygame.image.load(
                image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (250, 300))
            self.rect = self.image.get_rect()
            self.rect.center = (650, 280)
        else:
            self.image = None
            self.rect = None

        self.font = pygame.font.SysFont(None, 40)

    def blitme(self, screen):
        """Draw enemy sprite at middle position"""
        if self.image != None:
            screen.blit(self.image, self.rect)
        else:
            pass

    def _overhp_over_hp(self, hero, hp_loss):    
        hp_loss -= hero.over_hp
        if hp_loss >= 0:
            hero.over_hp = 0
        else: #when hp_loss negative -> then over_hp > 0
            hero.over_hp = abs(hp_loss)
            hp_loss = 0
        return hp_loss

    def _critical_hit(self, combat_log):
        if random.randint(0, 100) < self.critical:
            text = "KRITISCHER TREFFER!!"
            combat_log.add(text, True)
            crit_factor = 1.5
        else:
            crit_factor = 1
        return crit_factor

    def _evaluate_buffs(self):

        value = int()
        for buff in self.buffs:
            if buff.negative_buff:
                value -= 1
            elif buff.negative_buff == None:
                pass
            else:
                value += 1
        return value

#General Enemy Moves ** General Enemy Moves

    def _basic_attack(self, hero, combat_log):
        magic_number = random.randint(0, 100) + self.accuracy
        if magic_number < hero.dodge:
            text = "Du konntest ausweichen!!!"
            combat_log.add(text)
            abilities.MinusDodge(5, 5).buff(hero)
            return 0 # hp_loss
        else:
            block = min(max(1-hero.reduction/100, 0), 1)
            crit_factor = self._critical_hit(combat_log)
            hp_loss = round(max(self.damage, 0) * crit_factor * block)
            hp_loss = self._overhp_over_hp(hero, hp_loss)
            hero.life -= hp_loss
            text = f"{hero.name} erleidet {hp_loss} Schaden!"
            combat_log.add(text, True)
            return hp_loss

    def _basic_magic(self, hero, combat_log):
        magic_number = random.randint(0, 150)
        if magic_number < hero.dodge:
            text = f"{hero.name} konnte der Magie ausweichen!"
            combat_log.add(text)
            abilities.MinusDodge(5, 5).buff(hero)
            return 0
        else:
            block = min(max(1-hero.mental_reduction/100, 0), 1)
            hp_loss = round(max(self.magic_power, 0) * block)
            hp_loss = self._overhp_over_hp(hero, hp_loss)
            hero.life -= hp_loss
            text = f"{hero.name} erleidet {hp_loss} Zauberschaden!"
            combat_log.add(text, True)
            return hp_loss

    def _mana_burn(self, hero, combat_log):
        magic_number = random.randint(0, 150)
        if magic_number < hero.dodge:
            text = "Du konntest widerstehen."
            combat_log.add(text)
            abilities.MinusDodge(5, 5).buff(hero)
            return 0
        else:
            block = min(max(1-hero.mental_reduction/100, 0), 1)
            mana_loss = round(max(self.magic_power, 0) * block)
            hero.mana -= mana_loss
            if hero.mana <= 0:
                hero.mana = 0
            text = f"{hero.name} verliert {mana_loss} ODEM!"
            combat_log.add(text, True)
            return mana_loss

    def _block(self, power, combat_log):
        self.over_hp += power
        text = f"{self.name} + {power} Schild"
        combat_log.add(text, True)

    def _heal_self(self, power, combat_log):
        self.life += power
        if self.life > self.max_life:
            self.life = self.max_life
        text = f"{self.name} heilt sich +{power}HP."
        combat_log.add(text, True)

    def _life_steal(self, hero, combat_log):
        text = f'Es dürstet {self.name} nach Blut!'
        combat_log.add(text, True)
        malus = round(self.damage * 0.3)
        self.damage - malus
        damage_taken = self._basic_attack(hero, combat_log)
        self.damage + malus
        if damage_taken > 0:
            self._heal_self(damage_taken, combat_log)

    def _stun_attack(self, hero, combat_log, chance, duration):
        text = f'{self.name} holt aus und zielt auf {hero.name}s Kopf'
        combat_log.add(text, True)
        debuff = round(self.damage / 4)
        self.damage -= debuff#75 percent power
        damage_taken = self._basic_attack(hero, combat_log)
        self.damage += debuff
        if damage_taken > 0:
            abilities.Stun(chance, duration).buff(hero)
            text = f'{hero.name} wurde ordentlich erwischt!'
            combat_log.add(text)

    def _stun_magic(self, hero, combat_log, chance, duration):
        text = f'{self.name} bereitet einen mentalen Angriff vor'
        combat_log.add(text, True)
        debuff = round(self.magic_power / 2)
        self.magic_power -= debuff# 50 percent power
        damage_taken = self._basic_magic(hero, combat_log)
        self.magic_power += debuff
        if damage_taken > 0:
            abilities.Stun(chance, duration).buff(hero)
            text = f'Der Verstand von {hero.name} ist beeinträchtigt'
            combat_log.add(text)

    def _throw_rock(self, hero, combat_log):
        text = f"{self.name} greift nach einem Stein"
        combat_log.add(text, True)
        text = f'und wirft Ihn nach {hero.name}'
        combat_log.add(text, True)

        debuff = round(self.power / 4)
        #DEBUFF *** DEBUFF *** DEBUFF
        self.damage -= debuff
        self.accuracy -= 5
        dmg = self._basic_attack(hero, combat_log)
        self.accuracy += 5
        self.damage += debuff
        #REBUFF ** REBUFF *** REBUFF

        if dmg > hero.reduction:
            text = f'{hero.name} wurde ordentlich erwischt'
            combat_log.add(text, True)
            abilities.Weak(debuff, 2).buff(hero)
            abilities.Unsure(debuff, 2).buff(hero)
            abilities.Blinded(debuff, 2).buff(hero)

        elif dmg:
            abilities.Weak(debuff, 1).buff(hero)
            abilities.Unsure(debuff, 1).buff(hero)

    def _multi_strike(self, hero, combat_log, number_strikes=2):
        text = f'{self.name} setzt zu einer Angriffskette an!'
        combat_log.add(text)
        hits = 0
        while hits < number_strikes:
            damage_taken = self._basic_attack(hero, combat_log)
            if damage_taken > 0:
                hits += 1
            else:
                break
        if hits > 0:
            text = f'{hero.name} wurde {hits} mal getroffen!'
        else:
            text = f'{self.name} konnte {hero.name} nichts anhaben!'
        combat_log.add(text)
        return hits

    def _poison_attack(self, hero, combat_log, power, duration):
        """Enemy attacks with 70% force, poison effect by damage > 0"""
        malus = round(self.damage * 0.3)
        self.damage -= malus
        damage_taken = self._basic_attack(hero, combat_log)
        self.damage += malus
        if damage_taken > 0:
            abilities.Poison(power, duration).buff(hero)
            text = f'{hero.name} wurde vergiftet!'
            combat_log.add(text)

    def _illusion(self, combat_log, power, duration):
        text = f"Deine Augen scheinen dich zu trügen"
        combat_log.add(text, True)
        text = 'Das Wesen verschwimmt mit der Umgebung'
        combat_log.add(text, True)
        abilities.Barrier(power * 2, duration).buff(self)
        abilities.Agile(power, duration).buff(self)

    def _fire_seal(self, hero, combat_log, power, duration):
        text = f'{self.name} beschwört ein Feuersiegel'
        combat_log.add(text, True)
        text = f'Auf {hero.name}s Haut'
        combat_log.add(text, True)
        abilities.FireSeal(power, duration).buff(hero)

    def _rage(self, combat_log, power, duration):
        text = f'{self.name} vergießt sein Blut'
        combat_log.add(text, True)
        text = 'Um die eigene Macht zu vergrößen'
        combat_log.add(text, True)
        abilities.Empowered(power, duration).buff(self)
        abilities.Deadly(round(power*2), duration).buff(self)
        self.over_hp += power * 2 - duration
        self.life -= power
        if self.life <= 0:
            self.life = 1

    def _harden_or_burst(self, hero, combat_log):
        if self.life <= self.max_life * 0.2:
            text = f"{self.name} zerberstet in einem lauten Knall!"
            combat_log.add(text, True)
            text = f"{hero.name} kriegt einige Fragmente ab!" 
            combat_log.add(text, True)
            self._basic_attack(hero, combat_log)
            self.life = 0
        else:
            text = "Der Panzer verfestigt sich."
            combat_log.add(text, True)
            abilities.Harden(20, 3).buff(self)

    def _magical_erruption(self, hero, combat_log):
        text = 'Das Wesen strahlt heftig!'
        combat_log.add(text, True)
        text = f'Ein lauter tiefer Knall Fährt durch {hero.name}'
        combat_log.add(text, True)
        text = 'Und erschüttert sein Innerstes'
        combat_log.add(text, True)
        self.magic_power = hero.mana
        dmg = self._basic_magic(hero, combat_log)
        hero.mana -= dmg
        if hero.mana < 0:
            hero.mana = 0
        self.life = 0

    def _dissappear(self, hero, combat_log):
        text = f'{hero.name} versucht {self.name} zu erschlagen'
        combat_log.add(text)
        text = f'jedoch hat {self.name} sich in Luft aufgelöst'
        combat_log.add(text)
        return 'escape'

#General Enemy Moves ** General Enemy Moves

    def decay_over_hp(self):
        if self.over_hp == 1:
            self.over_hp = 0
        else:
            self.over_hp = round(self.over_hp * 0.7)

    def stunned_or_not(self):
        magic_number = random.randint(0, 100)
        for buff in self.buffs:
            if buff.stun and buff.power >= magic_number:
                return True


#IMAGES LOADED, EVERY ENEMY INSTANCE POITNS TO THESE
easy_pool_1 = 'images/akt1_easy_riesenratte.png'
easy_pool_2 = 'images/akt1_easy_grüner_schleim.png'
minion_1 = 'images/akt1_normal_skelett_diener.png'
minion_2 = 'images/akt1_normal_grüner_goblin.png'
minion_3 = 'images/akt1_normal_irrlicht.png'
minion_4 = 'images/akt1_normal_schwarzer_goblin.png'
minion_5 = 'images/akt1_normal_steingolem.png'
minion_6 = 'images/akt1_normal_räuber.png'
minion_7 = 'images/akt1_normal_abenteurer.png'
elite_1 = 'images/akt1_elite_junger_höhlentroll.png'
elite_2 = 'images/akt1_elite_panzer_schildkröte.png'
elite_3 = 'images/akt1_elite_schwarzer_schwertkämpfer.png'
boss_1 = 'images/akt1_boss_infernodämon.png'
#IMAGES LOADED, EVERY ENEMY INSTANCE POITNS TO THESE


@register(rank='easy')
class EasyPool1(Enemy):

    def __init__(self):
        super().__init__("GROSSE RATTE", 33, 33, 17, 11,
                        easy_pool_1 , dodge=7,
                        critical=5)

    def _frenzy(self, combat_log):
        text = f"{self.name} wird schneller."
        combat_log.add(text, True)
        abilities.Haste(2, 4).buff(self)
        self._block(5, combat_log)

    def _random(self, hero, combat_log):
        match random.choice((1, 2, 3)):
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._frenzy(combat_log)
            case 3:
                if self.life * 3 < self.max_life:
                    text = f'{self.name} flüchtet blitzschnell!'
                    combat_log.add(text, True)
                    return 'escape'
                else:
                    text = f'{self.name} ist sich unsicher'
                    combat_log.add(text, True)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                escape = self._random(hero, combat_log)
                return escape
            case 2:
                self._frenzy(combat_log)
            case 3:
                self._basic_attack(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 4 == 2:
            intend, key = "?", 1
        elif random.randint(0, 10) < 4 and self._evaluate_buffs() < 1:
            intend, key = "Buff", 2
        else:
            intend, key = "Atk", 3
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(rank='easy')
class EasyPool2(Enemy):

    def __init__(self):
        super().__init__("MAGISCHER SCHLEIM", 35, 35, 16, 6,
                        easy_pool_2,
                        mental_reduction=10)
        self.over_hp = 5

    def _slime(self, hero, combat_log):
        abilities.Slow(4, 4).buff(hero)
        text = f"{self.name} verschießt Schleim."
        combat_log.add(text, True)
        self._heal_self(4, combat_log)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._slime(hero, combat_log)
            case 2:
                self._block(18, combat_log)
            case 3:
                self._basic_attack(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "Debuff", 1
        elif step == 1:
            intend, key = "Block", 2
        elif random.choice((1, 2)) == 1:
            intend, key = "Atk", 3
        elif step % 2 == 0 and self.life < 10:
            intend, key = "Block", 2
        else:
            intend, key = "Debuff", 1
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 1 *** AKT 1 *** AKT 1 ***

@register()
class Minion1(Enemy):

    def __init__(self):
        super().__init__("SKELETTDIENER", 60, 60, 19, 6,
                         minion_1,
                         critical=5, mental_reduction=10)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._heal_self(7, combat_log)
            case 3:
                text = f"Der {self.name} kanalisiert unheilige Kräfte"
                combat_log.add(text, True)
                abilities.Regeneration(2, 4).buff(self)
            case 4:
                text = f"Der {self.name} scheint nicht zu wissen"
                combat_log.add(text, True)
                text = 'Was es tun soll'
                combat_log.add(text, True)

    def enemy_intend(self, step, hero):
        if step % 2 == 0:
            intend, key = "Atk", 1
        else:
            match random.choice((1, 2, 3)):
                case 1:
                    intend, key = "Heal", 2
                case 2:
                    intend, key = "Buff", 3
                case 3:
                    intend, key = "...", 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion2(Enemy):

    def __init__(self):
        super().__init__("GRÜNER GOBLIN", 38, 38, 21, 10,
                         minion_2)
        self.fullpower = True

    def enemy_ai(self, hero, key, combat_log):
        if self.fullpower and self.life * 2 < self.max_life:
            text = f'Der {self.name} ist eingeschüchtert'
            combat_log.add(text, True)
            self.damage -= 6
            self.speed -= 3
            self.fullpower = False

        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._block(10, combat_log)
            case 3:
                self._rage(combat_log, 5, 4)
            case 4:
                if random.choice((1, 2)):
                    self._basic_attack(hero, combat_log)
                else:
                    self._throw_rock(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "Atk", 1
        elif step == 1:
            intend, key = "Block", 2
        elif random.choice((1, 2, 3, 4)) == 1:
            intend, key = "Buff", 3
        elif step % 3 == 0:
            intend, key = "Block", 2
        else:
            intend, key = "Atk", 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion3(Enemy):

    def __init__(self):
        super().__init__("IRRLICHT", 35, 35, 17, 7,
                        minion_3,
                        reduction = 25, dodge=10, mental_reduction=30,
                        magic_power=7)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._magical_erruption(hero, combat_log)
            case 2:
                text = f"{self.name} wechselt in die Geisterwelt"
                combat_log.add(text, True)
                self._basic_attack(hero, combat_log)
                self.reduction += 25
            case 3:
                text = f"{self.name} entzieht die magische Essenz"
                combat_log.add(text, True)
                text = f"{self.name} materialisiert sich"
                combat_log.add(text, True)
                self._mana_burn(hero, combat_log)
                self.reduction -= 25
            case 4:
                text = f"{hero.name} ist ausgesaugt und nimmt Schaden"
                combat_log.add(text, True)
                text = f"{self.name} materialisiert sich."
                combat_log.add(text, True)
                self._basic_magic(hero, combat_log)
                self.reduction -= 25

    def enemy_intend(self, step, hero):
        if step == 6:
            intend, key = 'Finale', 1
        elif step % 2 == 0:
            intend, key = "Atk", 2
        else:
            if hero.mana > 5 and random.choice((1, 2, 3, 4)) != 1:
                intend, key = "ManaBurn", 3
            else:
                intend, key = "Mag", 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion4(Enemy):

    def __init__(self):
        super().__init__("SCHWARZER GOBLIN", 45, 45, 15, 8,
                        minion_4,
                        mental_reduction=25, dodge=10, 
                        magic_power=24)
        
    def _random(self, hero, combat_log):
        magic_number = random.randint(0, 100)
        if self.life <= 10 and magic_number <= 60:
            special = self._dissappear(hero, combat_log)
            return special
        elif magic_number <= 30:
            self._basic_attack(hero, combat_log)
        elif 50 < magic_number:
            self._illusion(combat_log, 5, 3)
        else:
            self._basic_magic(hero, combat_log)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                text = f"{self.name}'s Kraft wächst weiter."
                combat_log.add(text, True)
                self.damage += 6
                self._block(8, combat_log)
            case 3:
                special = self._random(hero, combat_log)
                return special

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "Atk", 1
        elif step == 1:
            intend, key = "?", 3
        elif step % 3 == 0:
            intend, key = "Pwr+", 2
        elif step % 3 == 1:
            intend, key = "Atk", 1
        else:
            intend, key = "?", 3
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion5(Enemy):

    def __init__(self):
        super().__init__('STEINGOLEM', 55, 55, 17, 5,
                        minion_5,
                        reduction=30, dodge=0)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._harden_or_burst(hero, combat_log)
            case 3:
                self._block(13, combat_log)
            case 4:
                self._stun_attack(hero, combat_log, 20, 3)

    def enemy_intend(self, step, hero):
        if random.choice((1, 2)) == 1:
            intend, key = "Atk", 1
        elif step % 3 == 0:
            intend, key = "Buff", 2
        elif step % 3 == 1:
            intend, key = "Block", 3
        else:
            if self._evaluate_buffs() >= 1:
                intend, key = "Atk", 4
            else:
                intend, key = "Buff", 2
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion6(Enemy):

    def __init__(self):
        super().__init__('RÄUBER', 48, 48, 18, 11,
                        minion_6,
                        reduction=5,
                        critical=2)
        self.heals = 2

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                text = f"{self.name} zieht eine zweite Waffe."
                combat_log.add(text, True)
                self.damage += 5
                self.critical += 5
                self._block(20, combat_log)
            case 2:
                self._block(15, combat_log)
            case 3:
                self._basic_attack(hero, combat_log)
            case 4:
                self._heal_self(20, combat_log)
                self.heals -= 1
            case 5:
                self._multi_strike(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step == 0:
            if hero.damage > 20:
                intend, key = 'Pwr+', 1
            else:
                intend, key = 'Block', 2
        elif step % 2 == 1:
            intend, key = 'Atk', 3
        else:
            if 0 < self.heals and self.life < 15:
                intend, key = 'Heal', 4
            elif random.choice((1, 2, 3, 4)) == 1:
                intend, key = 'Atk+', 5
            else:
                intend, key = 'Block', 2
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register()
class Minion7(Enemy):

    def __init__(self):
        super().__init__('ABENTEURER', 40, 40, 17, 10, 
                        minion_7, 
                        reduction=15, mental_reduction=10,
                        magic_power=12)
        
    def _random(self, hero, combat_log):
        magic_number = random.choice((1, 2, 3, 4))
        if magic_number == 1 and not self.critical:
            self._rage(combat_log, 7, 4)
        elif magic_number == 4 and self.magic_power < 20:
            text = f'Die Augen vom {self.name} beginnnen zu leuchten'
            combat_log.add(text, True)
            abilities.AbilityPower(10, 3).buff(self)
        else:
            if self.damage > self.magic_power + 1:
                self._basic_attack(hero, combat_log)
            else:
                self._basic_magic(hero, combat_log)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._basic_magic(hero, combat_log)
            case 3:
                self._block(self.magic_power, combat_log)
            case 4:
                text = f"{self.name} wechselt seine Strategie."
                combat_log.add(text, True)
                self.speed += 4
                self.dodge += 5
                self._block(8, combat_log)
            case 5:
                self._random(hero, combat_log)

    def enemy_intend(self, step, hero):
        if self.speed < 11 and hero.speed > 10:
            intend, key = 'Pwr+', 4
        elif step % 2 == 0:
            if random.choice((1, 2)) == 1:
                if self.damage > self.magic_power + 1:
                    intend, key = 'Atk', 1
                else:
                    intend, key = 'Mag', 2
            else:
                intend, key = 'Block', 3
        else:
            intend, key = '?', 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 1 *** AKT 1 *** AKT 1 ***

@register(rank='elite')
class Elite1(Enemy):

    def __init__(self):
        super().__init__("JUNGER HÖHLENTROLL", 100, 100, 32, 10,
                        elite_1,
                        reduction=10)
        self.nerfed = False        

    def enemy_ai(self, hero, key, combat_log):
        if self.life < self.max_life * 0.4 and not self.nerfed:
            self.damage -= 12
            self.nerfed = True
            text = f"{self.name} ist schächer geworden"
            combat_log.add(text, True)
        match key:
            case 1:
                text = f"{self.name} schlägt mit Brutalität zu!"
                combat_log.add(text, True)
                self.damage += 14
                self._basic_attack(hero, combat_log)
                self.damage -= 14
            case 2:
                text = f"{self.name} brüllt dich zornig an!"
                combat_log.add(text, True)
                abilities.Weak(7, 3).buff(hero)
            case 3:
                self._basic_attack(hero, combat_log)
            case 4:
                text = f'{self.name} scheint nicht aufzugeben'
                combat_log.add(text, True)
                self._rage(combat_log, 5, 5)

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "Atk+", 1
        elif step == 1:
            intend, key = "Debuff", 2
        elif random.randint(0, 100) <= 65:
            intend, key = "Atk", 3
        elif self.nerfed and self._evaluate_buffs() < 0:
            intend, key = 'Buff', 4
        else:
            intend, key = "Debuff", 2
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(rank='elite')
class Elite2(Enemy):

    def __init__(self):
        super().__init__("PANZER-SCHILDKRÖTE", 180, 180, 21, 5,
                        elite_2,
                        reduction=20, mental_reduction=10, dodge=0)

    def _random(self, hero, combat_log):
        match random.choice((1, 2, 3, 4)):
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._harden_or_burst(hero, combat_log)
            case 3:
                self._block(17, combat_log)
            case 4:
                self.power -= 6
                self._poison_attack(hero, combat_log, 4, 5)
                self.power += 5

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._harden_or_burst(hero, combat_log)
            case 4:
                self._block(17, combat_log)
            case 5:
                self._random(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 4 == 0:
            intend, key = "Atk", 1
        elif step % 4 == 1:
            intend, key = "Buff", 2
        elif step % 4 == 2:
            intend, key = "Block", 4
        else:
            intend, key = "?", 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(rank='elite')
class Elite3(Enemy):

    def __init__(self):
        super().__init__('SCHWERTMEISTER', 150, 150, 21, 13,
                        elite_3,
                        reduction=10, dodge=10,
                        critical=10)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._block(30, combat_log)
            case 2:
                self._basic_attack(hero, combat_log)
            case 3:
                self._illusion(combat_log, 10, 2)
            case 4:
                text = f"{hero.name}'s Kraft schwindet." 
                combat_log.add(text, True)
                abilities.Slow(5, 3).buff(hero)
                abilities.Weak(3, 2).buff(hero)
            case 5:
                self._block(15, combat_log)

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "Block+", 1
        elif step % 3 == 1 or random.choice((1, 2, 3)) == 1:
            intend, key = "Atk", 2
        else:
            if step % 3 == 2:
                intend, key = "BUFF", 3
            elif step % 3 == 1:
                intend, key = "DEBUFF", 4
            elif step % 3 == 0:
                intend, key = "Block", 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 1 *** AKT 1 *** AKT 1 ***

@register(rank='boss')
class Boss1(Enemy):

    def __init__(self):
        super().__init__("INFERNO-DÄMON", 330, 330, 12, 12,
                        boss_1,
                        reduction=10, dodge=10, mental_reduction=10,
                        magic_power=6)
        self.boss = True#needed for smoke bomb check

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                text = f"{self.name} ist erwacht!"
                combat_log.add(text, True)
            case 2:
                self._fire_seal(hero, combat_log, 5, 4)
            case 3:
                text = f"{self.name} holt zum Schlag aus!"
                combat_log.add(text, True)
                self._basic_attack(hero, combat_log)
            case 4:
                text = f"{self.name} schleudert einen Feuerpfeil!"
                combat_log.add(text, True)
                self._basic_magic(hero, combat_log)
            case 5:
                text = f"Die Macht von {self.name} erhöht sich."
                combat_log.add(text, True)
                self.damage += 6

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = "zz..", 1
        elif step % 4 == 1:
            intend, key = "DEBUFF+", 2
        elif step % 4 == 2:
            intend, key = "Atk", 3
        elif step % 4 == 3:
            intend, key = "Mag", 4
        elif step % 4 == 0:
            intend, key = "Pwr+", 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key


#IMAGES LOADED, EVERY ENEMY INSTANCE POINTS TO THESE
kirgo = 'images/kirgo.png'
act2_minion_1 = 'images/untoter_krieger.png'
act2_minion_2 = 'images/waechter_golem.png'
act2_minion_3 = 'images/dschinn.png'
act2_minion_4 = 'images/attentaeter.png'
act2_minion_5 = 'images/magischer_zauberbrecher.png'
act2_minion_6 = 'images/kultist.png'
act2_minion_7 = 'images/garnison_soldat.png'
act2_elite_1 = 'images/riesen_zyklop.png'
act2_elite_2 = 'images/abom.png'
act2_elite_3 = 'images/blue_wizard.png'
karim = 'images/karim.png'
act2_boss_1 = 'images/master_earth_bender.png'
#IMAGES LOADED, EVERY ENEMY INSTANCE POINTS TO THESE


class EventMinionKirgo(Enemy):

    def __init__(self):
        super().__init__('Kirgo', 80, 80, 25, 12,
                         kirgo,
                         reduction=20)
        self.heal_used = False

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._block(20, combat_log)
            case 2:
                self._heal_self(40, combat_log)
                self.heal_used = True
            case 3:
                if random.choice((1, 2, 3)) == 1:
                    self._poison_attack(hero, combat_log, 8, 4)
                else:
                    self._basic_attack(hero, combat_log)
            case 4:
                if random.choice((1, 2)) == 1:
                    abilities.Agile(10, 5).buff(self)
                    text = f'{self.name}s Agilität erhöht sich'
                    combat_log.add(text, True)
                else:
                    abilities.Harden(20, 5).buff(self)
                    text = f'{self.name}s Verteidigung erhöht sich'
                    combat_log.add(text, True)

    def enemy_intend(self, step, hero):
        cutoff = self.life < self.max_life / 3
        if cutoff and not self.over_hp:
            intend, key = 'Block', 1
        elif cutoff and not self.heal_used:
            intend, key = 'Heal', 2
        elif step % 2 == 1:
            intend, key = 'Atk', 3
        elif step % 2 == 0:
            intend, key = 'Buff', 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 2 *** AKT 2 *** AKT 2 ***

@register(act=2)
class Minion1Act2(Enemy):

    def __init__(self):
        super().__init__("UNTOTER KRIEGER", 80, 80, 22, 10,
                        act2_minion_1, 
                        reduction=15,
                        magic_power=10, critical=10)
        
    def _random(self, hero, combat_log):
        match random.choice((1, 2, 3)):
            case 1:
                self._basic_attack(hero, combat_log)
            case 2:
                self._life_steal(hero, combat_log)
            case 3:
                text = f"{self.name} steht regungslos da" 
                combat_log.add(text, True)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._heal_self(self.magic_power*2, combat_log)
            case 2:
                self._basic_attack(hero, combat_log)
            case 3:
                self._mana_burn(hero, combat_log)
            case 4:
                self._random(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 3 == 0:
            if self.life < self.max_life * 0.4:
                intend, key = 'Heal', 1
            else:
                intend, key = 'Manaburn', 3
        elif step % 3 == 1:
            intend, key = 'Atk', 2
        elif step % 3 == 2:
            intend, key = '?', 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion2Act2(Enemy):

    def __init__(self):
        super().__init__('WÄCHTER GOLEM', 110, 110, 21, 8, 
                         act2_minion_2, 
                         reduction=25, mental_reduction=15, dodge=0,
                         magic_power=40)

    def _random(self, hero, combat_log):
        if random.choice((1, 2)) == 1:
            self._basic_attack(hero, combat_log)
        else:
            abilities.Harden(20, 4).buff(self)
            abilities.Barrier(20, 4).buff(self)
            text = f'Die Verteidigung des {self.name} erhöht sich'
            combat_log.add(text, True)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._block(50, combat_log)
                text = f'Der {self.name} wirkt unzerstörbar!'
                combat_log.add(text, True)
            case 2:
                self._random(hero, combat_log)
            case 3:
                text = f'{hero.name} schaut in gleißendes Licht!'
                combat_log.add(text, True)
                self._basic_magic(hero, combat_log)
            case 4:
                self._basic_attack(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = 'Block+', 1
        elif step % 2 == 1:
            intend, key = '?', 2
        else:
            if hero.life > hero.max_life * 0.8:
                intend, key = 'Mag+', 3
            else:
                if random.randint(0, 8) == 8:
                    intend, key = 'Mag+', 3
                else:
                    intend, key = 'Atk', 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion3Act2(Enemy):

    def __init__(self):
        super().__init__('Dschinn', 67, 67, 15, 13,
                        act2_minion_3,
                        reduction=10, dodge=20 ,mental_reduction=30,
                        magic_power=24)
        abilities.Barrier(20, 1).buff(self)
        abilities.Agile(10, 1).buff(self)

    def _random(self, hero, combat_log):
        match random.randint(1, 4):
            case 1:
                self._basic_magic(hero, combat_log)
            case 2:
                text = 'Das Geistwesen verschwimmt mit der Umgebung'
                combat_log.add(text, True)
                abilities.Barrier(self.magic_power, 5).buff(self)
                abilities.Agile(round(self.magic_power/2), 4).buff(self)
            case 3:
                self._block(self.magic_power, combat_log)
            case 4:
                text = f'Der starre Blick des {self.name}s'
                combat_log.add(text, True)
                text = 'verursacht Schmerzen im ganzen Körper'
                combat_log.add(text, True)
                hero.life -= 5

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._random(hero, combat_log)
            case 2:
                self._basic_attack(hero, combat_log)
            case 3:
                self._basic_magic(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 2 == 0:
            intend, key = '?', 1
        else:
            if random.choice((1, 2)) == 1:
                intend, key = 'Atk', 2
            else:
                intend, key = 'Mag', 3
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion4Act2(Enemy):

    def __init__(self):
        super().__init__('Attentäter', 60, 60, 24, 20,
                        act2_minion_4,
                        reduction=5, dodge=15 ,mental_reduction=5,
                        magic_power=20, critical=15)
        self.bomb_prepared = False
        self.projectiles = 2

    def _bomb(self, hero, combat_log):
        if self.bomb_prepared:
            text = f'Der {self.name} wirft ein Gefäß nach dir!'
            combat_log.add(text, True)
            text = 'KABUMM!!!'
            combat_log.add(text, True)
            self._basic_attack(hero, combat_log)
            self._basic_magic(hero, combat_log)
            self.bomb_prepared = False
        else:
            text = f'Der {self.name} greift nach etwas im seiner Tasche'
            combat_log.add(text, True)
            abilities.Agile(5, 1).buff(self)
            self.bomb_prepared = True

    def _frost_scroll(self, hero, combat_log):
        text = f'Der {self.name} zieht einen Eispfeil aus der Spruchrolle'
        combat_log.add(text, True)
        damage_taken = self._basic_magic(hero, combat_log)
        if damage_taken > 5:
            text = 'Du wurdest vereist'
            combat_log.add(text, True)
            abilities.Frost(6, 5).buff(hero)
            self.projectiles -= 1

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                text = f'Der {self.name} fixiert {hero.name}'
                combat_log.add(text, True)
                text = 'Mit seinen Augen'
                combat_log.add(text, True)
                abilities.Accuracy(5, 4).buff(self)
                self._block(round(self.magic_power / 2), combat_log)
            case 2:
                self._block(self.magic_power, combat_log)
            case 3:
                self._basic_attack(hero, combat_log)
            case 4 | 5:
                self._bomb(hero, combat_log)
            case 6:
                self._frost_scroll(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 2 == 0:
            if hero.dodge - self.accuracy > 10:
                intend, key = 'Buff', 1
            elif hero.life + hero.over_hp > self.life + self.over_hp:
                intend, key = 'Block', 2
            else:
                intend, key = 'Atk', 3
        elif step % 2 == 1:
            if self.projectiles > 0 and random.choice((1, 2, 3)) in (1, 2):
                intend, key = 'Mag', 6
            else:
                if self.bomb_prepared:
                        intend, key = 'Atk+', 4
                else:
                    intend, key = '...', 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion5Act2(Enemy):

    def __init__(self):
        super().__init__('Magischer Zauberbrecher', 94, 94, 25, 13,
                         act2_minion_5,
                         reduction=28, dodge=0, mental_reduction=35,
                         magic_power=16)
        self.life_last_turn = self.life
        
    def _devine_intervention(self, hero, combat_log):
        if self.life_last_turn - self.life > 39:
            text = f'Der Erbauer unterstützt {self.name}'
            combat_log.add(text, True)
            self._heal_self(self.magic_power, combat_log)
            self._block(self.magic_power, combat_log)
        else:
            text = f'{self.name} erbittet'
            combat_log.add(text, True)
            text = 'die Unterstützung des Erbauers'
            combat_log.add(text, True)
            if hero.magic_power > 0:
                abilities.Barrier(25, 3).buff(self)
            else:
                abilities.Harden(25, 3).buff(self)
        self.life_last_turn = self.life

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._devine_intervention(hero, combat_log)
            case 2:
                self._mana_burn(hero, combat_log)
            case 3:
                self._basic_magic(hero, combat_log)
            case 4:
                self._basic_attack(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 3 == 0:
            intend, key = 'Buff / Buff+', 1
        elif step % 3 == 1 and hero.mana + hero.magic_power > 100:
            intend, key = 'ManaBurn', 2
        elif hero.reduction >= 30:
            intend, key = 'Mag', 3
        else:
            intend, key = 'Atk', 4
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion6Act2(Enemy):

    def __init__(self):
        super().__init__('Kultist', 58, 58, 15, 15,
                        act2_minion_6,
                        reduction=0, dodge=10, mental_reduction=30,
                        magic_power=25, critical=5)
        
    def _random(self, hero, combat_log):
        magic_number =random.choice((1, 2, 3, 4))
        if magic_number == 1:
            self._basic_attack(hero, combat_log)
        elif magic_number == 2:
            self._basic_magic(hero, combat_log)
        elif magic_number == 3:
            text = f'{self.name} verflucht {hero.name}'
            combat_log.add(text, True)
            abilities.MinusDodge(10, 6).buff(hero)
        else:
            self._fire_seal(hero, combat_log, 5, 4)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                 self._stun_magic(hero, combat_log, 33, 3)
            case 2:
                self._fire_seal(hero, combat_log, 5, 4)
            case 3:
                self._basic_magic(hero, combat_log)
            case 4:
                self._life_steal(hero, combat_log)
            case 5:
                self._random(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 4 == 0:
            intend, key = 'Mag+', 1
        elif step % 4 == 1:
            intend, key = 'Debuff', 2
        elif step % 4 == 2:
            if random.choice((1, 2)) == 1:
                intend, key = 'Mag', 3
            else:
                intend, key = 'Atk+', 4
        elif step % 4 == 3:
            intend, key = '?', 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(act=2)
class Minion7Act2(Enemy):

    def __init__(self):
        super().__init__('Garnisons-Soldat', 90, 90, 20, 16,
                        act2_minion_7,
                        reduction=30, dodge=7, mental_reduction=10,
                        critical=5)

    def soldier_discipline(self, combat_log):
        abilities.Harden(40, 2).buff(self)
        abilities.Deadly(20, 4).buff(self)
        abilities.Accuracy(10, 6).buff(self)
        text = f'{self.name} ist ein disziplinierter Kämpfer'
        combat_log.add(text, True)
        text = 'und nimmt eine stabile Haltung ein'
        combat_log.add(text, True)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._stun_attack(hero, combat_log, 40, 4)
            case 2:
                self._basic_attack(hero, combat_log)
            case 3:
                self._multi_strike(hero, combat_log, 3)
            case 4:
                self._block(random.randint(10, 18), combat_log)
            case 5:
                self.soldier_discipline(combat_log)
            case 6:
                abilities.Weak(7, 5).buff(hero)
                text = f'{self.name} nutzt unfaire Tricks im Kampf'
                combat_log.add(text, True)
                text = f"{hero.name}'s Kampffähigkeit wurde geschmälert"
                combat_log.add(text, True)

    def enemy_intend(self, step, hero):
        if step % 3 == 0:
            if random.randint(0, 20) < 5:
                intend, key = 'Atk+', 1
            else:
                intend, key = 'Atk', 2
        elif step % 3 == 1:
            if random.randint(0, 20) < 5 and hero.life * 3 < hero.max_life:
                intend, key = 'Atk+', 3
            else:
                intend, key = 'Block', 4
        elif step % 3 == 2:
            if random.randint(0, 20) < 9 and self.life < hero.life:
                intend, key = 'Buff+', 5
            else:
                intend, key = 'Debuff', 6
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 2 *** AKT 2 *** AKT 2 ***

class EventEliteKarim(Enemy):

    def __init__(self):
        super().__init__('Karim', 115, 115, 29, 11,
                         karim,
                         reduction=20, mental_reduction=10, 
                         critical=8)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                text = f'{self.name} hält inne und schätzt'
                combat_log.add(text, True)
                text = f'{hero.name} genau ein'
                combat_log.add(text, True)
                abilities.Accuracy(10, 6).buff(self)
            case 2:
                self._poison_attack(hero, combat_log, 8, 4)
            case 3:
                self._stun_attack(hero, combat_log, 25, 5)
            case 4:
                self._block(12, combat_log)
            case 5:
                self._basic_attack(hero, combat_log)

    def enemy_intend(self, step, hero):
        if hero.dodge > 5 and not self.accuracy:
            intend, key = 'Buff', 1
        elif step % 3 == 0:
            intend, key = 'Atk+', 2
        elif step % 3 == 1:
            if random.choice((1, 2, 3)) == 1:
                intend, key = 'Atk+', 3
            else:
                intend, key = 'Block', 4
        elif step % 3 == 2:
            intend, key = 'Atk', 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 2 *** AKT 2 *** AKT 2 ***

@register(rank='elite', act=2)
class Elite1Act2(Enemy):

    def __init__(self):
        super().__init__('Riesen-Zyklop', 165, 165, 36, 16,
                        act2_elite_1,
                        reduction=20, dodge=12, mental_reduction=10,
                        critical=10)

    def _giant_strength(self, hero, combat_log):
        text = f'{self.name} baut sich vor {hero.name} auf'
        combat_log.add(text, True)
        text = 'und spannt die Muskeln an'
        combat_log.add(text, True)
        self._heal_self(12, combat_log)
        abilities.Deadly(12, 3)

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                self._giant_strength(hero, combat_log)
            case 2 | 4:
                self._stun_attack(hero, combat_log, self.critical, 3)
            case 3 | 6:
                self._basic_attack(hero, combat_log)
            case 5:
                text = f'Der {self.name} schaut höhnisch'
                combat_log.add(text, True)
                text = f'auf {hero.name} hinab.'
                combat_log.add(text, True)

    def enemy_intend(self, step, hero):
        if step % 3 == 0:
            if hero.reduction > self.critical:
                intend, key = 'Buff+', 1
            else:
                intend, key = 'Atk+', 2
        elif step % 3 == 1:
            intend, key = 'Atk', 3
        elif step % 3 == 2:
            if hero.life > self.life * 2:
                intend, key = 'Atk+', 4
            elif hero.life * 2 < self.life and self.life > self.max_life / 4:
                intend, key = '...', 5
            else:
                intend, key = 'Atk', 6
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(rank='elite', act=2)
class Elite2Act2(Enemy):

    def __init__(self):
        super().__init__('Abscheulichkeit', 280, 280, 28, 14,
                        act2_elite_2,
                        dodge=0,
                        critical=6)

    def _random(self, hero, combat_log):
        if self.life > self.max_life * 0.8:
            if random.choice((1, 2)) == 1:
                self._basic_attack(hero, combat_log)
            else:
                text = f'Die {self.name} verströhmt giftiges Gas'
                combat_log.add(text, True)
                abilities.Poison(3, 9).buff(hero)
        elif self.life > self.max_life * 0.6:
            if random.choice((1, 2)) == 1:
                self._poison_attack(hero, combat_log, 5, 5)
            else:
                text = f"Die Gase vernebeln {hero.name}'s Verstand"
                combat_log.add(text, True)
                abilities.Slow(7, 7).buff(hero)
        elif self.life > self.max_life * 0.4:
            if random.choice((1, 2)) == 1:
                self._life_steal(hero, combat_log)
            else:
                self._basic_attack(hero, combat_log)
        else:
            if random.choice((1, 2)) == 1:
                self._heal_self(40, combat_log)
            else:
                self.accuracy -= 5
                self._multi_strike(hero, combat_log)
                self.accuracy += 5

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 2:
                self._basic_attack(hero, combat_log)
            case 4:
                self._block(20, combat_log)
            case 1 | 3 | 5:
                self._random(hero, combat_log)

    def enemy_intend(self, step, hero):
        if step % 5 == 0:
            intend, key = '?', 1
        elif step % 5 == 1:
            intend, key = 'Atk', 2
        elif step % 5 == 2:
            intend, key = '?', 3
        elif step % 5 == 3:
            intend, key = 'Block', 4
        elif step % 5 == 4:
            intend, key = '?', 5
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

@register(rank='elite', act=2)
class Elite3Act2(Enemy):

    def __init__(self):
        super().__init__('Erfahrener Magier', 140, 140, 10, 15,
                        act2_elite_3,
                        reduction=10, mental_reduction=35,
                        magic_power=25)
        self.power_block = True

    def enemy_ai(self, hero, key, combat_log):
        match key:
            case 1:
                text = '"Deine Reise endet nun hier"'
                combat_log.add(text, True)
                text = f'{self.name} bereitet sich auf den Kampf vor'
                combat_log.add(text, True)
                abilities.AbilityPower(18, 5).buff(self)
            case 2:
                if self.power_block:
                    self._block(self.magic_power * 2, combat_log)
                    self.power_block = False
                else:
                    self._block(self.magic_power, combat_log)
            case 3:
                self._basic_magic(hero, combat_log)
            case 4:
                text = '"Es ist noch nicht vorbei.."'
                combat_log.add(text, True)
                abilities.AbilityPower(11, 4).buff(self)
            case 5:
                self._heal_self(self.magic_power, combat_log)
            case 6:
                text = "Die Augen des Magier beginnen zu leuchten"
                combat_log.add(text, True)
                text = f'{self.name} spricht die Phrasen'
                combat_log.add(text, True)
                text = 'Einer uralten antiken Sprache'
                combat_log.add(text, True)
                special = self._dissappear(hero, combat_log)
                return special

    def enemy_intend(self, step, hero):
        if step == 0:
            intend, key = 'Buff+', 1
        elif step == 1:
            intend, key = 'Block+', 2
        elif self.life > 100:
            if step % 2 == 0:
                intend, key = 'Mag', 3
            else:
                intend, key = 'Buff', 4
        elif self.life > 50:
            if step % 3 == 0:
                intend, key = 'Mag', 3
            elif step % 3 == 1:
                intend, key = 'Block', 2
            else:
                intend, key = 'Buff', 4
        else:
            if random.choice((1, 2)) == 1:
                intend, key = 'Heal', 5
            else:
                intend, key = 'Escape', 6
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key

#*** AKT 2 *** AKT 2 *** AKT 2 ***

@register(rank='boss', act=2)
class Boss1Act2(Enemy):

    def __init__(self):
        super().__init__('MEISTER-ERDBÄNDIGER', 600, 600, 25, 20,
                        act2_boss_1,
                        reduction=20, dodge=12, mental_reduction=15,
                        critical=10, magic_power=20)
        self.boss = True #needed for smoke bomb check
        self.life_last_turn = self.life

    def enemy_ai(self, hero, key, combat_log):
        power_mod = self.life_last_turn - self.life
        if power_mod < 10:
            power_mod = 10
        elif power_mod > 35:
            text = f"{self.name}'s Macht ist gerade gewaltig!"
            combat_log.add(text, True)
        match key:
            case 1:
                self._life_steal(hero, combat_log)
            case 2:
                block = self.magic_power + power_mod
                self._block(block, combat_log)
            case 3:
                self._multi_strike(hero, combat_log)
            case 4:
                self._block(power_mod, combat_log)
            case 5:
                self._stun_attack(hero, combat_log, power_mod, 3)
            case 6:
                text = 'Erde, Staub, Gestein wirbeln umher'
                combat_log.add(text, True)
                text = f'und umgeben den {self.name}'
                combat_log.add(text, True)
                mod = round(power_mod / 2)
                abilities.Accuracy(mod, 2).buff(self)
                abilities.Empowered(mod, 3).buff(self)
        self.life_last_turn = self.life

    def enemy_intend(self, step, hero):
        if random.choice((1, 2, 3, 4, 5)) == 5:
            if self.life < self.max_life * 0.25:
                intend, key = 'Atk+', 1
            else:
                intend, key = 'Block+', 2
        else:
            if step % 3 == 0:
                intend, key = 'multi Atk', 3
            elif step % 3 == 1:
                intend, key = 'Block', 4
            elif step % 3 == 2:
                if random.choice((1, 2)) == 1:
                    intend, key = 'Atk+', 5
                else:
                    intend, key = 'Buff', 6
        text = self.font.render(intend, True, (0, 0, 0))
        return text, key


#IMAGES LOADED, EVERY ENEMY INSTANCE POINTS TO THESE

#IMAGES LOADED, EVERY ENEMY INSTANCE POINTS TO THESE

