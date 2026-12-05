
import pygame

from display import Display
from ui import Menu

FPS = 60
BACKGROUND_COLOR = (25, 35, 50)


def draw_scene(screen):
    screen.fill(BACKGROUND_COLOR)


def handle_action(action, display, menu):
    if action == "Quit":
        return False

    if action == "Apply display changes":
        if display.request_mode(menu.display_choice):
            menu.show("confirm")

    elif action == "Keep changes":
        display.keep()
        menu.display_choice = display.mode
        menu.show("display")

    elif action == "Revert":
        display.revert()
        menu.display_choice = display.mode
        menu.show("display")

    return True


def main():
    pygame.init()

    display = Display()

    print("Desktop:", pygame.display.get_desktop_sizes())
    print("Surface:", display.screen.get_size())

    menu = Menu(display.mode)

    clock = pygame.time.Clock()
    running = True

    while running:
        if display.expired():
            handle_action("Revert", display, menu)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            action = menu.handle_event(
                event, display.screen, display.mode
            )

            running = handle_action(action, display, menu)

            if not running:
                break

        if not running:
            break

        draw_scene(display.screen)

        menu.draw(
            display.screen,
            display.mode,
            display.seconds_left()
        )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
