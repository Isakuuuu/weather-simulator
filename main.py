
import pygame

pygame.init()

WIDTH = 1280
HEIGHT = 720
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Live Weather Simulator")

clock = pygame.time.Clock()
running = True

font = pygame.font.Font(None, 24)
quit_text = font.render("ESC - Quit", True, (220, 225, 235))

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            running = False

    screen.fill((25, 35, 50))

    screen.blit(quit_text, (20, screen.get_height() - 40))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
