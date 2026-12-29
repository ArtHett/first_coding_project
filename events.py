from time import sleep
import random

import pygame

import world, buttons_clog, combat

act_1_pool, act_2_pool, act_3_pool = list(), list(), list()


def register(act=0):

    def decorate(event):

        match act:
            case 1:
                act_1_pool.append(event)
            case 2:
                act_2_pool.append(event)
            case 3:
                act_3_pool.append(event)
        return event
    
    return decorate


def start_event(hero, stage, screen):

    match stage:
        case 0: #START ITEM
            event = event_0
            #increases eventStreak
            hero.game_state.events_in_row += 1
            hero.game_state.enemy_counter = 0 # reset
            event(hero, stage, screen)
            return False

        case 1 | 2:
            events = act_1_pool

        case 4 | 5:
            events = act_2_pool

        case 7 | 8:
            events = act_3_pool

    if hero.game_state.events_in_row == 1 and random.choice((1,2,3,4,5)) == 1:
        return True
    elif hero.game_state.events_in_row > 1 and random.choice((1,2)) == 1:
        return True
    else:
        event = random.choice(events)
        while event in hero.game_state.last_events:
            event = random.choice(events)
        hero.game_state.last_events.append(event)
        hero.game_state.events_in_row += 1
        hero.game_state.enemy_counter = 0 # reset
        merchant = event(hero, stage, screen)
        if merchant == 'merchant':
            return merchant
        return False


def event_get_item(hero, item, screen):

    screen.fill((100, 100, 100))
    pygame.display.flip(), sleep(1)
    font = pygame.font.SysFont(None, 28)
    y = 100
    world.get_item(hero, item, screen, font, y)


def construct_intro(hero, intro, screen):

    screen.fill((255, 255, 0))
    combat.hero_interface(hero, screen)
    font = pygame.font.SysFont(None, 28)
    y = 100

    for i in intro:
         
        text = font.render(i, True, (0, 0, 0))
        screen.blit(text, (100, y))
        y += 32
        pygame.display.flip()
        sleep(2)


def standard_event_constructor(hero, intro, answers, screen):
    
    construct_intro(hero, intro, screen)
    buttons = buttons_clog.display_answers(answers)
    sleep(1.5), pygame.display.flip()
    y = 100

    return buttons, y


def display_outro(hero, raw_text, y, screen):

    font = pygame.font.SysFont(None, 28)
    text = font.render(raw_text, True, (0, 0, 0))
    screen.blit(text, (100, y))
    pygame.display.flip(), sleep(1.8)
    y += 32
    return y


def block_of_outro(hero, block_text, y, screen):
    '''Takes a list of strings and displays them with display_outro()'''
    combat.hero_interface(hero, screen)
    for raw_text in block_text:
        y = display_outro(hero, raw_text, y, screen)
    return y


#*** --- *** --- *** --- *** --- ***

#*** --- *** --- *** --- *** --- ***


@register(act=3)
@register(act=2)
@register(act=1)
def no_event(hero, stage, screen):

    if stage < 4:
        location = 'Einöden'
    elif stage < 7:
        location = 'Garnisonstadt'
    else:
        location = 'alten Katakomben'

    start = f'{hero.name} wandert durch die {location}'
    a = 'Stunde um Stunde die vergeht'
    b = 'Die Sonne am Himmel sich bewegt und dreht'
    c = 'Die Füße müde und geschunden'
    d = 'Hunger und Erschöpfung noch lange nicht überwunden'
    e = f'Doch {hero.name} marschiert weiter trotz Qual,'
    f = 'Denn er hat keine andere Wahl'

    intro = [start, a, b, c, d, e, f]

    standard_event_constructor(hero, intro, None, screen)

@register(act=2)
@register(act=1)
def positive_no_event_1(hero, stage, screen):

    if stage < 4:
        scenery = 'Der Wind über die Hügel fegt'
    elif stage < 7:
        scenery = 'Das Treiben der Gassen sich regt'

    start = 'Die Beine schwer, der Blick gesenkt'
    a = f'{hero.name} die Zeit mit Übung fängt'
    b = 'Ein Stein, ein Stock, ein alter Schild'
    c = 'Die Technik noch nicht ausgereift und wild'
    d = 'Die Muskeln brennen, der Atem geht'
    e = scenery
    f = 'Doch mit jedem Schritt die Kraft besteht'
    g = 'Was müd begann, wird nun zur Kunst'
    h = 'Aus Schweiß und Willen wächst die Zunft'
    i = f'[{hero.name} + 1 Damage]'

    intro = [start, a, b, c, d, e, f, g, h, i]

    standard_event_constructor(hero, intro, None, screen)

    hero.damage += 1

@register(act=3)
@register(act=2)
@register(act=1)
def negative_no_event_1(hero, stage, screen):

    if stage < 4:
        scenery = 'ein Strauch voller Beeren, doch die Früchte sind faul'
        hero.life -= 5
    elif stage < 7:
        scenery = 'ein Kanten Brot vom Markt, doch er ist längst vertrocknet'
        hero.life -= 8
    else:
        scenery = 'ein alter Sack voll Wurzeln, doch sie sind vermodert'
        hero.life -= 18

    start = 'Der Magen knurrt, die Vorräte sind leer'
    a = 'Die letzte Ration ist lange schon her'
    b = scenery
    c = 'Ein Stein am Wegrand, ein falscher Tritt'
    d = 'Die Hand geschunden, der Schritt geht nicht mit'
    e = 'Ein Biss hinein – und der Hunger wird nicht gestillt'
    f = 'Ein alter Kanten Brot, der die Zähne zerreißt'
    g = f'Doch {hero.name} beißt die Zähne zusammen'
    h = 'Und lässt sich von Hunger und Schrammen nicht verdammen'

    intro = [start, a, b, c, d, e, f, g, h]

    standard_event_constructor(hero, intro, None, screen)

    if hero.life <= 0:
        hero.life = 1

@register(act=3)
@register(act=2)
@register(act=1)
def wandering_merchant(hero, stage, screen):

    start = f'In der Ferne erblickt {hero.name}'
    a = 'den zarten bekannten goldenen Schimmer'
    b = 'des fahrenden Händlers!'
    c = f'Mit Freude marschiert {hero.name} dort hin'

    intro = [start, a, b, c]

    construct_intro(hero, intro, screen), sleep(2)

    return 'merchant'

def event_0(hero, stage, screen):
    
    start = "Du kannst einen Gegenstand an dich nehmen."
    a = "Wähle mit Bedacht."

    intro = [start, a]

    potion = world.Item1()
    item_1 = world.random_gear(stage)
    item_2 = world.random_gear(stage)
    while item_1.name == item_2.name:
        item_2 = world.random_gear(stage)
    ability = random.choice(combat.spells_act_1)
    spell = ability()

    item_1_strong, item_1_cost = bool(), str()
    if item_1.xp > 150:
        item_1_strong, item_1_cost = True, '  -10 Spd, -1 Damage'

    item_2_strong, item_2_cost = bool(), str()
    if item_2.xp > 150:
        item_2_strong, item_2_cost = True, '  -10 Spd, -1 Damage'

    spell_cost = '-10 Max-HP, -10 Max-ODEM'

    choice_1 = (f"{potion.name} + 100XP")
    choice_2 = (f"{item_1.name}" + item_1_cost)
    choice_3 = (f"{item_2.name}" + item_2_cost)
    choice_4 = (f"{spell.name} " + spell_cost)

    answers = [choice_1, choice_2, choice_3, choice_4]

    buttons,_=standard_event_constructor(hero,intro,answers,screen)

    choice = buttons_clog.display_answers_clicked(buttons, screen)
    match choice:
        case 1:
            hero.xp += 100
            event_get_item(hero, potion, screen)
        case 2:
            if item_1_strong:
                hero.speed -= 10
                hero.damage -= 1
            event_get_item(hero, item_1, screen)
        case 3:
            if item_2_strong:
                hero.speed -= 10
                hero.damage -= 1
            event_get_item(hero, item_2, screen)
        case 4:
            hero.max_life -= 10
            if hero.life > hero.max_life:
                hero.life = hero.max_life
            hero.max_mana -= 10
            if hero.mana > hero.max_mana:
                hero.mana = hero.max_mana
            combat.abilities_from_events(hero, spell, screen)
    return None


#*** --- *** --- *** --- *** --- ***

#*** --- *** --- *** --- *** --- ***


@register(act=1)#AveragePayout 0.5
def event_1_act_1(hero, stage, screen):

    start = f"{hero.name} marschiert schnellen Fußes durch fremde Landschaften. "
    a = "Er stößt auf ein verlassenes Grubenhaus etwas abseits der Wege "
    b = "und entschließt sich das Gebäude zu untersuchen. "
    c = "Ihm ströhmt ein wohliger aromatischer Geruch entgegen, "
    d = "denn es steht eine kleine Holzwanne, mit warmem Aufguss, "
    e = "in dem, nun einladend aussehendem, Haus."

    intro = [start, a, b, c, d, e]

    choice_1 = ("1: Eine leere Phiole von den Regalen nehmen und"
        " sie mit dem Aufguss befüllen.")
    choice_2 = ("2: Sich entkleiden und in die Wanne steigen.")

    answers = [choice_1, choice_2]
    
    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            raw_text = "Du machst die Phiole voll und gehst weiter.."
            y = display_outro(hero, raw_text, y, screen)
            item = world.Item1()
            event_get_item(hero, item, screen)

        case 2:
            match random.choice((1, 2, 3)):
                case 1:
                    hero.life = hero.max_life
                    raw_text = "Das Bad wirkt vitalisierend und kräftigt deinen Körper"
                    display_outro(hero, raw_text, y, screen)
                case 2:
                    hero.max_mana += 2
                    hero.mana = hero.max_mana
                    raw_text = "Das wohltuende Bad inspiriert dich über alle Maße."
                    display_outro(hero, raw_text, y, screen)
                case 3:
                    hero.life -= 12
                    raw_text = f"{hero.name} bekommt besorgniserregenden Ausschlag!"
                    display_outro(hero, raw_text, y, screen)
    return None

@register(act=1)#AveragePayout 1
def event_2_act_1(hero, stage, screen):

    start = f"In der entfernung zeichnen sich Umrisse eines Mannes, im Dunst, ab. "
    a = f"{hero.name} und der Fremde näheren sich immer mehr an, " 
    b = "der Dunst schwindet und der Fremde scheint freundlich gesinnt. "
    c = ' "Hey Fremder, was ist dir wichtiger? Macht oder Wissen?" '

    intro = [start, a, b, c]

    choice_1 = "1: Macht (+ KLEINE BRANDBOMBE)"
    choice_2 = "2: Wissen (+ XP)"

    answers = [choice_1, choice_2]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            block_text = ("Der Fremde zwinkert und drückt",
                    f"{hero.name} etwas in die Hand.",
                    'Der Fremde geht weiter...')
            y = block_of_outro(hero, block_text, y, screen)
            item = world.Item3()
            event_get_item(hero, item, screen)

        case 2:
            hero.xp += 60
            block_text = (f"{hero.name} blinzelt und es scheint",
                    "als wäre der Fremde nie da gewesen.",
                    "+60 XP",
                    f'{hero.name} geht weiter...')
            y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=1)#AveragePayout 0
def event_3_act_1(hero, stage, screen):

    start = f"{hero.name} geht, in einer kleinen Siedlung, eine kleine Treppe "
    a = "hinunter was so aussieht wie eine Schenke. Es wirkt schummrig "
    b = f"doch {hero.name} findet einen gemütlichen Platz für sich. "
    c = "In einer der hinteren Ecken siehst du Männer hockend und schreiend "
    d = "um einen Hahnenkampf versammelt. "
    e = '"NEUE RUNDE NEUE EINSÄTZE!!! NEUE RUNDE NEUE EINSÄTZE!!!"'

    intro = [start, a, b, c, d, e]

    choice_1 = "1: Nicht wetten. Deines Weges gehen."
    choice_2 = "2: Einsatz abgeben (Wähle ein Item aus deinem Inventar)"

    answers = [choice_1, choice_2]
    
    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0)), combat.hero_interface(hero, screen)

    match choice:
        case 1:
            raw_text = f"{hero.name} schaut noch eine Weile zu und beobachtet das Treiben."
            display_outro(hero, raw_text, y, screen)
            return None
        
        case 2:
            if hero.inventory == []:
                block_text = (f"Der Buchmacher akzeptiert {hero.name}'s paar Kupferlinge nicht.",
                        f"{hero.name} geht, nach einer Weile, seines Weges.")
                y = block_of_outro(hero, block_text, y, screen)
                return None
            else:
                raw_text = "Welchen Gegenstand als Einsatz setzen?"
                y = display_outro(hero, raw_text, y, screen)
                buttons = buttons_clog.choose_item(hero, screen)
                choice = " "
                while choice not in range(len(hero.inventory)):
                    choice = buttons_clog.display_answers_clicked(buttons, screen)
                    choice = int(choice)
                try:
                    hero.inventory[choice].unequip(hero)
                except AttributeError:
                    hero.inventory[choice]._remove(hero)
                raw_text = f"{hero.name} hat seinen Einsatz abgegeben."
                y = display_outro(hero, raw_text, y, screen)
    
    raw_text = "Die Hühner kämpfen!!!"
    y = display_outro(hero, raw_text, y, screen)
    if random.randint(0, 10) <= 3:
        block_text = ("Das Huhn, auf das du gesetzt hast, siegte!!",
                "Der Buchmacher überreicht dir den Hauptpreis.")
        y = block_of_outro(hero, block_text, y, screen)
        prize_pool = (world.SimpleWarmogs(),
                    world.SimpleArmor(), world.LifeStone())
        item = random.choice(prize_pool)
        event_get_item(hero, item, screen)
    else:
        block_text = ("Leider verloren...",
                "Du ziehst von Dannen und schwörst dem Glückspiel ab.")
        y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=1)#AveragePayout 0.5
def event_4_act_1(hero, stage, screen):

    start = f"{hero.name} erreicht eine kleine Lichtung tief im Wald. "
    a = "In ihrer Mitte erhebt sich ein uralter steinerner Altar, "
    b = "überwuchert von Moos und den Wurzeln längst vergessener Bäume. "
    c = "Auf der Opferplatte liegen einige alte Goldmünzen. "
    d = "Daneben steht eine schlichte Tonschale, gefüllt mit einer "
    e = "dunklen, leicht schimmernden Flüssigkeit. "
    f = '...Jeder Wunsch verlangt seinen Preis...'

    intro = [start, a, b, c, d, e, f]

    choice_1 = "1: Aus der Schale trinken."
    choice_2 = "2: Die Goldmünzen an dich nehmen."
    choice_3 = "3: Den Altar respektvoll verlassen."

    answers = [choice_1, choice_2, choice_3]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0)), combat.hero_interface(hero, screen)

    match choice:
        case 1:
            match random.randint(1, 3):
                case 1:
                    hero.life += 50
                    if hero.life > hero.max_life:
                        hero.life = hero.max_life
                    raw_text = "Der Trank erfüllt deinen Körper mit neuer Lebenskraft."
                    y = display_outro(hero, raw_text, y, screen)
                case 2:
                    hero.max_mana += 2
                    hero.mana += 50
                    if hero.mana > hero.max_mana:
                        hero.mana = hero.max_mana
                    raw_text = "Ein warmer Schauer durchströmt deinen Geist."
                    y = display_outro(hero, raw_text, y, screen)
                case 3:
                    hero.life -= 8
                    raw_text = "Der Trank war verdorben!"
                    y = display_outro(hero, raw_text, y, screen)
                    if hero.life <= 0:
                        raw_text = f"{hero.name} bricht regungslos zusammen..."
                        display_outro(hero, raw_text, y, screen)

        case 2:
            magic_number = random.randint(0, 10)
            if magic_number <= 4:
                raw_text = "Zwischen den Münzen findest du einen wertvollen Gegenstand."
                y = display_outro(hero, raw_text, y, screen)
                item = world.random_item(stage)
                event_get_item(hero, item, screen)
            elif magic_number <= 9:
                block_text = ("Die Münzen zerfallen augenblicklich zu Staub.",
                        "Offenbar war der Schatz niemals echt.")
                y = block_of_outro(hero, block_text, y, screen)
            else:
                damage = int(hero.life * 0.3)
                hero.life -= damage
                block_text = ("Der Boden beginnt zu beben!",
                        "Der Altar fordert seinen Tribut.",
                        f"-{damage} Leben")
                y = block_of_outro(hero, block_text, y, screen)

        case 3:
            hero.xp += 40
            block_text = ("Du verbeugst dich leicht vor dem uralten Monument.",
                    "Als du den Wald verlässt, fühlst du dich merkwürdig klar.",
                    "+40 XP")
            y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=1)#AveragePayout 0.5
def event_5_act_1(hero, stage, screen):

    start = f"{hero.name} erblickt einen steinernen Torbogen, "
    a = "der scheinbar mitten im Nichts errichtet wurde. "
    b = "Unter dem Tor sitzt eine verhüllte Gestalt regungslos auf einem Hocker. "
    c = 'Als du näher kommst, hebt sie langsam den Kopf. '
    d = '"Hey Jungchen soll ich dir ein Geheimnis verraten..." '
    e = '[Ein Teil deiner Lebenskraft gegen Wissen, das nur Wenige besitzen.]'

    intro = [start, a, b, c, d, e]

    choice_1 = "2: Das Angebot ablehnen und weiterziehen."
    choice_2 = "1: Den Handel eingehen. (-6 MAX HP, lerne eine Fähigkeit)"

    answers = [choice_1, choice_2]

    buttons, y = standard_event_constructor(hero, intro, answers, screen) 
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            block_text = (f"{hero.name} bedankt sich höflich und geht weiter.",
                    'Noch in der Ferne hallt seine Stimme nach: ',
                    '"Nicht jeder erkennt eine Gelegenheit..."')
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            hero.max_life -= 6
            if hero.life > hero.max_life:
                hero.life = hero.max_life
            block_text = ("Die Gestalt legt ihre kalte Hand auf deine Stirn. ",
                    "Ein stechender Schmerz durchfährt deinen Körper.",
                    "-6 MAX HP",
                    "Doch zugleich strömt fremdes Wissen in deinen Geist.",
                    "Als du wieder zu dir kommst, ist der Torbogen verlassen.")
            y = block_of_outro(hero, block_text, y, screen)

            already_learned = False
            for ability in hero.abilities:
                if isinstance(ability, combat.Ability1):
                    already_learned = True

            if already_learned:
                block_text = ('"...Ich spüre du bist der Auserwählte..."',
                        '"...Ich lehre dich die wahre Technik..."')
                y = block_of_outro(hero, block_text, y, screen)
                ability = combat.Ability5()
            else:
                ability = combat.Ability1()
            combat.abilities_from_events(hero, ability, screen)
    return None

@register(act=1)#AveragePayout 0.5
def event_6_act_1(hero, stage, screen):

    start = f"{hero.name} erreicht einen verlassenen Wachposten. "
    a = "Am alten Wachposten stehen Händler nebeneinander aufgebaut. "
    b = "Ein Händler hat es mit seinen Waren,"
    c = f"{hero.name} besonders angetan."
    d = 'Als du näher kommst, siehst du ein wetter gegärbtes freundliches Gesicht.'
    e = '"Ich handle nicht mit Gold... nur mit Dingen von wahrem Wert."'

    intro = [start, a, b, c, d, e]

    choice_1 = "1: Du misstraust dem Angebot und lehnst dankend ab."
    choice_2 = '2: Einen "Tropfen" Blut eintauschen. (-16 HP und -4 MAX-HP)'

    answers = [choice_1, choice_2]

    for item in hero.inventory:
        if isinstance(item, world.SimpleWarmogs):
            choice_3 = ("3: Dem Händler den seltenen Gegenstand zeigen (Rüstung der Lebenskraft).")
            answers.append(choice_3)
            break

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            block_text = ("Der Händler nickt dir schweigend zu.",
                    f"{hero.name} setzt seinen Weg fort.")
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            hero.life -= 16
            hero.max_life -= 4
            if hero.life < 1:
                hero.life = 1
            block_text = ("Der Händler ritzt dir mit einer feinen Nadel in den Finger.",
                    '"Ein fairer Handel.", murmelt der Alte und durchsucht seinen Karren.')
            y = block_of_outro(hero, block_text, y, screen)
            item = world.RitualDagger()
            event_get_item(hero, item, screen)

        case 3:
                block_text = ("Die Augen des Händlers beginnen zu leuchten.",
                        '"Ein Artefakt aus der Kluft der Beschwörer."',
                        "Der Händler nimmt den Gegenstand entgegen ",
                        "und reicht dir stattdessen einen sorgfältig eingewickelten Dolch.")
                y = block_of_outro(hero, block_text, y, screen)
                for item in hero.inventory: ##trade item
                    if isinstance(item, world.SimpleWarmogs):
                        item.unequip(hero)
                        break #trade item
                item = world.RitualDagger()
                event_get_item(hero, item, screen)
    return None

@register(act=1)#AveragePayout 1
def event_7_act_1(hero, stage, screen):

    start = f"{hero.name} erkennt in den Büschen den Schein eines kleinen Feuers. "
    a = "Daneben sitzt ein erschöpfter Mann in einer zerschlissenen Robe. "
    b = "Vor ihm stehen einige leere Phiolen und getrocknete Kräuter. "
    c = f"Als {hero.name} näher kommt, hebt der Fremde langsam den Kopf. "
    d = '"Du siehst aus, als könntest du etwas Hilfe gebrauchen."'
    e = '"Mal sehen, was wir noch tun können."'

    intro = [start, a, b, c, d, e]

    choice_1 = "1: Den heilenden Trank trinken. (+65 Leben)"
    choice_2 = "2: Die Kräuter des Heilers einnehmen. (+4 Max. Leben)"
    choice_3 = "3: Die schnelle Heilung erlernen. (-40 Speed)"

    answers = [choice_1, choice_2, choice_3]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            hero.life += 65
            if hero.life > hero.max_life:
                hero.life = hero.max_life
            block_text = ("Der Heiler reicht dir die Schale zum trinken. ",
                    "Ein wohltuendes Gefühl überkommt dich.",
                    "+65 Leben",
                    "Das sollte dich wieder auf die Beine bringen, Freund")
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            hero.max_life += 4
            block_text = ("Du kaust die bitteren Kräuter des Heilers. ",
                    "Dein Körper fühlt sich kräftiger an.",
                    "+4 Max. Leben",
                    'Der Fremde grinst vergnügt',
                    '"Alles was bitter ist ist gesund!"')
            y = block_of_outro(hero, block_text, y, screen)

        case 3:
            hero.speed -= 40
            if hero.speed < 0:
                hero.speed = 0
            block_text = (f"{hero.name} lernt mit dem Fremden die Heilkunst.",
                    "Es dauerte so lange",
                    "es kam dir vor wie ein Jahrzehnt. ",
                    "-40 Speed")
            y = block_of_outro(hero, block_text, y, screen)
            ability = combat.Ability9() # learn healing
            combat.abilities_from_events(hero, ability, screen)
    return None

@register(act=1)#AveragePayout 1
def event_8_act_1(hero, stage, screen):

    start = f"{hero.name} wandert auf einer gut befestigten Straße, "
    a = "auf dem ihm ein schwer beladener Händler entgegenkommt. "
    b = "Nach einem kurzen Gespräch bemerkt der Händler, "
    c = "dass er einen ungewöhnlichen Gegenstand bei sich trägt. "
    d = f"{hero.name} interessiert sich sofort für diesen Gegenstand. "
    e = '"Ein seltenes Stück. Ich habe lange gebraucht, um es zu finden."'

    intro = [start, a, b, c, d, e]

    his_jam = world.Item5 #Berserker Blut
    choice_1 = "1: Du interessierst dich doch nicht für das Artefakt."
    choice_2 = f'Dem Händler {his_jam.item_name} überlassen.'
    choice_3 = 'Den Händler mit Pyromagie beeindrucken.'
    choice_4 = "3: Das Item rauben.(min 65 Spd)"

    answers = [choice_1, choice_2, choice_3, choice_4]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    got_item = True
    match choice:
        case 1:
            block_text = (f"{hero.name} hat es sich anders überlegt.",
                    f"{hero.name} fragt den Händler noch nach dem Weg.")
            y = block_of_outro(hero, block_text, y, screen)
            got_item = False

        case 2:
            item_given = False
            for item in hero.inventory: #trade item
                if isinstance(item, his_jam):
                    item._remove(hero)
                    item_given = True
                    block_text = ("Der Händler erwägt dein Angebot mit Interesse.",
                            "Sag niemandem, dass ich sowas besitze.",
                            "Ich kann damit gut Dampf ablassen!")
                    y = block_of_outro(hero, block_text, y, screen)
                    break #trade item
            if not item_given:
                block_text = ('Du durchsuchst deine Taschen,',
                        'Aber kannst nichts finden, ',
                        'was den Händler interessiert.')
                y = block_of_outro(hero, block_text, y, screen)
                got_item = False

        case 3:
            trick_shown = False
            for spell in hero.abilities:
                if isinstance(spell, combat.Ability4):
                    hero.mana -= 5
                    if hero.mana < 0:
                        hero.mana = 0
                    trick_shown = True
                    block_text = ("Der Händler ist entzückt von deinem Zauber.",
                            '"So etwas habe ich noch nie gesehen! ',
                            '"Weist du was, ich gebe dir den Helm!"')
                    y = block_of_outro(hero, block_text, y, screen)
                    break
            if not trick_shown:
                block_text = (f'{hero.name} verucht den Händler zu bespaßen',
                        'Der Händler zeigt sich aber unbeeindruckt.')
                y = block_of_outro(hero, block_text, y, screen)
                got_item = False

        case 4:
            if hero.speed >= 65:
                block_text = (f"{hero.name} erkennt seine Chance.",
                        "Mit einem schnellen Griff entreißt du dem Händler ",
                        "den Helm und rennst so schenll du kannst davon.")
                y = block_of_outro(hero, block_text, y, screen)
            else:
                block_text = (f'{hero.name} überlegt kurz, entscheidet sich ',
                        f'jedoch dagegen, {hero.name} hat nicht',
                        'genügend Vertrauen in seine Fähigkeiten.')
                y = block_of_outro(hero, block_text, y, screen)
                got_item = False
    if got_item:
        item = world.KhansHat()
        event_get_item(hero, item, screen)
    else:
        block_text = ('Der Händler wippt nervös hin und her.',
                '"Ich glaube ich sollte gehen. Bis dann!"',
                'Zügig entfernt sich der Händler von dir.')
        y = block_of_outro(hero, block_text, y, screen)
    return None


#*** --- *** --- *** --- *** --- ***

#*** --- *** --- *** --- *** --- ***


@register(act=2)#AveragePayout 0
def event_1_act_2(hero, stage, screen):

    start = 'In den Gassen der Stadt trifft du auf zwielichtige Gestalten'
    a = 'Sie greifen dich nicht an mustern dich aber genau'
    b = 'Einer von ihnen spricht dich an:'
    c = '"Hey, hast du Lust auf einen Kampf?!"'
    d = '"Keine Sorge kleiner, wir kämpfen fair."'

    intro = [start, a, b, c, d]

    choice_1 = 'Du lehnst ab und versuchst dich zügig zu entfernen.'
    choice_2 = 'Du akzeptierst den Kampf und machst dich bereit!'
    choice_3 = 'Du forderst seinen größeren stärkeren Kollegen heraus.[Elite] '

    answers = [choice_1, choice_2, choice_3]

    buttons, y = standard_event_constructor(hero, intro,answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))
    clock = pygame.time.Clock()

    match choice:
        case 1:
            hero.xp -= 30
            if hero.xp < 0:
                hero.xp = 0
            block_text = ('Du versuchst zu erklären,',
                    'dass du dir die Wade unglücklicherweise gezerrt hast',
                    'Du verabschiedest dich und gehst zielstrebig davon.',
                    'Die Fremden schauen dir noch schelmisch hinterher.',
                    '-30 XP')
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            raw_text = 'Dein Herausforderer macht sich bereit.'
            y = display_outro(hero, raw_text, y, screen)
            enemy = combat.EventMinionKirgo()
            sleep(1), combat.main_fight(hero, enemy, screen, stage, clock)
            if hero.life > 0:
                reward_list = (world.ShukoClaws(), world.ItemBelt())
                reward = random.choice(reward_list)
                event_get_item(hero, reward, screen)

        case 3:
            block_text = ('Mein Name ist KARIM.',
                    'Mach dich auf Schmerzen gefasst...')
            y = block_of_outro(hero, block_text, y, screen)
            enemy = combat.EventEliteKarim()
            sleep(1), combat.main_fight(hero, enemy, screen, stage, clock)
            if hero.life > 0:
                reward_list = (world.WarBow(), world.Shield())
                reward = random.choice(reward_list)
                event_get_item(hero, reward, screen)
    return None

@register(act=2)#AveragePayout 0
def event_2_act_2(hero, stage, screen):

    start = f'Beim Gehen entlang des Stadtrandes strahlt {hero.name}, '
    a = 'die untergehende Sonne, vergnügt, aufs Gesicht.'
    b = 'Du schlenderst weiter und stößt auf eine Brücke.'
    c = 'Unter der Brücke findest du ein fremdes Lager,'
    d = 'dass zur Zeit verlassen scheint.'

    intro = [start, a, b, c, d]

    construct_intro(hero, intro, screen)

    danger, enemy_arrived, hero_left = 1, False, False

    while not enemy_arrived and not hero_left:

        display_danger = 10
        if danger == 5:
            display_danger = 20
        elif danger == 9:
            display_danger = 50
            
        choice_1 = 'Das Lager verlassen, ohne weiter zu suchen.'
        choice_2 = f'Das Lager nach Nützlichem durchsuchen.. ({display_danger}%: Gefahr)'

        answers = [choice_1, choice_2]

        buttons = buttons_clog.display_answers(answers)
        pygame.display.flip()
        y = 100

        choice = buttons_clog.display_answers_clicked(buttons, screen)

        screen.fill((255, 255, 0))
        combat.hero_interface(hero, screen)
        pygame.display.flip()

        match choice:
            case 1:
                hero_left = True
                raw_text = f'{hero.name} verlässt das Lager und gehst weiter'
                y = display_outro(hero, raw_text, y, screen)
            
            case 2:
                if random.randint(danger, 10) == 10:
                    block_text = ('Es sind deutliche SCHRITTE zu hören!',
                            f'{hero.name} macht sich bereit,',
                            'JEMANDEN oder ETWAS zu bekämpfen.')
                    y = block_of_outro(hero, block_text, y, screen)
                    enemy_arrived = True   #stage=5 
                    clock = pygame.time.Clock()
                    combat.start_elite(hero, 5, screen, clock) 

                else:
                    match danger:
                        case 1:
                            if random.choice((1, 2)) == 1:
                                xp_gain = random.randint(60, 90)
                                hero.xp += xp_gain
                                block_text = (
                                    f'{hero.name} findet in Säcken einige Erzbrocken',
                                    f'+{xp_gain} Erz')
                                y=block_of_outro(hero,block_text,y,screen)
                            else:
                                raw_text = f'Auf den ersten Blick kann {hero.name} nichts entdecken'
                                y = display_outro(hero, raw_text, y, screen)
                            danger = 5
                        
                        case 5:
                            if random.choice((1, 2)) == 1:
                                block_text = ('Ein netter Gegenstand, für den es sich',
                                        'gelohnt hat zu suchen')
                                y=block_of_outro(hero,block_text,y,screen)
                                item = world.random_item(stage)
                                event_get_item(hero, item, screen)
                            else:
                                block_text = ('Auch nach einer kurzen effektiven Suche',
                                        f'konnte {hero.name} nichts von wert finden.',
                                        'Nervosität macht sich breit..')
                                y=block_of_outro(hero,block_text,y,screen)
                            danger = 9

                        case 9:
                            block_text = ('Es scheint sich niemand sonst für das Lager zu interessieren..',
                                    'Nach einigen Minuten der Suche',
                                    f'findet {hero.name} ein scheinbar kostbaren Gegenstand!',
                                    f'{hero.name} versucht eine ruihge Ecke zu finden',
                                    'um die Beute sorgfältig zu untersuchen.')
                            y=block_of_outro(hero,block_text,y,screen)
                            item = world.random_gear(stage)
                            event_get_item(hero, item, screen)
                            hero_left = True
    return None

@register(act=2)#AveragePayout 1
def event_3_act_2(hero, stage, screen):

    start = f'Für die Nacht sucht {hero.name} einen Übernachtungsplatz'
    a = 'in einem verlassenen Keller. Bei genauerer Untersuchung '
    b = 'entdeckt er ein Altar, der alten Göttern gewitmet scheint.'
    c = f'{hero.name}s Instinkt rät ihm die Götzen nicht zu berühren.'

    intro = [start, a, b, c]

    choice_1 = 'Schlafen gehen.[Volle Heilung]'
    choice_2 = 'Den Altar untersuchen.'

    answers = [choice_1, choice_2]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            hero.life = hero.max_life
            block_text = (f'{hero.name} bereitet seinen Schlafplatz vor.',
                    f'Es ist äusserst still und {hero.name} schläft schnell ein.')
            y = block_of_outro(hero, block_text, y, screen)
            return None

        case 2:
            block_text = (f'Bevor {hero.name} sich zur Ruhe bettet',
                    'untersucht er im Kerzenlicht die Götzen.',
                    f'Als {hero.name} eine bestimmte Figur berührt',
                    'wird er augenblicklich zurückgeschleudert und',
                    'eine Lichtgestalt schwebt über dem Alter und fixiert dich.')
            y = block_of_outro(hero, block_text, y, screen)
    
    start = '"Lass mich in deine Seele schauen"'
    a = '"Welchen Seegen erbittest du?"'

    intro = [start, a,]

    choice_1 = 'Seegen des Landarbeiters[+7 Max Leben]'
    choice_2 = 'Seegen des Kriegers[+2 Crit. Chance]'

    answers = [choice_1, choice_2]
    
    if hero.mental_reduction >= 10:
        choice_3 = 'Seegen des Gelehrten[+15 Max Odem]'
        answers.append(choice_3)

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            hero.max_life += 7
            block_text = ('Ich segne deine Gesundheit, möge diese',
                    'Allen Widrigkeiten des Lebens widerstehen')
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            hero.critical += 2
            block_text = ('Ich segne deinen Mut, möge dieser',
                    'Im Angesicht des Bösen dich nicht verlassen')
            y = block_of_outro(hero, block_text, y, screen)

        case 3:
            hero.max_mana += 15
            block_text = ('Ich segne deinen Geist, möge er',
                    'Dir ein Licht in den schwersten Stunden sein')
            y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=2)#AveragePayout -1
def event_4_act_2(hero, stage, screen):

    start = 'Schützend vor der sengenden Mittagssonne'
    a = f'liegt {hero.name} am Straßenrand und ruht sich aus'
    b = 'Plötzlich tauchen 3 Garnisonswachen auf und bauen sich auf'
    c = '"Na, Jungchen was treibst du dich in diesen Nebenstraßen rum"'
    d = '"Du bist doch wohl nicht ein Dieb?"'
    e = '"Ohne magisches Erz, werden wir dich mitnehmen..."'

    intro = [start, a, b, c, d, e]

    beaten_up = False
    offer = 300
    if hero.xp < 300:
        offer = hero.xp

    choice_1 = f'{offer} Brocken magisches Erz geben'
    choice_2 = 'Versuchen blitzartig zu entkommen'
    choice_3 = 'Den Wachen Schlimmes androhen'
    choice_4 = 'Magische Suggestion einsetzen'

    answers = [choice_1, choice_2, choice_3, choice_4]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            if hero.xp >= 300:
                hero.xp -= 300
                block_text = ('"Alles klar, du scheinst in Ordnung zu sein"',
                        '"Machs gut du Held!"',
                        'Die Wachen gehen und verkneifen sich keinen Lacher')
                y = block_of_outro(hero, block_text, y, screen)
            
            elif hero.xp >= 230:
                hero.xp = 0
                block_text = ('"Na gut wir nehmen dich nicht mit"',
                        '"Wir sehen uns noch"')
                y = block_of_outro(hero, block_text, y, screen)

            elif hero.xp >= 130:
                damage = round(hero.life * 0.2)
                hero.life -= damage
                hero.xp = 0
                block_text = ('"Das ist aber eine mickrige Summe, oder ?!"',
                        '"Ja klein und mickrig" pflichtet ihm sein Kolleg',
                        'Einer der Wachen schlägt dir in den Bauch',
                        'Hau lieber ab!',
                        f'Einige Zeit liegt {hero.name} noch auf dem Boden')
                y = block_of_outro(hero, block_text, y, screen)

            else:
                beaten_up = True
                block_text = ('Kleine Planänderung wir nehmen dich nicht mit',
                        'Wir prügeln die Scheisse aus dir raus, Jungchen')
                y = block_of_outro(hero, block_text, y, screen)

        case 2:
            block_text = ('Noch bevor die Wache Ihre Worte ausspricht',
                    f'spurtet {hero.name} los!!')
            y = block_of_outro(hero, block_text, y, screen)
            magic_number = random.randint(0, 200) + hero.speed
            if magic_number > 155:
                block_text = (f'Geschwindt wie der Wind entkommt {hero.name}',
                        f'{hero.name} kann nichtmal die Rufe der Wachen noch hören.')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                beaten_up = True
                block_text = ('Einer der Wachen packt dich am Kragen deiner Kleidung',
                        '"So Freundchen jetzt bist du dran!"')
                y = block_of_outro(hero, block_text, y, screen)

        case 3:
            magic_number = random.randint(0, 100) + hero.damage + hero.critical * 3
            if magic_number > 60:
                block_text = (f'{hero.name} weitet seinen Mantel und offenbart',
                        'seine Sammlung an Waffen und Granaten an seinem Gürtel',
                        '"Keinen Grund zu eskalieren..wir gehen einfach weiter"',
                        'sichtlich nervös, ziehen sich die Wachen zurück',
                        f'{hero.name} traut dem Frieden nicht und taucht',
                        'bei der nächsten Gelegenheit wieder unter')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                beaten_up = True
                block_text = ('Die Wachen ziehen Ihre Waffen',
                        f'und fordern {hero.name} auf sich zu ergeben',
                        f'{hero.name} ergibt sich und bereut seine dumme Idee')
                y = block_of_outro(hero, block_text, y, screen)

        case 4:
            if hero.magic_power > 0 or (hero.mental_resistance >= 10 and hero.mana >= 50):
                if hero.magic_power == 0:
                    hero.mana -= 50
                block_text = (f'Mittels Suggestion erklärt {hero.name} den Wachen',
                        'dass Sie weiter gehen und Ihn in Ruhe lassen sollen',
                        '"Du bist schwer in Ordnung und definitv kein Dieb"',
                        '"Wir lassen dich in Ruhe und gehen weiter"')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                beaten_up = True
                block_text = ('"Was fuchtelst du mit deinen Händen rum?"',
                        '"Glaubst du wir sind Idioten?!"',
                        '"Solche Tricks funktionieren bei uns nicht"',
                        f'Die Wachen stürmen auf {hero.name} los')
                y = block_of_outro(hero, block_text, y, screen)

    if beaten_up:
        hero.life = round(hero.life / 2)
        damage = 130 - hero.xp
        if damage < 10:
            damage = 10
        hero.life -= damage
        hero.xp -= 600
        if hero.xp < 0:
            hero.xp = 0

        block_text = (f'Die Wachen schlagen und treten auf {hero.name} ein',
                'lange noch nach dem er zu Boden gegangen ist',
                '"Na dann noch einen schönen Tag, du Held!"')
        y = block_of_outro(hero, block_text, y, screen)

    if hero.life < 0:
        raw_text = f'{hero.name} scheidet an Ort und Stelle davon'
        y = display_outro(hero, raw_text, y, screen)

    return None

@register(act=2)#AveragePayout -0.5
def event_5_act_2(hero, stage, screen):

    start = 'Bei grauem Himmel und kühler Morgenluft'
    a = f'hört {hero.name} den rythmischen Singsang'
    b = 'von merkwürdigen Kultisten an einem Ort, der '
    c = 'vor einiger Zeit ein Marktplatz gewesen sein muss'
    d = f'Als {hero.name} sich der Versammlung nähert'
    e = 'bemerken und umstellen die Kultisten Ihn'
    f = '"Du möchtest der Bruderschaft etwas spenden"'

    intro = [start, a, b, c, d, e, f]

    choice_1 = 'In den Gesang einstimmen und untertauchen [50% Chance]'
    choice_2 = 'Dem Druck standhalten [mind 25 mentale Resistenz]'
    choice_3 = 'Selber mental Druck auf die Kultisten ausüben [?]'

    answers = [choice_1, choice_2, choice_3]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            prev_xp = hero.xp #display loss/gain
            if random.choice((1, 2)) == 1:
                block_text = ('Die Kultisten scheinen wieder von dir abzulassen',
                        f'Nach einiger Zeit entfernt sich {hero.name}',
                        "von der Ansammlung")
                y = block_of_outro(hero, block_text, y, screen)
            else:
                hero.xp -= 400
                if hero.xp < 0:
                    hero.xp = 0
                block_text = ('Die Kultisten scheinen nicht von dir abzulassen',
                        '"Ich denke du möchtest unserer Gemeinde etwas spenden"',
                        f'{hero.name} wagt es nicht sich zu protestieren',
                        f'-{prev_xp-hero.xp} Erz')
                y = block_of_outro(hero, block_text, y, screen)

        case 2:
            prev_xp = hero.xp #display loss/gain
            if hero.mental_resistance >= 25:
                block_text = (f'{hero.name} wehrst die mentalen Angriffe stoisch ab',
                        'Die Kultisten schauen abwechselnd verblüfft',
                        f'und anerkennend {hero.name} an',
                        'Nach kurzer Zeit widmen sich die Kultisten Ihrem Singsang')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                hero.xp -= 400
                if hero.xp < 0:
                    hero.xp = 0
                block_text = (f'{hero.name} verliert die Konzentration und kann',
                        'den mentalen Übergriffen nicht mehr standhalten',
                        f'die Kultisten durchkämmen {hero.name}s Verstand',
                        'wie Diebe ein fremdes Haus',
                        f'"Erbärmlich Fremder", die Kultisten wende sich ab',
                        f'-{prev_xp-hero.xp} Erz')
                y = block_of_outro(hero, block_text, y, screen)

        case 3:
            prev_xp, prev_mana = hero.xp, hero.mana#display loss/gain
            magic_number = random.randint(hero.magic_power, 100) + hero.magic_power
            if magic_number >= 55:
                hero.mana += round(hero.max_mana * 0.5)
                if hero.mana > hero.max_mana:
                    hero.mana = hero.max_mana
                block_text = (f'{hero.name} kann seiner seits massiven',
                        'Mentalen Druck auf die Kultisten ausüben',
                        f'Erschrocken und ungläubig machen sie {hero.name}',
                        'Genug Platz und meiden seinen Blickkontakt',
                        f'Erhobenen Hauptes schreitet {hero.name} davon',
                        f'-{prev_mana-hero.mana} Odem')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                hero.xp -= 400
                if hero.xp < 0:
                    hero.mana += hero.xp
                    hero.xp = 0
                if hero.mana < 0:
                    hero.mana = 0
                block_text = ('Deine psychologischen Angriffe zeitigen keinerlei',
                        f'Wirkung, {hero.name} gibt erschöpft auf',
                        '"Du hast wilde Pläne.. gib lieber auf"',
                        '"Finde dich mit deinem Schicksal ab!"',
                        f'-{prev_xp-hero.xp} Erz und -{prev_mana-hero.mana} Odem')
                y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=2)#AveragePayout 0.5
def event_6_act_2(hero, stage, screen):

    start = 'In den Gassen der Stadt hat'
    a = f'sich {hero.name} ein wenig verlaufen'
    b = 'Nachdem er zum wiederholten Male, vor einer'
    c = 'Sackgasse steht, hält er inne und untersucht'
    d = 'eine verdächtige Wand. "Das ist doch nicht eine .. Tür..?!"'
    e = f"wispert {hero.name} neugierig. Der Entdeckergeist ist geweckt!"

    intro = [start, a, b, c, d, e]

    choice_1 = f'Mit einer Parole Tür öffnen [{hero.name} Magie:{hero.magic_power}]'
    choice_2 = f'Vielleicht kann ein gezielter kräftiger Tritt Abhilfe schaffen'

    answers = [choice_1, choice_2]
    
    for item in hero.inventory:
        if isinstance(item, world.MagicWand):
            choice_3 = ("Den Schlüssel zum öffnen der Geheimtür verwenden.")
            answers.append(choice_3)
            break

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            if random.randint(1, 50) < hero.magic_power: 
                block_text = (f'"Melon!" just als {hero.name} diese Worte ausspricht',
                        'öffnet sich so gleich die Geheimtür')
                y = block_of_outro(hero, block_text, y, screen)
                screen.fill((50, 50, 50)), combat.hero_interface(hero, screen)
                pygame.display.flip()#REWARD
                world.reward_system(hero, stage, 400, screen)#REWARD
            else:
                block_text = ('"Simsalabim!", "3 mal scharzer Kater!"',
                        '"ARKANE * KUNST !", "Quadratisch, Praktisch, Gut"',
                        'keine magische Formel vermag es die Tür zu bewegen')
                y = block_of_outro(hero, block_text, y, screen)

        case 2:
            if random.randint(50, 300) < round(hero.damage * (hero.critical + 1)):
                block_text = (f'{hero.name} verlagert sein Gewicht nach hinten',
                        'und tritt mit voller Härte gegen die fragwürdige',
                        'Fassade! Die Tür bewegt sich tatsächlich!',
                        'Ein weiterer Tritt und die Tür ist offen!')
                y = block_of_outro(hero, block_text, y, screen)
                screen.fill((50, 50, 50)), combat.hero_interface(hero, screen)
                pygame.display.flip()#REWARD
                world.reward_system(hero, stage, 400, screen)
            else:
                block_text = (f'{hero.name} tritt, schiebt und versucht alles',
                        'doch die vermeintliche Tür bewegt sich',
                        'keine Haaresbreite ...',
                        '"Vielleicht ist es doch nur eine normale Wand"')
                y = block_of_outro(hero, block_text, y, screen)

        case 3:
            block_text = ('Das unscheinbare Loch in der vermeintlichen Tür',
                    f"Entpuppt sich als Schlüsselloch in das {hero.name}'s",
                    'Schlüsselartefakt perfekt reinpasst!',
                    'Elegant und fast geräuschlos schwingt die wuchtige',
                    'Tür auf und offenbart seine Reichtümer')
            y = block_of_outro(hero, block_text, y, screen)
            screen.fill((50, 50, 50)), combat.hero_interface(hero, screen)
            pygame.display.flip()#REWARD
            world.reward_system(hero, stage, 800, screen)#REWARD
    return None

@register(act=2)#AveragePayout 0
def event_7_act_2(hero, stage, screen):

    start = f'{hero.name} schlendert ziellos durch die'
    a = 'Garnisonsstadt, als er spielende  und gröhlende Männer'
    b = 'auf der Straße erblickt!'
    c = 'Eine Kugel wird auf eine drehende Scheibe geworfen,'
    d = 'bis die Kugel zwangsläufig auf einem der Fächer mit Zahlen'
    e = 'stehen bleibt. "Na Fremder, Lust auf ein oder zwei Partien?"'
    f = 'Der Spieler grinst betrügerisch mit seinen Zahnlücken'
    g = f'{hero.name} an.  "NEUE RUNDE NEUE EINSÄTZE!!!"'

    intro = [start, a, b, c, d, e, f, g]

    construct_intro(hero, intro, screen)

    initial_money, hero_left = hero.xp, False

    while not hero_left:

        choice_1 = 'Nicht wetten und weitergehen'

        answers = [choice_1]

        bets = []
        if hero.xp >= 800:
            choice_2 = '800 Brocken magisches Erz setzen'
            choice_3 = '200 Brocken magisches Erz setzen'
            choice_4 = '50 Brocken magisches Erz setzen'
            bets = [choice_2, choice_3, choice_4]
        elif hero.xp >= 200:
            choice_2 = '200 Brocken magisches Erz setzen'
            choice_3 = '50 Brocken magisches Erz setzen'
            bets = [choice_2, choice_3]
        elif hero.xp >= 50:
            choice_2 = '50 Brocken magisches Erz setzen'
            bets = [choice_2]

        for bet in bets:
            answers.append(bet)

        buttons = buttons_clog.display_answers(answers)
        y = 100
        screen.fill((255, 255, 0)), combat.hero_interface(hero, screen)
        pygame.display.flip()#Order matters here
        choice = buttons_clog.display_answers_clicked(buttons, screen)

        match choice:
            case 1:
                if initial_money == hero.xp:
                    block_text = (f'{hero.name} traut dem Braten nicht',
                            'und beschließt seine Brocken zu behalten',
                            'und geht seines Weges')
                    y = block_of_outro(hero, block_text, y, screen)
                
                elif initial_money > hero.xp + 500:
                    block_text = (f'{hero.name} ärgert sich ungemein',
                            'über seinen Verlust und schaut erboßt umher',
                            '"Hey, Jungchen schau mich nicht so böse an"',
                            '"Gewonnen ist gewonnen" entgegnet einer',
                            'der Spieler und sackt vergnügt seine Gewinne ein')
                    y = block_of_outro(hero, block_text, y, screen)

                elif initial_money + 500 < hero.xp:
                    block_text = (f'{hero.name} ist höchst Vergnügt und',
                            'sackt seine zahlreichen Erzbrocken in die',
                            f'vielen Taschen die {hero.name} besitzt',
                            'Die Fremden schauen bitter und zerknirscht drein',
                            'wagen jedeoch keinen Protest, nicht zu Letzt',
                            f'weil {hero.name} bewaffnet und gefährlich aussieht')
                    y = block_of_outro(hero, block_text, y, screen)

                elif initial_money > hero.xp:
                    block_text = (f'{hero.name} hat {initial_money-hero.xp} verloren',
                            f'es ist noch kein herber Verlust aber {hero.name}',
                            'riskiert nicht noch mehr seine Erzbrocken',
                            'und zieht, dem Glückspiel abschwörend, davon')
                    y = block_of_outro(hero, block_text, y, screen)

                elif initial_money < hero.xp:
                    block_text = (f'{hero.name} hat {hero.xp-initial_money} gewonnen',
                            f'es ist zwar kein Vermögen, aber {hero.name}',
                            'freut sich auch über die kleinen Dinge im Leben')
                    y = block_of_outro(hero, block_text, y, screen)

                bet = None
                hero_left = True
            case 2:
                if hero.xp >= 800:
                    bet = 800
                elif hero.xp >= 200:
                    bet = 200
                elif hero.xp >= 50:
                    bet = 50
            case 3:
                if hero.xp >= 800:
                    bet = 200
                elif hero.xp >= 200:
                    bet = 50
            case 4:
                bet = 50

        if bet != None:
            block_text = (f'{hero.name} hat sein Erz gesetzt!',
                    'Die Kugel tanzt über die Scheibe',
                    'und bleibt langsam auf der Scheibe liegen...')
            y = block_of_outro(hero, block_text, y, screen)
            if random.choice((1, 2)) == 1:
                hero.xp += bet
                block_text = ('Triumph!',
                        f'Der Rausch des Glückspiels beseelt {hero.name}')
                y = block_of_outro(hero, block_text, y, screen)
            else:
                hero.xp -= bet
                block_text = ('verdammte Axt!',
                        f'{hero.name} überlegt ob er noch eine Partie',
                        'spielen sollte, um seine Verluste wieder gut zu machen..')
                y = block_of_outro(hero, block_text, y, screen)
    return None

@register(act=2)#AveragePayout -1
def event_8_act_2(hero, stage, screen):

    start = f'{hero.name} schlendert versunken in Gedanken umher'
    a = f'als mehrere Garnisonswachen {hero.name} unverhofft anherrschen'
    b = f'"Warenkontrolle! Alles deklarieren!", {hero.name} schafft es nicht'
    c = 'mehr umzudrehen und muss sowieso in diese Richtung. Mit düstere Miene'
    d = f'überlegt {hero.name} welchen Gegenstand er den Wachen überlassen soll'

    intro = [start, a, b, c, d]
    answers, inventory_keys = [], []

    i, j = 0, 0
    for item in hero.inventory:
        if j == 4:
            break 
        elif item.gear:
            offer = f'{item.name}'
            answers.append(offer)
            j += 1
            inventory_keys.append(i)
        i += 1

    buttons, y = standard_event_constructor(hero, intro, answers, screen)

    choice = buttons_clog.display_answers_clicked(buttons, screen)
    y = 100
    screen.fill((255, 255, 0))
    combat.hero_interface(hero, screen), pygame.display.flip()
    match choice:
        case 1:
            hero.inventory[inventory_keys[0]].unequip(hero)
        case 2:
            hero.inventory[inventory_keys[1]].unequip(hero)
        case 3:
            hero.inventory[inventory_keys[2]].unequip(hero)
        case 4:
            hero.inventory[inventory_keys[3]].unequip(hero)

    block_text = ('"Alles klar, passieren!", der Zöllner knallt mit',
            f"einem dicken Stempel auf {hero.name}'s Passierschein",
            f'{hero.name} nimmt seinen Passierschein und geht mit',
            'versteinerter, zorniger Miene und geballter Faust in der Tasche,',
            'an den Garnisonswachen und der Zollstube, vorbei.')
    y = block_of_outro(hero, block_text, y, screen)

    return None 


#*** --- *** --- *** --- *** --- ***

#*** --- *** --- *** --- *** --- ***


def event_1_act_3(hero, stage, screen):

    start = f'In den Verließen unter der Stadt atmet {hero.name}'
    a = 'Die schwere Luft ein. Einige Meter vor Ihm erblickt er eine'
    b = 'Massive Tür aus schwarzem Stein. In die Mitte ist ein Gesicht'
    c = 'Gemeißelt, die Augen sind verschlosen und der Mund zu einem'
    d = 'Schrei geformt. Vor der Tür kniet ein Kultist, betend,'
    e = f'Er hat {hero.name} noch nicht bermerkt'

    intro = [start, a, b, c, d, e]

    choice_1 = 'Den Kultisten zur Rede stellen'
    choice_2 = 'Schleichangriff auf den Kultisten verüben [Crit, ACC.]'
    choice_3 = 'Warten bis etwas passiert [?]'
    choice_4 = 'Versuchen unbemerkt umzukehren'

    answers = [choice_1, choice_2, choice_3, choice_4]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)
    choice = buttons_clog.display_answers_clicked(buttons, screen)
    screen.fill((255, 255, 0))

    match choice:
        case 1:
            block_text = (f'{hero.name} ruft in den Raum',
                    '"Halte ein Scharlatan, erkläre dich"',
                    'Der Kultist richtet sich langsam auf und dreht sich zu ihm',
                    '"Du hast keine Macht hier, das Ritual ist so gut vollendet"')
            y = block_of_outro(hero, block_text, y, screen)
            #pURELY RANDOM OUTCOME

        case 2:
            block_text = (f'{hero.name} zückt seine Waffe und nähert sich',
                    'Vorsichtig und besonnen, dem Kultisten',
                    f'{hero.name} ist nur noch einige Meter entfernt')
            y = block_of_outro(hero, block_text, y, screen)
            #PURE STAT CHECK

        case 3:
            block_text = ('Der Kultist liegt regungslos da',
                    'Und murmelt bösartige Antike Sprüche',
                    'Aus längst vergangener Zeit. Minute um Minute',
                    'Verstreicht und Zertus wird langsam nervös',
                    'Plötzlich bewegt sich die Tür und eine schreckliche',
                    'Kreatur steigt aus der Tür und zerfetzt den Kultisten')
            y = block_of_outro(hero, block_text, y, screen)
            #START ELITE BATTLE

        case 4:
            block_text = (f"Die ganze Situation ist {hero.name} nicht geheuer",
                    'Er entschließt sich unbemerkt wieder umzudrehen')
            y = block_of_outro(hero, block_text, y, screen)
            #SOME STAT CHECK + RANDOMNESS
    return None 


def event_2_act_3(hero, stage, screen):

    start = "Der Gang endet in einer kleinen Kammer. Die Luft ist still"
    a = f"Kein Wind. Kein Tropfen. Nur {hero.name} Atem"
    b = "Du trittst ein. Der Boden ist glatt, die Wände glänzen feucht"
    c = "In der Mitte: eine massive Säule mit verlöschten Fackeln"
    d = "Dann – ein Knirschen. Tief aus der Wand"
    e = "Ein Riss. Ein Beben. Ein Felsen bricht heraus"
    f = "Er kracht vor den Eingang. Staub wirbelt auf. Der Weg ist versperrt"
    g = "Nur ein schmaler Spalt bleibt. Und die Dunkelheit"

    intro = [start, a, b, c, d, e, f, g]

    choice_1 = 'Sich durch den kleinen Spalt zwängen'
    choice_2 = 'Mit Kraft und Gegenständen den Weg frei machen'
    choice_3 = 'Magie nutzen um sich zu befreien'
    choice_4 = 'Den Raum untersuchen und eine Lösung überlegen'

    answers = [choice_1, choice_2, choice_3, choice_4]

    buttons, y = standard_event_constructor(hero, intro, answers, screen)

    choice = buttons_clog.display_answers_clicked(buttons, screen)
    match choice:
        case 1:
            block_text = ('Es ist ein kleiner Spalt, aber theoretisch',
                    'Kann man sich da durch zwängen',
                    f'{hero.name} macht sich bereit und plant den Winkel',
                    'Mit dem er versucht sich durch den Spalt zu schieben')
            y = block_of_outro(hero, block_text, y, screen)

        case 2:
            block_text = (f'{hero.name} überlegt wie man den Felsen',
                    'Wieder hinfort rollen kann',
                    'Vielleicht ein gekonnter Stoß oder viel Kraft?',
                    f'Weiterhin schätzt {hero.name} seine Waffen ein',
                    'Können diese den nötigen Hebel liefern, den Felsen zu entfernen?')
            y = block_of_outro(hero, block_text, y, screen)

        case 3:
            block_text = ('Sicherlich kann ein mächtiger Zauber',
                    f'Den Weg frei machen! {hero.name} überlegt,',
                    'Welcher Zauber sich für diese Aufgabe eignet')
            y = block_of_outro(hero, block_text, y, screen)

        case 4:
            block_text = 'Template'
            y = block_of_outro(hero, block_text, y, screen)
    return None


def event_2_act_3(hero, stage, screen):

    start = ''
    a = ''
    b = ''
    c = ''

    intro = [start, a, b, c]

    choice_1 = ''
    choice_2 = ''
    choice_3 = ''

    answers = [choice_1, choice_2, choice_3]

    font,buttons,y=standard_event_constructor(hero,intro,answers,screen)

    choice = buttons_clog.display_answers_clicked(buttons, screen)
    match choice:
        case 1:
            raw_text = 'Template'
            y = display_outro(hero, raw_text, y, screen, font)


def event_template(hero, stage, screen):

    start = ''
    a = ''
    b = ''
    c = ''

    intro = [start, a, b, c]

    choice_1 = ''
    choice_2 = ''
    choice_3 = ''

    answers = [choice_1, choice_2, choice_3]

    font,buttons,y=standard_event_constructor(hero,intro,answers,screen)

    choice = buttons_clog.display_answers_clicked(buttons, screen)
    match choice:
        case 1:
            raw_text = 'Template'
            y = display_outro(hero, raw_text, y, screen, font)

