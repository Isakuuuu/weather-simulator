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
    "settings": ("Display settings", "Quit"),
    "display": ("Display mode", "Text size"),
    "confirm": ("Keep changes", "Revert")
}

SELECTORS = ("Display mode", "Text size")

# UI color palette
TEXT = (245, 245, 245)
MUTED_TEXT = (190, 190, 190)
ACCENT = (225, 225, 225)

PANEL_COLOR = (30, 30, 32, 50)
ROW_COLOR = (255, 255, 255, 26)
SELECTED_COLOR = (255, 255, 255, 89)
HOVER_COLOR = (255, 255, 255, 115)

VALUE_COLOR = (30, 30, 32, 50)
BORDER_COLOR = (255, 255, 255, 102)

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


def get_close_rect(panel, scale):
    size = round(28 * scale)

    return pygame.Rect(
        panel.right - size - round(12 * scale),
        panel.top + round(12 * scale),
        size,
        size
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
            ("Settings", scaled_rect(scale, 24, 24, 200, 38))
        ]

    panel = scaled_rect(
        scale, 24, 24, 460, 104 + len(items) * 40
    )

    rows = []

    for index, label in enumerate(items):
        rect = scaled_rect(
            scale, 40, 96 + index * 40, 428, 34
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
        panel, rows = get_layout(screen, self.page)
        scale = get_scale(screen)

        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and panel is not None
            and self.page != "confirm"
        ):
            close_rect = get_close_rect(panel, scale)

            if close_rect.collidepoint(event.pos):
                return self.back(current_mode)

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
            (x, panel.top + int(46 * scale)),
            color=MUTED_TEXT
        )

        draw_text(
            screen,
            "W/S: Navigate | A/D: Change | Enter: Select | ESC: Back",
            int((font_size - 5) * scale),
            (x, panel.bottom - int(20 * scale)),
            anchor="midleft",
            color=MUTED_TEXT
        )


        if self.page != "confirm":
            close_rect = get_close_rect(panel, scale)

            hovered = close_rect.collidepoint(pygame.mouse.get_pos())
            color = HOVER_COLOR if hovered else ROW_COLOR

            draw_glass(
                screen, close_rect, color,
                close_rect.height // 2
            )

            x, y = close_rect.center
            size = max(1, round(4 * scale))
            thickness = max(1, round(2 * scale))

            pygame.draw.line(
                screen, TEXT,
                (x - size, y - size),
                (x + size, y + size),
                thickness
            )

            pygame.draw.line(
                screen, TEXT,
                (x + size, y - size),
                (x - size, y + size),
                thickness
            )


    def draw_row(self, screen, label, rect, scale,
                 font_size, selected):

        color = SELECTED_COLOR if selected else ROW_COLOR

        if self.page == "scene":
            hovered = rect.collidepoint(pygame.mouse.get_pos())

            color = HOVER_COLOR if hovered else PANEL_COLOR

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
        self.live_status = "Offline"
        self.time_of_day = "Day"
        self.rain_level = "Off"
        self.cloud_level = "Low"
        self.manual_visibility = 0.0


    def get_layout(self, screen):
        scale = get_scale(screen)

        panel = scaled_rect(scale, 24, 208, 260, 212)

        buttons = [
            ("Live", scaled_rect(scale, 4, 4, 72, 28)),
            ("Manual", scaled_rect(scale, 80, 4, 72, 28)),
            ("Day", scaled_rect(scale, 10, 74, 118, 26)),
            ("Night", scaled_rect(scale, 132, 74, 118, 26))
        ]

        for index, level in enumerate(
            ("Off", "Low", "Medium", "High")
        ):
            buttons.append((
                f"Rain {level}",
                scaled_rect(scale, 10 + index * 61, 124, 57, 26)
            ))

        for index, level in enumerate(
            ("Low", "Medium", "High")
        ):
            buttons.append((
                f"Cloud {level}",
                scaled_rect(scale, 10 + index * 81, 174, 78, 26)
            ))

        return panel, buttons


    def draw_info(self, screen, weather, font_size):
        scale = get_scale(screen)
        text_scale = scale * FONT_SIZES[font_size] / 15

        card = scaled_rect(scale, 24, 72, 200, 126)

        draw_glass(
            screen, card, PANEL_COLOR,
            round(RADIUS_LARGE * scale)
        )

        temperature = weather["temperature_2m"] * 9 / 5 + 32
        wind = weather["wind_speed_10m"] / 1.609344
        rain_rate = get_rain_rate(weather)
        clouds = weather["cloud_cover"]

        if self.mode == "Manual":
            location = "Simulated weather"

        elif self.live_status == "Offline":
            location = "Fallback weather"

        else:
            location = "McKinney, TX"

        lines = [
            (location, 11, 9),
            (f"{temperature:.0f}°F", 24, 25),
            (f"Wind: {wind:.0f} mph", 11, 58),
            (f"Cloud coverage: {clouds}%", 11, 77),
            (f"Rainfall: {rain_rate:.1f} mm/h", 11, 96)
        ]

        for text, size, y in lines:
            draw_text(
                screen, text, round(size * text_scale),
                (
                    card.x + round(16 * scale),
                    card.y + round(y * scale)
                )
            )

        # Mode indicator
        status = scaled_rect(scale, 0, 24, 145, 30)
        status.right = screen.get_width() - round(24 * scale)

        draw_glass(
            screen, status, PANEL_COLOR,
            status.height // 2
        )

        status_text = (
            self.live_status
            if self.mode == "Live"
            else "Manual"
        )

        status_colors = {
            "Live": (255, 70, 70),
            "Manual": (140, 140, 140),
            "Offline": (230, 170, 60),
            "Stale": (230, 170, 60)
        }

        dot_color = status_colors[status_text]

        pygame.draw.circle(
            screen, dot_color,
            (
                status.x + round(18 * scale),
                status.centery
            ),
            max(1, round(4 * scale))
        )

        draw_text(
            screen, f"{status_text.upper()} MODE",
            round(10 * scale),
            (
                status.x + round(30 * scale),
                status.centery
            ),
            anchor="midleft"
        )


    def draw(self, screen, weather, dt, font_size):
        scale = get_scale(screen)
        text_scale = scale * FONT_SIZES[font_size] / 15

        panel, buttons = self.get_layout(screen)

        mouse_x, mouse_y = pygame.mouse.get_pos()

        mouse_pos = (
            mouse_x - panel.x,
            mouse_y - panel.y
        )

        self.draw_info(screen, weather, font_size)

        surface = pygame.Surface(
            panel.size, pygame.SRCALPHA
        )

        # Live / Manual toggle
        toggle = scaled_rect(scale, 0, 0, 156, 36)

        draw_glass(
            surface, toggle, PANEL_COLOR,
            toggle.height // 2
        )

        for label, rect in buttons[:2]:
            if label == self.mode:
                color = SELECTED_COLOR

            elif rect.collidepoint(mouse_pos):
                color = HOVER_COLOR

            else:
                color = None

            if color is not None:
                draw_glass(
                    surface, rect, color,
                    rect.height // 2
                )

            draw_text(
                surface, label, round(12 * text_scale),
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
            scale, 0, 46, 260, 166
        )

        draw_glass(
            manual, manual_rect, PANEL_COLOR,
            round(RADIUS_LARGE * scale)
        )

        sections = [
            ("TIME OF DAY", 58),
            ("RAIN", 108),
            ("CLOUD COVERAGE", 158)
        ]

        for title, y in sections:
            draw_text(
                manual, title,
                round(9 * text_scale),
                (round(10 * scale), round(y * scale))
            )

        selected = (
            self.time_of_day,
            f"Rain {self.rain_level}",
            f"Cloud {self.cloud_level}"
        )

        for label, rect in buttons[2:]:
            if label in selected:
                color = SELECTED_COLOR

            elif rect.collidepoint(mouse_pos):
                color = HOVER_COLOR

            else:
                color = ROW_COLOR

            draw_glass(
                manual, rect, color,
                round(RADIUS_SMALL * scale)
            )

            draw_text(
                manual, label.split()[-1],
                round(11 * text_scale),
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

            elif label.startswith("Rain "):
                self.rain_level = label.split()[-1]

            elif label.startswith("Cloud "):
                self.cloud_level = label.split()[-1]

            return True

        return False