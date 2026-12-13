from casioplot import clear_screen, draw_string, getkey, show_screen


def main():
    last_key = None
    clear_screen()
    draw_string(8, 8, "Press any key")
    draw_string(8, 28, "Waiting for key...")
    show_screen()

    while True:
        key_code = getkey()
        if key_code != last_key:
            clear_screen()
            draw_string(8, 8, "Press any key")
            draw_string(8, 28, "Key code: " + str(key_code))
            show_screen()
            last_key = key_code


if __name__ == "__main__":
    main()
