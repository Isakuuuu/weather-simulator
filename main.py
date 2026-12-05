
import pygame

pygame.init()

FPS = 60

DESKTOP_WIDTH, DESKTOP_HEIGHT = pygame.display.get_desktop_sizes()[0]

WINDOW_WIDTH = min(1280, int(DESKTOP_WIDTH * 0.75))
WINDOW_HEIGHT = min(720, int(DESKTOP_HEIGHT * 0.75))

def set_display_mode(mode):
    if mode == "Fullscreen":
        return pygame.display.set_mode(
            (DESKTOP_WIDTH, DESKTOP_HEIGHT), pygame.FULLSCREEN
        )

    if mode == "Borderless":
        surface = pygame.display.set_mode(
            (DESKTOP_WIDTH, DESKTOP_HEIGHT), pygame.NOFRAME
        )
        pygame.display.set_window_position((0, 0))
        return surface

    surface = pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE
    )

    x = (DESKTOP_WIDTH - WINDOW_WIDTH) // 2
    y = (DESKTOP_HEIGHT - WINDOW_HEIGHT) // 2

    pygame.display.set_window_position((x, y))

    return surface

display_mode = "Borderless"
screen = set_display_mode(display_mode)

pygame.display.set_caption("Live Weather Simulator")

clock = pygame.time.Clock()
running = True

font = pygame.font.Font(None, 28)

controls_text = font.render(
    "F1 - Fullscreen | F2 - Borderless | F3 - Windowed | ESC - Quit",
    True,
    (220, 225, 235))

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F1:
                display_mode = "Fullscreen"
                screen = set_display_mode(display_mode)

            elif event.key == pygame.K_F2:
                display_mode = "Borderless"
                screen = set_display_mode(display_mode)

            elif event.key == pygame.K_F3:
                display_mode = "Windowed"
                screen = set_display_mode(display_mode)


    screen.fill((25, 35, 50))

    screen.blit(controls_text, (20, 20))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
