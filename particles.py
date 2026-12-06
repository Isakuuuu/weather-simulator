import random

import pygame


class RainParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        self.speed = random.uniform(500, 1000)
        self.wind_x = 0.0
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

    def update(self, dt, width, height, wind_x):
        self.wind_x = wind_x

        self.y += self.speed * dt
        self.x += wind_x * dt


        if self.x >= width:
            self.x = 0
        elif self.x < 0:
            self.x = width

        if self.y - self.length > height:
            self.reset(width)

    def draw(self, screen):
        offset_x = (self.wind_x / self.speed) * self.length

        pygame.draw.line(
            screen,
            self.color,
            (self.x - offset_x, self.y - self.length),
            (self.x, self.y), self.thickness
            )


class RainSystem:
    def __init__(self):
        self.particles = []

    def set_density(self, count, width, height):
        count = max(0, int(count))

        while len(self.particles) < count:
            particle = RainParticle(
                random.uniform(0, width),
                random.uniform(0, height)
            )

            self.particles.append(particle)

        while len(self.particles) > count:
            self.particles.pop()

    def set_rainfall(self, rain_rate, width, height):
        count = round(rain_rate * 100)
        count = max(0, min(count, 1500))

        self.set_density(count, width, height)

    def update(self, dt, width, height, wind_x):
        for particle in self.particles:
            particle.update(dt, width, height, wind_x)

    def draw(self, screen):
        for particle in self.particles:
            particle.draw(screen)
