
class Buff:
    
    def __init__(self, name, power, duration):
        self.name = name
        self.power = power
        self.duration = duration
        self.active = False
        self.stun = False
        self.negative_buff = False
    
    def __repr__(self):
        return self.name
    
    def count_down(self, subject, count=1):
        self.duration -= count
        if self.duration <= 0:
            self.debuff(subject)


class Stun(Buff):
    """self.power is int in percent"""
    def __init__(self, power, duration):
        super().__init__("STUN", power, duration)
        self.stun = True
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)


class Fire(Buff):

    def __init__(self, power, duration):
        super().__init__("brand", power, duration)
        self.active = True
        self.negative_buff = True

    def buff(self, enemy):
        enemy.buffs.append(self)

    def debuff(self, enemy):
        enemy.buffs.remove(self)

    def effekt(self, enemy):#deals x-perc of max_life as tick-dmg
        enemy.life -= round(enemy.max_life * self.power / 100)


class IronMan(Buff):

    def __init__(self, power, duration):
        super().__init__('metall', power, duration)
        self.active = True

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)

    def effekt(self, subject):
        subject.over_hp += self.power


class Clarity(Buff):

    def __init__(self, power, duration):
        super().__init__('klarheit', power, duration)
        self.active = True

    def buff(self, hero):
        hero.buffs.append(self)

    def debuff(self, hero):
        hero.buffs.remove(self)

    def effekt(self, hero):
        hero.mana += self.power
        if hero.mana > hero.max_mana:
            hero.mana = hero.max_mana


class AbilityPower(Buff):

    def __init__(self, power, duration):
        super().__init__("Magie+", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.magic_power += self.power

    def debuff(self, subject):
        subject.magic_power -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class AbilityMalus(Buff):

    def __init__(self, power, duration):
        super().__init__("Magie-", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.magic_power -= self.power

    def debuff(self, subject):
        subject.magic_power += self.power
        subject.buffs.remove(self)


class Haste(Buff):

    def __init__(self, power, duration):
        super().__init__('Hast', power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.speed += self.power

    def debuff(self, subject):
        subject.speed -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Slow(Buff):

    def __init__(self, power, duration):
        super().__init__("langsam", power, duration)
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)
        subject.speed -= self.power

    def debuff(self, subject):
        subject.speed += self.power
        subject.buffs.remove(self)


class Regeneration(Buff):

    def __init__(self, power, duration):
        super().__init__('heilung', power, duration)
        self.active = True

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)

    def effekt(self, subject):
        subject.life += self.power
        if subject.life > subject.max_life:
            subject.life = subject.max_life
#+-+-+-+-+-+-+-+
class Poison(Buff):

    def __init__(self, power, duration):
        super().__init__("vergift.", power, duration)
        self.active = True
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)

    def effekt(self, subject):
        subject.life -= self.power
class FireSeal(Buff):

    def __init__(self, power, duration):
        super().__init__("Feuermal", power, duration)
        self.active = True
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)
        
    def effekt(self, subject):
        subject.life -= self.power


class Accuracy(Buff):

    def __init__(self, power, duration):
        super().__init__("präz.", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.accuracy += self.power

    def debuff(self, subject):
        subject.accuracy -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Blinded(Buff):

    def __init__(self, power, duration):
        super().__init__("geblend.", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.accuracy -= self.power

    def debuff(self, subject):
        subject.accuracy += self.power
        subject.buffs.remove(self)


class Empowered(Buff):

    def __init__(self, power, duration):
        super().__init__("gestärkt", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.damage += self.power

    def debuff(self, subject):
        subject.damage -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Weak(Buff):

    def __init__(self, power, duration):
        super().__init__("schwäche", power, duration)
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)
        subject.damage -= self.power
        subject.speed -= self.power

    def debuff(self, subject):
        subject.speed += self.power
        subject.damage += self.power
        subject.buffs.remove(self)


class Deadly(Buff):

    def __init__(self, power, duration):
        super().__init__('tötl.', power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.critical += self.power

    def debuff(self, subject):
        subject.critical -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Unsure(Buff):

    def __init__(self, power, duration):
        super().__init__('unsicher', power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.critical -= self.power

    def debuff(self, subject):
        subject.critical += self.power
        subject.buffs.remove(self)


class Barrier(Buff):

    def __init__(self, power, duration):
        super().__init__('Barriere', power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.mental_reduction += self.power

    def debuff(self, subject):
        subject.mental_reduction -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Shock(Buff):

    def __init__(self, power, duration):
        super().__init__('zermürbt', power, duration)
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)
        subject.mental_reduction -= self.power

    def debuff(self, subject):
        subject.mental_reduction += self.power
        subject.buffs.remove(self)


class Harden(Buff):

    def __init__(self, power, duration):
        super().__init__("Schild", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.reduction += self.power

    def debuff(self, subject):
        subject.reduction -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class Frost(Buff):

    def __init__(self, power, duration):
        super().__init__("Frost", power, duration)
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)
        subject.reduction -= self.power 

    def debuff(self, subject):
        subject.reduction += self.power
        subject.buffs.remove(self)


class Agile(Buff):

    def __init__(self, power, duration):
        super().__init__("agil", power, duration)

    def buff(self, subject):
        subject.buffs.append(self)
        subject.dodge += self.power

    def debuff(self, subject):
        subject.dodge -= self.power
        subject.buffs.remove(self)
#+-+-+-+-+-+-+-+
class MinusDodge(Buff):

    def __init__(self, power, duration):
        super().__init__("träge", power, duration)
        self.negative_buff = True

    def buff(self, subject):
        subject.buffs.append(self)
        subject.dodge -= self.power

    def debuff(self, subject):
        subject.dodge += self.power
        subject.buffs.remove(self)


class MeltingNegativeBuffs(Buff):

    def __init__(self, power, duration):
        super().__init__("Npurge", power, duration)
        self.active = True
        self.negative_buff = None

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)

    def effekt(self, subject):
        for buff in reversed(subject.buffs):
            if buff.negative_buff is True:
                buff.count_down(subject, count=self.power)
#+-+-+-+-+-+-+-+
class MeltingPositiveBuffs(Buff):

    def __init__(self, power, duration):
        super().__init__("Ppurge", power, duration)
        self.negative_buff = None

    def buff(self, subject):
        subject.buffs.append(self)

    def debuff(self, subject):
        subject.buffs.remove(self)

    def effekt(self, subject):
        for buff in reversed(subject.buffs):
            if buff.negative_buff is False:
                buff.count_down(subject, count=self.power)

