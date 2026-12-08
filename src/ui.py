from functools import lru_cache

import pygame

from weather import WEATHER_PRESETS

DISPLAY_MODES = ("Fullscreen", "Borderless", "Windowed")

FONT_SIZES = {
    "Small": 12,
    "Medium": 15,
    "Large": 18
}

MENU_ITEMS = {
    "scene": ("Settings",),
    "settings": (
        "Weather settings",
        "Display settings",
        "Back",
        "Quit"
    ),
    "weather": (
        "Live weather",
        *WEATHER_PRESETS,
        "Back"
    ),
    "display": (
        "Display mode",
        "Text size",
        "Apply display changes",
        "Back"
    ),
    "confirm": ("Keep changes", "Revert")
}

SELECTORS = ("Display mode", "Text size")

# UI color palette
TEXT = (235, 240, 243)
MUTED_TEXT = (160, 180, 190)
ACCENT = (145, 199, 194)
ROW_COLOR = (38, 54, 65)
SELECTED_COLOR = (54, 80, 90)
VALUE_COLOR = (23, 40, 47)


# Layout and rendering utilities

def get_scale(screen):
    width, height = screen.get_size()
    return min(width / 1280, height / 800)


@lru_cache(maxsize=32)
def get_font(size):
    return pygame.font.SysFont("segoeui", size, bold=True)


@lru_cache(maxsize=4)
def get_panel(size):
    panel = pygame.Surface(size, pygame.SRCALPHA)
    panel.fill((16, 27, 36, 210))

    return panel


def draw_text(screen, text, size, position, anchor="topleft",
              color=TEXT):
    font = get_font(max(1, size))
    surface = font.render(text, True, color)
    rect = surface.get_rect(**{anchor: position})

    screen.blit(surface, rect)


def scaled_rect(scale, x, y, width, height):
    return pygame.Rect(
        round(x * scale),
        round(y * scale),
        max(1, round(width * scale)),
        max(1, round(height * scale))
    )


def get_layout(screen, page):
    scale = get_scale(screen)
    items = MENU_ITEMS[page]

    if page == "scene":
        return None, [
            ("Settings", scaled_rect(scale, 24, 24, 220, 46))
        ]

    panel = scaled_rect(
        scale, 24, 24, 660, 144 + len(items) * 54
    )

    rows = []

    for index, label in enumerate(items):
        rect = scaled_rect(
            scale, 44, 128 + index * 54, 620, 46
        )

        rows.append((label, rect))

    return panel, rows


def selector_parts(rect):
    value_rect = rect.copy()

    value_rect.left = rect.left + int(rect.width * 0.52)
    value_rect.width = rect.right - value_rect.left

    arrow_width = min(rect.height, value_rect.width // 3)

    left = pygame.Rect(
        value_rect.left, rect.top, arrow_width, rect.height
    )

    right = pygame.Rect(
        rect.right - arrow_width,
        rect.top,
        arrow_width,
        rect.height
    )

    return value_rect, left, right


def draw_arrow(screen, rect, direction, scale):
    x, y = rect.center
    size = max(2, int(5 * scale))

    points = [
        (x + direction * size, y),
        (x - direction * size, y - size),
        (x - direction * size, y + size)
    ]

    pygame.draw.polygon(screen, ACCENT, points)


# Menu state and interaction

class Menu:
    def __init__(self, display_mode):
        self.confirm_return_page = "display"
        self.page = "scene"
        self.selected = 0

        self.display_choice = display_mode
        self.font_size = "Medium"

    def show(self, page):
        self.page = page
        self.selected = 1 if page == "confirm" else 0

    def back(self, current_mode):
        if self.page == "confirm":
            return "Revert"

        if self.page == "display" and self.display_choice != current_mode:
            return "Apply and back"

        previous_pages = {
            "scene": "settings",
            "settings": "scene",
            "display": "settings",
            "weather": "settings"
        }

        self.show(previous_pages[self.page])
        return None

    def cycle(self, label, direction):
        if label == "Display mode":
            index = DISPLAY_MODES.index(self.display_choice)

            self.display_choice = DISPLAY_MODES[
                (index + direction) % len(DISPLAY_MODES)
            ]

        elif label == "Text size":
            sizes = tuple(FONT_SIZES)
            index = sizes.index(self.font_size)

            self.font_size = sizes[
                (index + direction) % len(sizes)
            ]

    def activate(self, label, current_mode):
        if label == "Settings":
            self.show("settings")

        elif label == "Weather settings":
            self.show("weather")

        elif label == "Display settings":
            self.display_choice = current_mode
            self.show("display")

        elif label == "Back":
            return self.back(current_mode)

        elif label in SELECTORS:
            self.cycle(label, 1)

        else:
            return label

        return None

    def handle_event(self, event, screen, current_mode):
        _, rows = get_layout(screen, self.page)

        if event.type == pygame.KEYDOWN:
            return self.handle_keyboard(event, rows, current_mode)

        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            return self.handle_mouse(event, rows, current_mode)

        return None

    def handle_keyboard(self, event, rows, current_mode):
        if event.key == pygame.K_ESCAPE:
            return self.back(current_mode)

        if event.key in (pygame.K_w, pygame.K_UP):
            self.selected = (self.selected - 1) % len(rows)

        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.selected = (self.selected + 1) % len(rows)

        elif event.key in (pygame.K_a, pygame.K_LEFT):
            self.cycle(rows[self.selected][0], -1)

        elif event.key in (pygame.K_d, pygame.K_RIGHT):
            self.cycle(rows[self.selected][0], 1)

        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return self.activate(
                rows[self.selected][0], current_mode
            )

        return None

    def handle_mouse(self, event, rows, current_mode):
        for index, (label, rect) in enumerate(rows):
            if not rect.collidepoint(event.pos):
                continue

            self.selected = index

            if event.type != pygame.MOUSEBUTTONDOWN:
                return None

            if event.button != 1:
                return None

            if label in SELECTORS:
                _, left, right = selector_parts(rect)

                if left.collidepoint(event.pos):
                    self.cycle(label, -1)

                elif right.collidepoint(event.pos):
                    self.cycle(label, 1)

                return None

            return self.activate(label, current_mode)

        return None

    # Menu rendering

    def draw(self, screen, current_mode, seconds_left):
        scale = get_scale(screen)
        font_size = FONT_SIZES[self.font_size]

        panel, rows = get_layout(screen, self.page)

        if panel is not None:
            self.draw_panel(
                screen, panel, scale, font_size,
                current_mode, seconds_left
            )

        for index, (label, rect) in enumerate(rows):
            self.draw_row(
                screen, label, rect, scale,
                font_size, index == self.selected
            )

    def draw_panel(self, screen, panel, scale, font_size,
                   current_mode, seconds_left):

        screen.blit(get_panel(panel.size), panel.topleft)

        pygame.draw.rect(
            screen, (80, 100, 112), panel,
            width=max(1, int(scale))
        )

        titles = {
            "settings": "SETTINGS",
            "display": "DISPLAY SETTINGS",
            "confirm": "KEEP DISPLAY CHANGES?",
            "weather": "WEATHER SETTINGS",
        }

        if self.page == "confirm":
            subtitle = f"Reverting in {seconds_left} seconds"

        elif self.page == "display":
            subtitle = f"Current mode: {current_mode}"

        else:
            subtitle = "Live Weather Simulator"

        x = panel.left + int(20 * scale)

        draw_text(
            screen, titles[self.page],
            int((font_size + 8) * scale),
            (x, panel.top + int(18 * scale))
        )

        draw_text(
            screen, subtitle,
            int((font_size - 3) * scale),
            (x, panel.top + int(65 * scale)),
            color=MUTED_TEXT
        )

        draw_text(
            screen,
            "W/S: Navigate  |  A/D: Change  |  ESC: Back",
            int((font_size - 5) * scale),
            (x, panel.bottom - int(30 * scale)),
            anchor="midleft",
            color=MUTED_TEXT
        )

    def draw_row(self, screen, label, rect, scale,
                 font_size, selected):

        color = SELECTED_COLOR if selected else ROW_COLOR

        pygame.draw.rect(screen, color, rect)

        if label in SELECTORS:
            value_rect, left, right = selector_parts(rect)

            pygame.draw.rect(screen, VALUE_COLOR, value_rect)

            value = (
                self.display_choice
                if label == "Display mode"
                else self.font_size
            )

            draw_text(
                screen, value,
                int(font_size * scale),
                value_rect.center,
                anchor="center"
            )

            draw_arrow(screen, left, -1, scale)
            draw_arrow(screen, right, 1, scale)

        if label == "Settings":
            label = "Settings [ESC]"

        draw_text(
            screen, label,
            int(font_size * scale),
            (rect.left + int(14 * scale), rect.centery),
            anchor="midleft"
        )

        if selected:
            pygame.draw.rect(
                screen, ACCENT, rect,
                width=max(1, int(scale))
            )

            pygame.draw.rect(
                screen, ACCENT,
                (rect.left, rect.top,
                 max(1, int(3 * scale)), rect.height)
            )
