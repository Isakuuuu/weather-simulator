import pygame


class RainParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 600
        self.length = 20
        self.color = (170, 205, 230)

    def update(self, dt, width, height):
        self.y += self.speed * dt

        if self.x >= width:
            self.x = width / 2

        if self.y - self.length > height:
            self.y = 0

    def draw(self, screen):
        pygame.draw.line(
            screen,
            self.color,
            (self.x, self.y - self.length),
            (self.x, self.y),
            2
        )