
import pygame


class Display:
    def __init__(self):
        self.desktop_width, self.desktop_height = (
            pygame.display.get_desktop_sizes()[0]
        )

        self.window_width = min(1280, int(self.desktop_width * 0.75))
        self.window_height = min(720, int(self.desktop_height * 0.75))

        self.mode = "Borderless"
        self.previous_mode = None
        self.confirm_until = 0

        self.screen = self.set_mode(self.mode)

        pygame.display.set_caption("Live Weather Simulator")

    def set_mode(self, mode):
        if mode == "Fullscreen":
            return pygame.display.set_mode(
                (self.desktop_width, self.desktop_height),
                pygame.FULLSCREEN
            )

        if mode == "Borderless":
            screen = pygame.display.set_mode(
                (self.desktop_width, self.desktop_height),
                pygame.NOFRAME
            )

            pygame.display.set_window_position((0, 0))
            return screen

        screen = pygame.display.set_mode(
            (self.window_width, self.window_height),
            pygame.RESIZABLE
        )

        x = (self.desktop_width - self.window_width) // 2
        y = (self.desktop_height - self.window_height) // 2

        pygame.display.set_window_position((x, y))

        return screen

    def request_mode(self, mode):
        if mode == self.mode:
            return False

        self.screen = self.set_mode(mode)

        self.previous_mode = self.mode
        self.mode = mode
        self.confirm_until = pygame.time.get_ticks() + 10000

        return True

    def keep(self):
        self.previous_mode = None
        self.confirm_until = 0

    def revert(self):
        if self.previous_mode is not None:
            self.screen = self.set_mode(self.previous_mode)
            self.mode = self.previous_mode

        self.keep()

    def expired(self):
        return (
            self.previous_mode is not None
            and pygame.time.get_ticks() >= self.confirm_until
        )

    def seconds_left(self):
        return max(
            0,
            (self.confirm_until - pygame.time.get_ticks() + 999) // 1000
        )
