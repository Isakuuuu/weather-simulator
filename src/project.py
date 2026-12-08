import os

import pygame

from display import Display
from environment import (
    get_cloud_layer,
    get_horizon_color,
    get_sky_color,
    get_sky_gradient,
)
from particles import RainSystem
from ui import Menu, WeatherControls
from weather import (
    get_custom_weather,
    get_rain_rate,
    get_wind_velocity,
    try_get_weather,
)

FPS = 60

WEATHER_REFRESH_MS = 300000

def draw_scene(screen, sky_color, horizon_color):
    width, height = screen.get_size()

    gradient = get_sky_gradient(
        width, height, sky_color, horizon_color
    )

    screen.blit(gradient, (0, 0))


def handle_action(action, display, menu):
    if action == "Quit":
        return False

    if action in ("Apply display changes", "Apply and back"):
        menu.confirm_return_page = (
            "settings" if action == "Apply and back"
            else "display"
        )

        if display.request_mode(menu.display_choice):
            menu.show("confirm")

    elif action == "Keep changes":
        display.keep()
        menu.display_choice = display.mode
        menu.show(menu.confirm_return_page)

    elif action == "Revert":
        display.revert()
        menu.display_choice = display.mode
        menu.show(menu.confirm_return_page)

    return True


def apply_weather(weather, rain, screen):
    width, height = screen.get_size()

    rain_rate = get_rain_rate(weather)
    wind_x = get_wind_velocity(weather)

    sky_color = get_sky_color(
        weather["is_day"],
        weather["cloud_cover"]
    )

    horizon_color = get_horizon_color(
        weather["is_day"],
        weather["cloud_cover"]
    )

    rain.set_rainfall(rain_rate, width, height)

    return wind_x, sky_color, horizon_color


def main():
    os.environ["SDL_WINDOWS_DPI_AWARENESS"] = "permonitorv2"
    os.environ["SDL_WINDOWS_DPI_SCALING"] = "0"
    
    pygame.init()

    live_weather = try_get_weather(33.1972, -96.6398)

    has_live_weather = live_weather is not None

    if live_weather is None:
        live_weather = get_custom_weather(1, "Off", "Low")

    weather = live_weather

    rain_rate = get_rain_rate(weather)
    wind_x = get_wind_velocity(weather)

    sky_color = get_sky_color(weather["is_day"], weather["cloud_cover"])

    horizon_color = get_horizon_color(weather["is_day"],weather["cloud_cover"])

    print(f"Rainfall rate: {rain_rate:.2f} mm/h")

    display = Display()

    print("Desktop:", pygame.display.get_desktop_sizes())
    print("Surface:", display.screen.get_size())
    print("Window:", pygame.display.get_window_size())
    print("Supported resolutions:", pygame.display.list_modes())
    print("Refresh rate:", pygame.display.get_current_refresh_rate())
    print("VSync:", pygame.display.is_vsync())

    menu = Menu(display.mode)
    controls = WeatherControls()

    controls.live_status = (
        "Live" if has_live_weather else "Offline"
    )

    next_refresh = pygame.time.get_ticks() + WEATHER_REFRESH_MS

    clock = pygame.time.Clock()
    running = True

    width, height = display.screen.get_size()

    rain = RainSystem()
    cloud_offset = 0.0

    wind_x, sky_color, horizon_color = apply_weather(
        weather, rain, display.screen
    )

    while running:
        dt = clock.tick(FPS) / 1000.0
        if display.expired():
            handle_action("Revert", display, menu)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if menu.page == "scene" and controls.handle_event(
                event, display.screen
            ):
                if controls.mode == "Live":
                    weather = live_weather

                else:
                    is_day = 1 if controls.time_of_day == "Day" else 0

                    weather = get_custom_weather(
                        is_day,
                        controls.rain_level,
                        controls.cloud_level
                    )

                wind_x, sky_color, horizon_color = apply_weather(
                    weather, rain, display.screen
                )

                continue

            action = menu.handle_event(
                event, display.screen, display.mode
            )

            running = handle_action(action, display, menu)

            if not running:
                break

        if not running:
            break

        # Refresh live weather
        if (
            controls.mode == "Live"
            and pygame.time.get_ticks() >= next_refresh
        ):
            updated_weather = try_get_weather(33.1972, -96.6398)

            if updated_weather is not None:
                live_weather = updated_weather
                weather = live_weather

                has_live_weather = True
                controls.live_status = "Live"

                wind_x, sky_color, horizon_color = apply_weather(
                    weather, rain, display.screen
                )

            else:
                controls.live_status = (
                    "Stale" if has_live_weather else "Offline"
                )

            next_refresh = (
                pygame.time.get_ticks() + WEATHER_REFRESH_MS
            )

        draw_scene(display.screen, sky_color, horizon_color)

        width, height = display.screen.get_size()

        # Procedural clouds
        cloud_layer = get_cloud_layer(
            width,
            height,
            weather["cloud_cover"],
            weather["is_day"]
        )

        cloud_offset = (cloud_offset + wind_x * 0.1 * dt) % width

        display.screen.blit(cloud_layer, (int(cloud_offset), 0))
        display.screen.blit(cloud_layer, (int(cloud_offset) - width, 0))

        # Rain particles
        rain.update(dt, width, height, wind_x)
        rain.draw(display.screen)

        menu.draw(
            display.screen,
            display.mode,
            display.seconds_left()
        )

        if menu.page == "scene":
            controls.draw(
                display.screen,
                weather,
                dt,
                menu.font_size
            )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
