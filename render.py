#!/usr/bin/env python3
"""Fastfetch with an inline, transparent, animated terminal sprite."""
import argparse
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import time
import unicodedata

ROOT = Path(__file__).resolve().parent
RESET = '\033[0m'
SGR = re.compile(r'\033\[[0-9;]*m')
BORDER = '\033[38;2;144;164;222m'


def cells(ch):
    if unicodedata.combining(ch):
        return 0
    return 2 if unicodedata.east_asian_width(ch) in 'WF' else 1


def fit(line, width):
    plain = SGR.sub('', line)
    if plain.startswith(('┌', '└')) and width >= 22:
        label = plain[1:-1].strip('─')
        return BORDER + plain[0] + label.center(width - 2, '─') + plain[-1] + RESET
    if sum(map(cells, plain)) <= width:
        return line + RESET
    output = []
    left = width - 1
    for part in re.findall(r'\033\[[0-9;]*m|.', line):
        if len(part) == 1:
            left -= cells(part)
            if left < 0:
                break
        output.append(part)
    return ''.join(output) + '…' + RESET


def color(pixel, channel=38):
    r, g, b = pixel[:3]
    return f'\033[{channel};2;{r};{g};{b}m'


def render(image, width, height, blocks):
    # A typical terminal cell is twice as high as it is wide.
    from PIL import Image
    image = image.resize((width, height * (2 if blocks else 1)), Image.Resampling.NEAREST)
    pix = image.load()
    rows = []
    for y in range(height):
        row = []
        last = None
        for x in range(width):
            top = pix[x, 2 * y if blocks else y]
            bottom = pix[x, 2 * y + 1] if blocks else None
            if (top, bottom) != last:
                last = (top, bottom)
                if blocks:
                    row.append('\033[49m')
                if top[3]:
                    row.append(color(top))
                    if blocks and bottom[3]:
                        row.append(color(bottom, 48))
                elif blocks and bottom[3]:
                    row.append(color(bottom))
            if not blocks:
                row.append('●' if top[3] else ' ')
            elif top[3]:
                row.append('▀')
            else:
                row.append('▄' if bottom[3] else ' ')
        rows.append(''.join(row) + RESET)
    return rows


def display(info, gif, blocks, seconds, once):
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        sys.exit('Install Pillow: sudo pacman -S --needed python-pillow')
    size = shutil.get_terminal_size()
    cols, lines = size
    available = max(1, cols - 1)
    target = max(38, min(64, max(sum(map(cells, SGR.sub('', s))) for s in info)))
    gap = 3
    with Image.open(gif) as im:
        ratio = im.width * 2 / im.height
        limit = min(72, int((lines - 2) * ratio), max(int(available * 0.39), available - target - gap))
        stacked = available < 65
        if len(info) >= lines:
            info = [s for s in info if SGR.sub("", s).strip()]
        if stacked:
            limit = min(available, 52, max(0, int((lines - len(info) - 2) * ratio)))
        if limit < 12:
            print('\n'.join(fit(s, available) for s in info))
            return
        height = max(1, int(limit / ratio + 0.1))
        width = min(limit, round(height * ratio))
        if blocks and width >= im.width and height * 2 >= im.height:
            width, height = im.width, (im.height + 1) // 2
        frames = []
        for frame in ImageSequence.Iterator(im):
            delay = max(0.01, frame.info.get('duration', 100) / 1000)
            frames.append((render(frame.convert('RGBA'), width, height, blocks), delay))
            if once:
                break

    if stacked:
        top = 0
        left = (available - width) // 2
        panel_width = min(target, available)
        start = height + 1
        padding = ' ' * ((available - panel_width) // 2)
        count = start + len(info)
    else:
        left = 0
        panel_width = min(target, available - width - gap)
        start = 0
        padding = ' ' * gap
        count = max(height, len(info))
        top = (count - height) // 2

    lines_out = [''] * count
    for i, row in enumerate(info):
        lines_out[start + i] = padding + fit(row, panel_width)
    for i in range(count):
        if top <= i < top + height:
            lines_out[i] = ' ' * left + frames[0][0][i - top] + lines_out[i]
        elif not stacked:
            lines_out[i] = ' ' * width + lines_out[i]
    print('\n'.join(lines_out), flush=True)
    if len(frames) == 1 or count >= lines:
        return

    # Keep the prompt position below the output. Only redraw changed sprite rows.
    begin = deadline = time.monotonic()
    stop = begin + seconds if seconds else float('inf')
    index = 0
    while True:
        previous, delay = frames[index]
        deadline += delay
        time.sleep(max(0, min(stop, deadline) - time.monotonic()))
        if time.monotonic() >= stop or shutil.get_terminal_size() != size:
            return
        index = (index + 1) % len(frames)
        changes = []
        for i, row in enumerate(frames[index][0]):
            if row != previous[i]:
                changes.append(f'\033[{count - top - i}F' + ' ' * left + row
                               + f'\033[{count - top - i}E')
        sys.stdout.write(''.join(changes))
        sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true', help='show the first frame and exit')
    parser.add_argument('--seconds', type=float, default=0, help='stop after N seconds (0 = loop)')
    parser.add_argument('--blocks', action='store_true', help='use half blocks for full pixel detail')
    parser.add_argument('--gif', type=Path, default=ROOT / 'quilava.gif', help='local sprite GIF')
    args = parser.parse_args()
    if args.seconds < 0:
        parser.error('--seconds must be non-negative')
    info = sys.stdin.read().splitlines()
    if not sys.stdout.isatty() or os.environ.get('TERM') == 'dumb' or 'NO_COLOR' in os.environ:
        print('\n'.join(SGR.sub('', row) for row in info))
        return
    try:
        display(info, args.gif, args.blocks, args.seconds, args.once)
    except OSError as exc:
        sys.exit(str(exc))


if __name__ == '__main__':
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    try:
        main()
    except KeyboardInterrupt:
        pass
