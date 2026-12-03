"""Convenience entry: parse/display, then recognize (same as running both scripts)."""

from parse_display import main as display_main
from recognize import main as recognize_main


def main():
    display_main()
    print()
    recognize_main()


if __name__ == "__main__":
    main()