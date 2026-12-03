import sys

import requests
from bs4 import BeautifulSoup

URL = "https://docs.google.com/document/d/e/2PACX-1vSvM5gDlNvt7npYHhp_XfsJvuntUhq184By5xO_pA4b_gCWeXb6dM6ZxwN8rE6S4ghUsCj2VKR21oEP/pub"


def parse_google_doc(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if not rows:
            continue

        data = [
            [cell.get_text(strip=True) for cell in row.find_all(["td", "th"])]
            for row in rows
        ]

        headers = [h.lower() for h in data[0]]
        required = ["x-coordinate", "character", "y-coordinate"]

        if not all(col in headers for col in required):
            continue

        x_index = headers.index("x-coordinate")
        char_index = headers.index("character")
        y_index = headers.index("y-coordinate")

        result = []
        for row in data[1:]:
            if len(row) < max(x_index, char_index, y_index) + 1:
                continue
            result.append((int(row[x_index]), row[char_index], int(row[y_index])))

        if result:
            return result

    raise ValueError("Could not find the expected table.")


def build_grid(data):
    max_x = max(x for x, _, _ in data)
    max_y = max(y for _, _, y in data)

    grid = [[" " for _ in range(max_x + 1)] for _ in range(max_y + 1)]

    for x, char, y in data:
        grid[max_y - y][x] = char

    return grid


def display_grid(grid):
    for row in grid:
        print("".join(row))


def load_grid(url=None):
    if url is None:
        url = URL
    return build_grid(parse_google_doc(url))


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else URL
    grid = load_grid(url)
    print("Reconstructed grid:\n")
    display_grid(grid)


if __name__ == "__main__":
    main()