def get_sky_color(is_day):
    if is_day == 1:
        return (110, 175, 235)

    return (12, 15, 28)

if __name__ == "__main__":
    print(get_sky_color(1))
    print(get_sky_color(0))