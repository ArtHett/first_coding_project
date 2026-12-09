from time import sleep
import random
import math

import pygame


def draw_arrow(screen, x, y, size=60, color=(200, 200, 200), reverse=False):
    """draws arrow on position (x, y)."""
    a = 1 #only 1 or -1 for up or down arrow
    if reverse:
        a = -1

    points = ((x, y - a * size),
            (x + size * 0.5, y - a * size * 0.1),
            (x + size * 0.15, y - a * size * 0.1),
            (x + size * 0.15, y + a * size),
            (x - size * 0.15, y + a * size),
            (x - size * 0.15, y - a * size * 0.1),
            (x - size * 0.5, y - a * size * 0.1),)
    
    pygame.draw.polygon(screen, color, points, 0)# Füllung
    pygame.draw.polygon(screen, (100, 100, 100), points, 2)# Kontur
    pygame.display.flip(), sleep(0.6)


def defend_symbol(screen):
    '''Animation for defend-move'''
    shield_points = (
    (700, 550),   # oben Mitte (Spitze)
    (750, 565),   # oben rechts
    (750, 600),   # Mitte rechts
    (700, 660),   # unten Mitte (Spitze)
    (650, 600),   # Mitte links
    (650, 565),   # oben links
    )

    pygame.draw.polygon(screen, (100, 100, 100), shield_points, 0)
    pygame.draw.polygon(screen, (10, 10, 10), shield_points, 3)
    pygame.display.flip(), sleep(0.4)


def lightning_symbol(screen, x, y, size=100, color=(255, 255, 0)):
    """Zeichnet ein gefülltes Blitz-Symbol an Position (x, y)."""
    points = (
        (x + size * 0.4,  y - size),        # oben (Spitze)
        (x - size * 0.2,  y - size * 0.1),  # links Knick
        (x + size * 0.1,  y - size * 0.1),  # Mitte
        (x - size * 0.3,  y + size),        # unten (Spitze)
        (x + size * 0.2,  y + size * 0.1),  # rechts Knick
        (x - size * 0.1,  y + size * 0.1),  # Mitte
        )
    
    pygame.draw.polygon(screen, color, points, 0)# Füllung
    pygame.draw.polygon(screen, (150, 100, 0), points, 3)# Kontur
    pygame.display.flip()


def vertical_beam(screen, color=(255, 255, 255), factor=1):#standard attack
    '''enemy hit animation'''
    for i in range(4):
        pygame.draw.rect(
            screen, color,
            (645, 130, factor*(4 - i), 40 + i*80)
            )
        pygame.display.flip(), sleep(0.06 * factor)


def horizontal_beam(screen, color=(255, 255, 255), factor=1):
    '''alternative enemy hit animation'''
    for i in range(4):
        pygame.draw.rect(
            screen, color, 
            (550, 250, i*60, factor*(4 - i))
            )
        pygame.display.flip(), sleep(0.06 * factor)


def inflating_circle(screen, pos=None, color=None, power=12):
    '''inflating circle animation'''
    if color == None:
        for i in range(4):
            pygame.draw.circle(
                screen, (i*40, 0, 250 - i*40),
                (650, 240), 15 + i*7, 15 + i*3
                )
            pygame.display.flip(), sleep(0.1)
    else:
        for i in range(3):
            pygame.draw.circle(
                screen, color, pos, 2*power + i*power
            )
            pygame.draw.circle(
                screen, (50,50,50), pos, 2*power + i*power, 2
            )
            pygame.display.flip(), sleep(0.1)


def impact_marks(screen, x, y, impact=30, color=(0, 0, 0)):
    """Displays impactmarks on (x, y)"""
    pygame.draw.line(screen, color, (x, y), (x-impact, y-impact),
                     width=round(impact/10))
    pygame.draw.line(screen, color, (x, y), (x+impact, y-impact),
                     width=round(impact/10))
    pygame.display.flip(), sleep(0.5)


def draw_beam(screen, color=(255, 255, 255), enemy=False):
    """Zeichnet einen Strahl in 5 Segmenten, die sich nacheinander aufbauen."""
    if enemy:
        from_point = (680, 240)
        to_point = (600, 600)
    else:
        from_point = (600, 600)
        to_point = (680, 240)

    num_segments = 5
    dx = (to_point[0] - from_point[0]) / num_segments
    dy = (to_point[1] - from_point[1]) / num_segments

    max_width = 8
    min_width = 2
    
    for i in range(num_segments):
        # Segment-points
        seg_start = (from_point[0] + dx * i, from_point[1] + dy * i)
        seg_end = (from_point[0] + dx * (i + 1), from_point[1] + dy * (i + 1))
        #width decreases with i
        width = max_width - (max_width - min_width) * (i / (num_segments - 1))
        width = int(width)
        
        pygame.draw.line(screen, color, seg_start, seg_end, width)
        pygame.display.flip()
        sleep(0.1)
    sleep(0.1)


def draw_cross(screen, x, y, size=60, color=(255, 255, 255), border=(0, 0, 0)):
    """Draws cross on Position (x, y)."""
    arm_width = size * 0.3
    arm_length = size

    pygame.draw.rect(
        screen, border,
        (x - arm_length, y - arm_width / 2, arm_length * 2, arm_width)
    )

    pygame.draw.rect(
        screen, border,
        (x - arm_width / 2, y - arm_length, arm_width, arm_length * 2)
    )
    
    pygame.draw.rect(
        screen, color,
        (x - arm_length + 2, y - arm_width / 2 + 2, arm_length * 2 - 4, arm_width - 4)
    )

    pygame.draw.rect(
        screen, color,
        (x - arm_width / 2 + 2, y - arm_length + 2, arm_width - 4, arm_length * 2 - 4)
    )
    pygame.display.flip(), sleep(0.6)


def poison_bubbles(screen, pos=(750, 250), color=(0, 200, 0), enemy=False):
    """Shows ascending Poison-bubbles (Poison-Effect)."""
    if enemy:
        base_x, base_y = pos
    else:
        base_x, base_y = 680, 230
    
    bubbles = (
        (base_x - 15, base_y - 13, 7),
        (base_x + 14, base_y - 29, 9),
        (base_x - 7,  base_y - 44, 6),
        (base_x + 22, base_y - 60, 7),
        (base_x - 34, base_y - 70, 10)
    )
    
    for bx, by, radius in bubbles:
        pygame.draw.circle(screen, color, (bx, by), radius)
        pygame.draw.circle(screen, (0, 100, 0), (bx, by), radius, 2)
        pygame.display.flip(),sleep(0.4)


def frost_snow(screen, pos=(600, 170), color=(200, 200, 255), enemy=False):
    """Simple Snow/Frost-effekt."""
    if enemy:
        x, y = 450, 550
    else:
        x, y = pos
    
    for i in range(5):
        y += random.randint(24, 34)
        for step in range(5):
            pygame.draw.circle(screen, color, (x + step * 40, y), 3)
        x += random.randint(-30, 30)
        pygame.display.flip(), sleep(0.4)


def draw_hexagram(screen, pos, color, size=60):
    """Draws hexagram in circle"""
    cx, cy = pos
    radius = size
    
    pygame.draw.circle(screen, color, (cx, cy), radius, 5)
    
    triangle1 = []
    for i in range(3):
        angle = math.radians(-90 + i * 120)
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        triangle1.append((x, y))
    
    triangle2 = []
    for i in range(3):
        angle = math.radians(90 + i * 120)
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        triangle2.append((x, y))
    
    pygame.draw.polygon(screen, color, triangle1, 5)
    pygame.draw.polygon(screen, color, triangle2, 5)
    pygame.display.flip(), sleep(1)

