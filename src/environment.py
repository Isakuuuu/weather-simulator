from functools import lru_cache

import pygame


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(color_a, color_b, t):
    return (
        round(lerp(color_a[0], color_b[0], t)),
        round(lerp(color_a[1], color_b[1], t)),
        round(lerp(color_a[2], color_b[2], t))
    )


def get_sky_color(is_day, cloud_cover):
    if is_day == 1:
        clear = (110, 175, 235)
        overcast = (125, 130, 140)
    else:
        clear = (12, 15, 28)
        overcast = (38, 40, 48)

    t = cloud_cover / 100

    return lerp_color(clear, overcast, t)


def get_horizon_color(is_day, cloud_cover):
    if is_day == 1:
        clear = (244, 220, 177)
        overcast = (180, 179, 174)
    else:
        clear = (48, 40, 60)
        overcast = (77, 76, 72)

    t = cloud_cover / 100

    return lerp_color(clear, overcast, t)


@lru_cache(maxsize=2)
def get_sky_gradient(width, height, sky_color, horizon_color):
    gradient = pygame.Surface((width, height))

    for y in range(height):
        t = y / max(1, height - 1)

        color = lerp_color(sky_color, horizon_color, t)

        pygame.draw.line(
            gradient,
            color,
            (0, y),
            (width - 1, y)
        )

    return gradient


if __name__ == "__main__":
    print(get_sky_color(1, 0))
    print(get_sky_color(1, 100))
    print(get_sky_color(0, 0))
    print(get_sky_color(0, 100))

    print(lerp(10, 20, 0.5))

    print(lerp_color(
        (110, 175, 235),
        (125, 130, 140),
        0.5
    ))