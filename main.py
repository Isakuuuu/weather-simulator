
import pygame

pygame.init()

WIDTH = 1920
HEIGHT = 1080
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Live Weather Simulator")

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((25, 35, 50))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
