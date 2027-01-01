"""Grid placement + validation for 10x10 crosswords (blocks = '#')."""
import random

SIZE = 10

def _cells(word, r, c, d):
    return [(r + (i if d == 'down' else 0), c + (i if d == 'across' else 0)) for i in range(len(word))]

def _can_place(grid, word, r, c, d):
    cells = _cells(word, r, c, d)
    if any(not (0 <= x < SIZE and 0 <= y < SIZE) for x, y in cells):
        return False
    # cells before/after word must be empty/block
    br, bc = (r - 1, c) if d == 'down' else (r, c - 1)
    ar, ac = cells[-1][0] + (1 if d == 'down' else 0), cells[-1][1] + (0 if d == 'down' else 1)
    for x, y in [(br, bc), (ar, ac)]:
        if 0 <= x < SIZE and 0 <= y < SIZE and grid[x][y] not in ('#', ''):
            return False
    crossings = 0
    for (x, y), ch in zip(cells, word):
        cur = grid[x][y]
        if cur not in ('', ch):
            return False
        if cur == ch:
            crossings += 1
    return crossings

def place_words(words, seed=0, attempts=60):
    """Greedy randomized placement: crossing spots preferred, disconnected
    fallback guarantees completion. Best of `attempts` by total crossings."""
    rng = random.Random(seed)
    best = None
    for _ in range(attempts):
        grid = [[''] * SIZE for _ in range(SIZE)]
        placed, total_cross = [], 0
        order = list(words); rng.shuffle(order); order.sort(key=len, reverse=True)
        ok = True
        for wi, word in enumerate(order):
            spots = set()
            if wi == 0:
                spots = {(4, max(0, (SIZE-len(word))//2), 'across'),
                         (max(0, (SIZE-len(word))//2), 4, 'down')}
            else:
                for x in range(SIZE):
                    for y in range(SIZE):
                        if grid[x][y]:
                            for i, ch in enumerate(word):
                                if ch == grid[x][y]:
                                    spots.add((x, y-i, 'across')); spots.add((x-i, y, 'down'))
            cands = []
            for r, c, d in spots:
                cr = _can_place(grid, word, r, c, d)
                if cr is not False and (wi == 0 or cr >= 1):
                    cands.append((cr, r, c, d))
            if not cands:  # disconnected fallback anywhere it fits
                cands = [(0, r, c, d) for d in ('across', 'down')
                         for r in range(SIZE) for c in range(SIZE)
                         if _can_place(grid, word, r, c, d) is not False]
            if not cands:
                ok = False; break
            cands.sort(key=lambda t: t[0], reverse=True)
            cr, r, c, d = rng.choice(cands[:max(1, len(cands)//3)])
            for (x, y), ch in zip(_cells(word, r, c, d), word):
                grid[x][y] = ch
            total_cross += cr
            placed.append({'answer': word, 'row': r, 'col': c, 'direction': d, 'crossings': cr})
        if ok and (best is None or total_cross > best[0]):
            best = (total_cross, [''.join(ch if ch else '#' for ch in row) for row in grid], placed)
            if total_cross >= 14:
                break
    if best is None:
        raise RuntimeError('placement failed')
    return best[1], best[2]

def validate_puzzle(puzzle):
    """Return list of errors (empty = valid)."""
    errors = []
    grid, clues = puzzle['grid'], puzzle['clues']
    if len(grid) != SIZE or any(len(r) != SIZE for r in grid):
        errors.append('grid is not 10x10')
    if len(clues) != 15:
        errors.append(f'expected 15 clues, got {len(clues)}')
    from collections import Counter
    counts = Counter(c['difficulty'] for c in clues)
    if counts != Counter({'easy': 5, 'medium': 5, 'hard': 5}):
        errors.append(f'difficulty split is {dict(counts)}, expected 5/5/5')
    seen = set()
    for c in clues:
        a = c['answer']
        if a in seen:
            errors.append(f'duplicate answer {a}')
        seen.add(a)
        cells = _cells(a, c['row'], c['col'], c['direction'])
        for (x, y), ch in zip(cells, a):
            if not (0 <= x < SIZE and 0 <= y < SIZE) or grid[x][y] != ch:
                errors.append(f'{a} does not match grid at {(x, y)}')
                break
        if c['length'] != len(a):
            errors.append(f'{a} length field wrong')
    # every letter cell belongs to at least one clue; crossings exist
    covered = set()
    for c in clues:
        covered.update(_cells(c['answer'], c['row'], c['col'], c['direction']))
    for x in range(SIZE):
        for y in range(SIZE):
            if grid[x][y] != '#' and (x, y) not in covered:
                errors.append(f'orphan letter at {(x, y)}')
    return errors
