import random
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


def generate_noise(columns, rows, seed):
    rng = random.Random(seed)

    return [
        [rng.random() for _ in range(columns)]
        for _ in range(rows)
    ]


def sample_noise(grid, x, y):
    columns = len(grid[0])
    rows = len(grid)

    x *= columns
    y *= rows

    x0 = int(x) % columns
    y0 = int(y) % rows

    x1 = (x0 + 1) % columns
    y1 = (y0 + 1) % rows

    tx = x % 1
    ty = y % 1

    # Smooth interpolation
    tx = tx * tx * (3 - 2 * tx)
    ty = ty * ty * (3 - 2 * ty)

    top = lerp(grid[y0][x0], grid[y0][x1], tx)
    bottom = lerp(grid[y1][x0], grid[y1][x1], tx)

    return lerp(top, bottom, ty)


@lru_cache(maxsize=4)
def get_cloud_layer(width, height, cloud_cover, is_day):
    noise_width = 256
    noise_height = 128

    layer = pygame.Surface(
        (noise_width, noise_height),
        pygame.SRCALPHA
    )

    if cloud_cover == 0:
        return pygame.transform.smoothscale(
            layer, (width, height)
        )

    # Noise layers at different frequencies
    layers = [
        (generate_noise(8, 4, 42), 0.50),
        (generate_noise(16, 8, 43), 0.25),
        (generate_noise(32, 16, 44), 0.15),
        (generate_noise(64, 32, 45), 0.10)
    ]

    coverage = cloud_cover / 100
    threshold = lerp(0.75, 0.30, coverage)

    light_color = (
        (245, 245, 250) if is_day
        else (100, 105, 125)
    )

    shadow_color = (
        (130, 140, 155) if is_day
        else (35, 40, 55)
    )

    for y in range(noise_height):
        ny = y / (noise_height - 1)

        # Gradually fade clouds toward the horizon
        fade = max(0, min(1, (0.75 - ny) / 0.35))

        for x in range(noise_width):
            nx = x / (noise_width - 1)

            noise = sum(
                sample_noise(grid, nx, ny) * weight
                for grid, weight in layers
            )

            density = max(
                0, min(1, (noise - threshold) * 4)
            )

            alpha = round(density * fade * 230)

            color = lerp_color(
                light_color, shadow_color, density * 0.65
            )

            layer.set_at(
                (x, y), (*color, alpha)
            )

    return pygame.transform.smoothscale(
        layer, (width, height)
    )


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