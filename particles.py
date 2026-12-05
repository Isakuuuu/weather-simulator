import random

import pygame


class RainParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        self.speed = random.uniform(500, 1000)
        self.length = random.randint(12, 28)
        self.thickness = random.randint(1, 2)

        brightness = random.randint(110, 200)

        self.color = (
            brightness,
            brightness + 20,
            brightness + 40
        )

    def reset(self, width):
        self.x = random.uniform(0, width)
        self.y = 0

    def update(self, dt, width, height):
        self.y += self.speed * dt

        if self.x >= width:
            self.x = random.uniform(0, width)

        if self.y - self.length > height:
            self.reset(width)

    def draw(self, screen):
        pygame.draw.line(
            screen,
            self.color,
            (self.x, self.y - self.length),
            (self.x, self.y),
            self.thickness
        )
