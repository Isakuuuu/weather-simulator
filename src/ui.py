from functools import lru_cache

import pygame

from weather import get_rain_rate

DISPLAY_MODES = ("Fullscreen", "Borderless", "Windowed")

FONT_SIZES = {
    "Small": 12,
    "Medium": 15,
    "Large": 18
}

MENU_ITEMS = {
    "scene": ("Settings",),
    "settings": (
        "Display settings", 
        "Back", 
        "Quit"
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
TEXT = (245, 245, 245)
MUTED_TEXT = (190, 190, 190)
ACCENT = (225, 225, 225)

PANEL_COLOR = (24, 24, 27, 215)
ROW_COLOR = (48, 48, 52, 235)
SELECTED_COLOR = (100, 100, 105, 245)
VALUE_COLOR = (32, 32, 35, 240)

BORDER_COLOR = (150, 150, 155, 180)

RADIUS_LARGE = 22
RADIUS_MEDIUM = 16
RADIUS_SMALL = 12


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


def draw_glass(screen, rect, color, radius):
    surface = pygame.Surface(rect.size, pygame.SRCALPHA)

    pygame.draw.rect(
        surface, color, surface.get_rect(),
        border_radius=radius
    )

    pygame.draw.rect(
        surface, BORDER_COLOR, surface.get_rect(),
        width=1, border_radius=radius
    )

    screen.blit(surface, rect.topleft)


def get_layout(screen, page):
    scale = get_scale(screen)
    items = MENU_ITEMS[page]

    if page == "scene":
        return None, [
            ("Settings", scaled_rect(scale, 24, 24, 340, 46))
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
            "display": "settings"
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

        draw_glass(
            screen, panel, PANEL_COLOR,
            round(RADIUS_LARGE * scale)
        )

        titles = {
            "settings": "SETTINGS",
            "display": "DISPLAY SETTINGS",
            "confirm": "KEEP DISPLAY CHANGES?"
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

        if self.page == "scene":
            color = PANEL_COLOR

        draw_glass(
            screen, rect, color,
            round(RADIUS_MEDIUM * scale)
        )

        if label in SELECTORS:
            value_rect, left, right = selector_parts(rect)

            draw_glass(
                screen, value_rect, VALUE_COLOR,
                round(RADIUS_SMALL * scale)
            )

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


class WeatherControls:
    def __init__(self):
        self.mode = "Live"
        self.time_of_day = "Day"
        self.condition = "Clear"
        self.manual_visibility = 0.0


    def get_layout(self, screen):
        scale = get_scale(screen)

        panel = scaled_rect(scale, 24, 246, 340, 264)

        buttons = [
            ("Live", scaled_rect(scale, 6, 6, 162, 44)),
            ("Manual", scaled_rect(scale, 172, 6, 162, 44)),
            ("Day", scaled_rect(scale, 12, 100, 154, 36)),
            ("Night", scaled_rect(scale, 174, 100, 154, 36)),
            ("Clear", scaled_rect(scale, 12, 166, 154, 38)),
            ("Overcast", scaled_rect(scale, 174, 166, 154, 38)),
            ("Rain", scaled_rect(scale, 12, 212, 154, 38)),
            ("Heavy rain", scaled_rect(scale, 174, 212, 154, 38))
        ]

        return panel, buttons


    def draw_info(self, screen, weather):
        scale = get_scale(screen)

        card = scaled_rect(scale, 24, 84, 340, 150)

        draw_glass(
            screen, card, PANEL_COLOR,
            round(RADIUS_LARGE * scale)
        )

        temperature = weather["temperature_2m"] * 9 / 5 + 32
        wind = weather["wind_speed_10m"] / 1.609344
        rain_rate = get_rain_rate(weather)
        clouds = weather["cloud_cover"]

        location = (
            "McKinney, TX" if self.mode == "Live"
            else "Simulated weather"
        )

        lines = [
            (location, 13, 12),
            (f"{temperature:.0f} F", 30, 32),
            (f"Wind: {wind:.0f} mph", 12, 76),
            (f"Cloud coverage: {clouds}%", 12, 96),
            (f"Rainfall: {rain_rate:.1f} mm/h", 12, 116)
        ]

        for text, size, y in lines:
            draw_text(
                screen, text, round(size * scale),
                (
                    card.x + round(16 * scale),
                    card.y + round(y * scale)
                )
            )

        # Mode indicator
        status = scaled_rect(scale, 0, 24, 170, 36)
        status.right = screen.get_width() - round(24 * scale)

        draw_glass(
            screen, status, PANEL_COLOR,
            status.height // 2
        )

        dot_color = (
            (255, 70, 70) if self.mode == "Live"
            else (140, 140, 140)
        )

        pygame.draw.circle(
            screen, dot_color,
            (
                status.x + round(18 * scale),
                status.centery
            ),
            max(1, round(4 * scale))
        )

        draw_text(
            screen, f"{self.mode.upper()} MODE",
            round(12 * scale),
            (
                status.x + round(30 * scale),
                status.centery
            ),
            anchor="midleft"
        )


    def draw(self, screen, weather, dt):
        scale = get_scale(screen)
        panel, buttons = self.get_layout(screen)

        self.draw_info(screen, weather)

        surface = pygame.Surface(
            panel.size, pygame.SRCALPHA
        )

        # Live / Manual pill
        toggle = scaled_rect(scale, 0, 0, 340, 56)

        draw_glass(
            surface, toggle, PANEL_COLOR,
            toggle.height // 2
        )

        for label, rect in buttons[:2]:
            color = (
                SELECTED_COLOR if label == self.mode
                else ROW_COLOR
            )

            draw_glass(
                surface, rect, color,
                rect.height // 2
            )

            draw_text(
                surface, label, round(14 * scale),
                rect.center, anchor="center"
            )

        screen.blit(surface, panel.topleft)

        # Manual panel animation
        if self.mode == "Manual":
            self.manual_visibility = min(
                1.0, self.manual_visibility + dt * 6
            )
        else:
            self.manual_visibility = max(
                0.0, self.manual_visibility - dt * 6
            )

        if self.manual_visibility == 0:
            return

        manual = pygame.Surface(
            panel.size, pygame.SRCALPHA
        )

        manual_rect = scaled_rect(
            scale, 0, 68, 340, 196
        )

        draw_glass(
            manual, manual_rect, PANEL_COLOR,
            round(RADIUS_LARGE * scale)
        )

        draw_text(
            manual, "TIME OF DAY",
            round(10 * scale),
            (round(12 * scale), round(82 * scale))
        )

        draw_text(
            manual, "WEATHER CONDITIONS",
            round(10 * scale),
            (round(12 * scale), round(148 * scale))
        )

        for label, rect in buttons[2:]:
            color = (
                SELECTED_COLOR
                if label in (self.time_of_day, self.condition)
                else ROW_COLOR
            )

            draw_glass(
                manual, rect, color,
                round(RADIUS_MEDIUM * scale)
            )

            draw_text(
                manual, label, round(14 * scale),
                rect.center, anchor="center"
            )

        manual.set_alpha(
            round(self.manual_visibility * 255)
        )

        screen.blit(manual, panel.topleft)


    def handle_event(self, event, screen):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return False

        if event.button != 1:
            return False

        panel, buttons = self.get_layout(screen)
        if self.mode == "Live":
            buttons = buttons[:2]

        mouse_pos = (
            event.pos[0] - panel.x,
            event.pos[1] - panel.y
        )

        for label, rect in buttons:
            if not rect.collidepoint(mouse_pos):
                continue

            if label in ("Live", "Manual"):
                self.mode = label

            elif label in ("Day", "Night"):
                self.time_of_day = label

            else:
                self.condition = label

            return True

        return False