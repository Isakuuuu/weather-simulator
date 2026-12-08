

def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(color_a, color_b, t):
    return (
        round(lerp(color_a[0], color_b[0], t)),
        round(lerp(color_a[1], color_b[1], t)),
        round(lerp(color_a[2], color_b[2], t))
    )


def get_sky_color(is_day):
    if is_day == 1:
        return (110, 175, 235)

    return (12, 15, 28)


if __name__ == "__main__":
    print(get_sky_color(1))
    print(get_sky_color(0))

    print(lerp(10, 20, 0.5))

    print(lerp_color(
        (110, 175, 235),
        (125, 130, 140),
        0.5
    ))