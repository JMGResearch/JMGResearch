"""Draws the pictures of the homepage as SVG files. Needs nothing but Python.

Everything is made of small squares, like the sectors of a disk. Text is drawn from the outlines in
letters.json: it looks the same on every device, and because its width is known, nothing can run out
of its card.
"""
import json
import os
import random
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "letters.json"), encoding="utf-8") as file:
    LETTERS = json.load(file)

# Red, amber and blue are High, Medium and Low, as in the reports of the toolkits.
# "raw" are sectors that nobody has looked at yet, "calm" are the same sectors after the scan.
THEMES = {
    "light": {
        "ink": "#1d2330", "soft": "#5b6570", "link": "#2c5f9e", "card": "#ffffff", "line": "#d1d9e0",
        "high": "#b42318", "medium": "#c77700", "low": "#2c5f9e",
        "raw": ("#c3ccd5", "#a9b4bf", "#8b98a5"), "calm": ("#eef1f4", "#e4e9ee", "#d5dce4"),
    },
    "dark": {
        "ink": "#e6e9ec", "soft": "#9aa5b0", "link": "#8fbcf0", "card": "#0d1117", "line": "#3d444d",
        "high": "#e5484d", "medium": "#d28e05", "low": "#4b90e6",
        "raw": ("#2c3743", "#3d4b5a", "#566779"), "calm": ("#161c24", "#1c242e", "#26303c"),
    },
}

WIDTH = 412   # a card with its margin. Two fit next to each other on a computer, one on a phone
MARGIN = 22   # from the edge of a card to what is in it
COLUMN = 140  # where the text of a card starts
SIZE = 16.5   # of normal text


def text_width(words, size, font="regular"):
    shapes, pairs = LETTERS[font]["letters"], LETTERS[font]["pairs"]
    units = sum(shapes[letter][0] for letter in words)
    units += sum(pairs.get(first + second, 0) for first, second in zip(words, words[1:]))
    return units * size / LETTERS["unit"]


def wrap(words, size, room, font="regular"):
    """Breaks a text into lines that fit into the room."""
    lines = [""]
    for word in words.split():
        longer = (lines[-1] + " " + word).strip()
        if lines[-1] and text_width(longer, size, font) > room:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def tidy(number):
    return f"{number:.2f}".rstrip("0").rstrip(".")


class Picture:
    """Collects the parts of one picture, then writes it as SVG."""

    def __init__(self, width, height, says, theme):
        self.width, self.height, self.says = width, height, says
        self.color = THEMES[theme]
        self.parts, self.letters, self.rules = [], {}, []

    def add(self, part):
        self.parts.append(part)

    def animate(self, rules):
        """Rules for moving parts. People who switched animations off see the last frame right away."""
        self.rules.append(rules)

    def text(self, words, x, y, color, size=SIZE, font="regular", right=False):
        if right:
            x -= text_width(words, size, font)
        shapes, pairs = LETTERS[font]["letters"], LETTERS[font]["pairs"]
        at, before, uses = 0, "", []
        for letter in words:
            at += pairs.get(before + letter, 0)
            width, outline = shapes[letter]
            if outline:
                name = f"{font[0]}{ord(letter):x}"
                self.letters[name] = outline
                uses.append(f'<use href="#{name}" x="{at}"/>')
            at, before = at + width, letter
        scale = tidy(size / LETTERS["unit"] * 1000)
        self.add(f'<g fill="{self.color[color]}" transform="translate({tidy(x)} {tidy(y)})scale(.001)scale({scale})">'
                 f'{"".join(uses)}</g>')

    def squares(self, cells, color, x=0, y=0, step=6, grow=0.0):
        """Draws (column, row) pairs. Squares below each other are one dashed line: that keeps the file small."""
        cells, lines = set(cells), []
        for column, row in sorted(cells):
            if (column, row - 1) in cells:
                continue
            last = row
            while (column, last + 1) in cells:
                last += 1
            length = (last - row + 1) * step - 1 + 2 * grow
            lines.append(f"M{tidy(x + column * step + (step - 1) / 2)} {tidy(y + row * step - grow)}v{tidy(length)}")
        if not lines:
            return ""
        side = tidy(step - 1 + 2 * grow)
        return (f'<path d="{"".join(lines)}" fill="none" stroke="{color}" stroke-width="{side}" '
                f'stroke-dasharray="{side} {tidy(1 - 2 * grow)}"/>')

    def frame(self):
        self.add(f'<rect x="4.5" y="1.5" width="{self.width - 9}" height="{self.height - 7}" rx="6" '
                 f'fill="{self.color["card"]}" stroke="{self.color["line"]}"/>')

    def svg(self):
        style = f'<style>{"".join(self.rules)}</style>' if self.rules else ""
        outlines = "".join(f'<path id="{name}" d="{outline}"/>' for name, outline in sorted(self.letters.items()))
        defs = f"<defs>{outlines}</defs>" if outlines else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
                f'viewBox="0 0 {self.width} {self.height}" role="img"><title>{escape(self.says)}</title>'
                f'{style}{defs}{"".join(self.parts)}</svg>\n')


# ---------------------------------------------------------------------------------------- the banner

NAME = {
    "J": ".....## .....## .....## .....## .....## .....## .....## .....## ##...## ##...## ####### .#####.",
    "M": "##......## ###....### ####..#### ########## ##.####.## ##..##..## "
         "##......## ##......## ##......## ##......## ##......## ##......##",
    "G": ".######. ######## ##....## ##...... ##...... ##...... ##..#### ##..#### ##....## ##....## ######## .######.",
    "R": "#######. ######## ##....## ##....## ##....## ######## #######. ##..##.. ##..##.. ##...##. ##....## ##....##",
    "e": ".#####. ####### ##...## ####### ####### ##..... ####### .#####.",
    "s": ".###### ####### ##..... ######. .###### .....## ####### ######.",
    "a": ".#####. .###### .....## .###### ####### ##...## ####### .######",
    "r": "##.### ###### ###... ##.... ##.... ##.... ##.... ##....",
    "c": ".#####. ####### ##...## ##..... ##..... ##...## ####### .#####.",
    "h": "##..... ##..... ##..... ##..... ##.###. ####### ###..## ##...## ##...## ##...## ##...## ##...##",
}
SCAN = 2.8  # seconds


def name_cells(words, column, bottom):
    """The squares that spell the name, and the column after it."""
    cells, before = set(), ""
    for letter in words:
        rows = NAME[letter].split()
        column -= 1 if before == "r" else 0  # an r is open on the right, so the next letter moves closer
        cells |= {(column + c, bottom - len(rows) + 1 + r)
                  for r, row in enumerate(rows) for c, square in enumerate(row) if square == "#"}
        column, before = column + len(rows[0]) + 2, letter
    return cells, column - 2


def target(column, row):
    """A finding of two by two squares, with corners around it like in the finder of a camera."""
    middle = {(column + c, row + r) for c in (0, 1) for r in (0, 1)}
    corners = {(column + c, row + r) for c in (-2, -1, 2, 3) for r in (-2, -1, 2, 3)
               if (c in (-2, 3)) or (r in (-2, 3))}
    return middle | corners


def banner(theme):
    """Raw sectors. A scan runs over them once, and what it leaves behind is the name."""
    columns, rows, step, x, y = 117, 26, 7, 3, 2
    picture = Picture(824, rows * step + 3, "JMGResearch", theme)
    color, chance = picture.color, random.Random("JMGResearch")

    width = name_cells("JMGResearch", 0, 0)[1]
    letters, _ = name_cells("JMGResearch", (columns - width) // 2, 19)
    findings = {"high": target(84, 5), "medium": {(24, 22), (98, 23)}, "low": {(13, 4), (52, 21), (110, 8)}}

    field = {cell: 0 for cells in findings.values() for cell in cells}
    for column in range(columns):
        for row in range(rows):
            tone, luck = chance.random(), chance.random()
            edge = min(row, rows - 1 - row, column, columns - 1 - column)
            if edge > 2 or luck < (0.4, 0.72, 0.93)[edge]:
                field[column, row] = 0 if tone < 0.55 else 1 if tone < 0.85 else 2

    def tones(cells, name, **more):
        return "".join(picture.squares([cell for cell in cells if field[cell] == tone], color[name][tone], x, y, step, **more)
                       for tone in range(3))

    picture.add(tones(field, "calm"))
    picture.add(picture.squares(letters, color["ink"], x, y, step))
    for name, cells in findings.items():
        picture.add(picture.squares(cells, color[name], x, y, step))

    raw = []
    for column in range(columns):
        wait = 0.5 + SCAN * column / columns
        raw.append(f'<g style="animation-delay:{tidy(wait)}s">'
                   f'{tones([cell for cell in field if cell[0] == column], "raw", grow=0.3)}</g>')
    picture.add(f'<g class="raw">{"".join(raw)}</g>')
    head = [picture.squares({(-back, row) for row in range(rows)}, color["low"], x, y, step, grow=0.3)
            for back in range(4)]
    picture.add('<g class="head">' + "".join(f'<g opacity="{seen}">{line}</g>'
                                             for seen, line in zip((1, 0.45, 0.25, 0.1), head)) + "</g>")
    picture.animate(
        ".raw g,.head{opacity:0}"
        "@media (prefers-reduced-motion:no-preference){"
        ".raw g{animation:calm .5s ease-out both}"
        f".head{{animation:pass {SCAN}s steps({columns}) .5s both}}}}"
        "@keyframes calm{from{opacity:1}}"
        f"@keyframes pass{{0%{{opacity:1;transform:none}}99%{{opacity:1}}to{{opacity:0;transform:translateX({columns * step}px)}}}}")
    return picture.svg()


# ----------------------------------------------------------------------------------------- the cards

# #: outline. + and -: content. !: what the scan finds. b: a brick.
ICONS = {
    "pc": """
        ################
        #..............#
        #.--+-++--+-+-.#
        #.+-++-+-++--+.#
        #.-+--+-!!--++.#
        #.++-+-+!!+-+-.#
        #.-+-++-+-++-+.#
        #.+-+--+-+-+--.#
        #..............#
        ################
        ......####......
        ......####......
        ....########....""",
    "phone": """
        ...##########...
        ...#...##...#...
        ...#........#...
        ...#.+-+-+-.#...
        ...#.-++-+-.#...
        ...#.+-+--+.#...
        ...#.-+!!+-.#...
        ...#.+-!!-+.#...
        ...#.-+-+-+.#...
        ...#.++-+--.#...
        ...#.-+-++-.#...
        ...#........#...
        ...##########...""",
    "wall": """
        bbbbb.bbbbb.bbbb
        bbbbb.bbbbb.bbbb
        ................
        bb.bbbbb.bbbbb.b
        bb.bbbbb.bbbbb.b
        ................
        bbbbb.!!!!!.bbbb
        bbbbb.!!!!!.bbbb
        ................
        bb.bbbbb.bbbbb.b
        bb.bbbbb.bbbbb.b
        ................
        bbbbb.bbbbb.bbbb
        bbbbb.bbbbb.bbbb""",
    "disk": """
        ################
        #..............#
        #.....+-++.....#
        #...-++-+-+-...#
        #..+-+-++-++-..#
        #..-++....-+-..#
        #.+-+..##..+-+.#
        #.-++..##..-++.#
        #..+-+....+-+..#
        #..-+-+-++-+-..#
        #...++-+-+-+...#
        #.....-++-.....#
        #..............#
        ################""",
}
WIPED = 6  # on the disk, everything left of this column is erased


def icon(picture, name, wait):
    """A device that is scanned once, or in case of the disk, wiped halfway."""
    grid = [row.strip() for row in ICONS[name].strip().splitlines()]
    cells = {sign: {(c, r) for r, row in enumerate(grid) for c, square in enumerate(row) if square == sign}
             for sign in "#+-!b"}
    color, step = picture.color, 6
    x, y = MARGIN, 24 + (14 - len(grid)) * step / 2
    seconds, wall = 1.2, name == "wall"

    def draw(squares, tone, **more):
        return picture.squares(squares, tone, x, y, step, **more)

    def later(column):
        return f'style="animation-delay:{tidy(wait + seconds * column / 16)}s"'

    content = {"+": color["raw"][2], "-": color["raw"][0]}
    picture.add(draw(cells["#"], color["ink"]) + draw(cells["b"], color["raw"][2]))
    inside = cells["b"] | cells["!"] if wall else cells["+"] | cells["-"] | cells["!"]
    first, last = min(c for c, _ in inside), max(c for c, _ in inside)
    top, bottom = min(r for _, r in inside), max(r for _, r in inside)

    if name == "disk":
        for sign, tone in content.items():
            gone = {cell for cell in cells[sign] if cell[0] < WIPED}
            picture.add(draw(gone, color["calm"][2]) + draw(cells[sign] - gone, tone))
            for column in range(first, WIPED):
                picture.add(f'<g class="cover" {later(column)}>{draw({c for c in gone if c[0] == column}, tone, grow=0.3)}</g>')
        travel = WIPED - first
        line = {(WIPED, row) for row in range(top, bottom + 1)}
        moves = f"from{{transform:translateX({-travel * step}px)}}"
        picture.animate(".cover{opacity:0}")
        seconds_moving = seconds * travel / 16
    else:
        for sign, tone in content.items():
            picture.add(draw(cells[sign], tone))
        picture.add(draw(cells["!"], color["high"]))
        for column in sorted({c for c, _ in cells["!"]}):
            hidden = {cell for cell in cells["!"] if cell[0] == column}
            tone = color["raw"][2] if wall else color["raw"][0]
            picture.add(f'<g class="cover" {later(column)}>{draw(hidden, tone, grow=0.3)}</g>')
        travel = last - first + 1
        line = {(first, row) for row in range(top, bottom + 1)}
        moves = f"0%{{opacity:1;transform:none}}99%{{opacity:1}}to{{opacity:0;transform:translateX({travel * step}px)}}"
        picture.animate(".cover,.line{opacity:0}")
        seconds_moving = seconds * travel / 16

    picture.add(f'<g class="line">{draw(line, color["low"], grow=0.3)}</g>')
    picture.animate(
        "@media (prefers-reduced-motion:no-preference){.cover{animation:go .3s ease-out both}"
        f".line{{animation:move {tidy(seconds_moving)}s steps({travel}) {tidy(wait + seconds * first / 16)}s both}}}}"
        f"@keyframes go{{from{{opacity:1}}}}@keyframes move{{{moves}}}")


def card(kit, theme, position=0):
    """One toolkit: what it is for, what it does, its name, version and where it runs."""
    picture = Picture(WIDTH, 184, card_says(kit), theme)
    line = picture.height - 47.5
    picture.frame()
    icon(picture, kit["icon"], 0.6 + 0.4 * position)
    picture.text(kit["for"], COLUMN, 43, "ink", 25, "semibold")
    lines = wrap(kit["what"], SIZE, WIDTH - MARGIN - COLUMN)
    if len(lines) > 3:
        raise ValueError(f'The text about {kit["name"]} needs {len(lines)} lines, but only 3 fit: {kit["what"]}')
    for number, words in enumerate(lines):
        picture.text(words, COLUMN, 69 + 21.5 * number, "soft")
    picture.add(f'<path d="M5 {line}h{WIDTH - 10}" stroke="{picture.color["line"]}"/>')
    details = f'{kit["version"]}  ·  {kit["runs"]}'
    if text_width(kit["name"], SIZE, "semibold") + text_width(details, 15.5) > WIDTH - 2 * MARGIN - 20:
        raise ValueError(f'Name and details of {kit["name"]} do not fit next to each other')
    picture.text(kit["name"], MARGIN, picture.height - 20, "link", SIZE, "semibold")
    picture.text(details, WIDTH - MARGIN, picture.height - 20, "soft", 15.5, right=True)
    return picture.svg()


def card_says(kit):
    return f'{kit["for"]}: {kit["name"]} {kit["version"]} ({kit["runs"]}). {kit["what"]}.'


# ---------------------------------------------------------------------------------------- the numbers

def numbers(rows, theme):
    """Large numbers with a few words each."""
    picture = Picture(WIDTH, 184, numbers_says(rows), theme)
    picture.frame()
    picture.text("Counted in the code", MARGIN, 37, "ink", SIZE, "semibold")
    for position, (number, words) in enumerate(rows):
        y = 80 + 37.5 * position
        if text_width(words, SIZE) > WIDTH - MARGIN - COLUMN:
            raise ValueError(f"Too long for the picture with the numbers: {words}")
        picture.text(f"{number:,}", MARGIN, y, "ink", 28, "semibold")
        picture.text(words, COLUMN, y - 1, "soft")
    return picture.svg()


def numbers_says(rows):
    return "Counted in the code: " + ", ".join(f"{number:,} {words}" for number, words in rows) + "."


def languages(shares, theme):
    """One bar for each language, in squares. The last square of a bar is cut to the exact share."""
    picture = Picture(WIDTH, 184, languages_says(shares), theme)
    picture.frame()
    picture.text("Written in", MARGIN, 37, "ink", SIZE, "semibold")
    step, room = 6, WIDTH - MARGIN - COLUMN - 44
    largest = max(share for _, share in shares)
    for position, (name, share) in enumerate(shares):
        y = 72 + 28 * position
        picture.text(name, MARGIN, y, "soft", 15.5)
        length = room * share / largest
        picture.add(f'<path d="M{COLUMN} {y - 5}h{tidy(max(length, 1))}" stroke="{picture.color["low"]}" '
                    f'stroke-width="11" stroke-dasharray="{step - 1} 1"/>')
        picture.text(f"{share:.0%}", WIDTH - MARGIN, y, "ink", 15.5, "medium", right=True)
    return picture.svg()


def languages_says(shares):
    return "Written in " + ", ".join(f"{name} {share:.0%}" for name, share in shares) + "."
