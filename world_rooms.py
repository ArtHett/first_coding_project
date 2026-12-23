from random import choices

import pygame


class Room:

    name = "Raum"
    image_path = None
    enter = True
    fight, elite, boss = False, False, False
    event = False
    rest = False
    merchant = False
    warp = False
    random = False
    color = (150, 150, 150)

    def __init__(self):
        if self.image_path is not None:
            self.image = pygame.image.load(self.image_path)
            self.image = pygame.transform.scale(self.image, (70, 70))
            self.rect = self.image.get_rect()
        else:
            self.image = None
            self.rect = None

    def __repr__(self):
        return self.name
    
    def get_color(self, inside):
        if inside:
            return (255, 255, 255)
        else:
            return self.color


enemy_room = 'images/rooms/enemy_room.png'
warp_room = 'images/rooms/warp_room.png'
event_room = 'images/rooms/event_room.png'
elite_room = 'images/rooms/elite_room.png'
bond_fire = 'images/rooms/bond_fire.png'
no_room = 'images/rooms/no_room.png'
merchant = 'images/rooms/merchant.png'
        

class EmptyRoom(Room):
    name = "LEERER RAUM"
    color = (50, 50, 50)
            
class EnemyRoom(Room):
    name = "GEGNERRAUM"
    image_path = enemy_room
    fight = True

class WarpRoom(Room):
    name = "WARP"
    image_path = warp_room
    warp = True

class EventRoom(Room):
    name = "EREIGNISRAUM"
    image_path = event_room
    event = True

class EliteRoom(Room):
    name = "ELITERAUM"
    image_path = elite_room
    elite = True

class BossRoom(Room):
    name = "BOSSRAUM"
    boss = True

class BondFire(Room):
    name = "LAGERPLATZ"
    image_path = bond_fire
    rest = True

class Merchant(Room):
    name = 'WANDERNDER HÄNDLER'
    image_path = merchant
    merchant = True

class NoRoom(Room):
    name = "WAND"
    image_path = no_room
    enter = False

class RandomRoom(Room):
    name = 'UNBEKANNTER RAUM'
    random = True
    color = (50, 50, 50)


o, e, w = EmptyRoom(), EnemyRoom(), WarpRoom()
r, b, q = EventRoom(), EliteRoom(), BossRoom()
ü, n, m = BondFire(), NoRoom(), Merchant()
c, x = RandomRoom(), None


def dungeon_by_stage(stage):

    if stage == 0:
        dungeon =  [[o, o, e],
                    [o, n, r],
                    [e, n, w]]
        
    elif stage in (1, 4, 7):
        dungeon = procedual_dungeon(stage)

    elif stage in (2, 5, 8):
        dungeon = procedual_dungeon_elite(stage)

    elif stage in (3, 6, 9):
        dungeon = [[o, o, ü, q]]
    
    return dungeon


def procedual_dungeon(stage):

    match stage:
        case 1:
            rnd_room = choices(
            population=[o, e, r, m],
            weights=[28, 40, 30, 2], k=12
            )

            template = [[o, o, x, x, x],
                        [o, o, x, x, x],
                        [x, x, x, ü, e],
                        [x, x, x, e, w]]
            l = 3 #NoRoom

        case 4:
            rnd_room = choices(
            population=[o, e, r, c, m],
            weights=[28, 35, 30, 5, 2], k=18
            )

            template = [[o, o, x, x, x, x],
                        [o, o, x, x, x, o],
                        [o, x, x, x, x, o],
                        [o, x, x, x, ü, e],
                        [x, x, x, x, e, w]]
            l = 4 #NoRoom

        case 7:
            rnd_room = choices(
            population=[o, e, r, c, m],
            weights=[25, 30, 28, 15, 2], k=28
            )

            template = [[o, o, x, x, x, x, x],
                        [o, o, x, x, x, x, o],
                        [o, x, x, x, x, x, o],
                        [o, x, x, x, x, x, o],
                        [o, x, x, x, x, ü, e],
                        [x, x, x, x, x, e, w]]
            l = 5 #NoRoom

    template = set_no_rooms(template, l)
    template = set_rooms(template, rnd_room)
    return template 


def procedual_dungeon_elite(stage):

    match stage:
        case 2:
            rnd_rooms = choices(
            population=[o, e, r, m],
            weights=[31, 30, 35, 4], k=17
            )

            template = [[o, o, x, x, x],
                        [o, o, x, x, x],
                        [x, x, x, x, x],
                        [x, x, x, ü, n],
                        [x, x, x, b, w]]
            l = 3 #NoRoom

        case 5:
            rnd_rooms = choices(
            population=[o, e, r, c, m],
            weights=[26, 27, 33, 10, 4], k=22
            )

            template = [[o, o, o, o, o, x],
                        [o, o, x, x, x, x],
                        [x, x, x, x, x, x],
                        [x, x, x, x, x, x],
                        [x, x, x, x, ü, n],
                        [x, o, o, o, b, w]]
            l = 5 #NoRoom

        case 8:
            rnd_rooms = choices(###
            population=[o, e, r, c, m],
            weights=[21, 25, 30, 20, 4], k=31
            )

            template = [[o, o, o, o, o, o, o],
                        [o, o, x, x, x, x, x],
                        [x, x, x, x, x, x, x],
                        [x, x, x, x, x, x, x],
                        [x, x, x, x, x, x, x],
                        [x, x, x, x, x, ü, n],
                        [o, o, o, o, o, b, w]]
            l = 6 #NoRoom

    template = set_no_rooms(template, l)
    template = set_rooms(template, rnd_rooms)
    return template


def set_rooms(template, rnd_rooms):

    i = 0
    for row in range(len(template)):
        for column in range(len(template[row])):
            if template[row][column] == x:
                template[row][column] = rnd_rooms[i]
                i += 1
    return template


def set_no_rooms(template, l):
    """Function to limit NoRoom generation"""
    rnd_rooms = choices(
        population=[x, n],
        weights=[75, 25], k=40
        )
    
    a, k = 0, 0

    for i, y in enumerate(template):
        for j, z in enumerate(y):
            if z == x:
                template[i][j] = rnd_rooms[a]
                a += 1
                if template[i][j] == n:
                    k += 1
                    if k == l:
                        return template                    
    return template

