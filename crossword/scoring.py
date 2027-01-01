"""Scoring: player accuracy, difficulty calibration, puzzle quality."""
from collections import Counter

def public_view(puzzle):
    """What the player is allowed to see: clues, lengths, positions. No answers."""
    return {'clues': [{k: c[k] for k in ('number', 'clue', 'length', 'row', 'col', 'direction')}
                       for c in puzzle['clues']]}

def score(puzzle, player_answers):
    rows, correct = [], 0
    by_diff = Counter(); tot_diff = Counter()
    for c in puzzle['clues']:
        guess = player_answers.get(c['number'], '')
        ok = guess == c['answer']
        correct += ok; tot_diff[c['difficulty']] += 1; by_diff[c['difficulty']] += ok
        rows.append({'number': c['number'], 'difficulty': c['difficulty'], 'clue': c['clue'],
                     'answer': c['answer'], 'player_guess': guess, 'correct': ok})
    # quality: crossings per word, clue specificity (avg clue words), length variety
    cells = Counter()
    for c in puzzle['clues']:
        for i in range(c['length']):
            cells[(c['row'] + (i if c['direction'] == 'down' else 0),
                   c['col'] + (0 if c['direction'] == 'down' else i))] += 1
    crossings = sum(1 for v in cells.values() if v > 1)
    avg_clue_words = sum(len(c['clue'].split()) for c in puzzle['clues']) / len(puzzle['clues'])
    quality = round(min(100, crossings * 4 + avg_clue_words * 3 +
                        len({c['length'] for c in puzzle['clues']}) * 4), 1)
    return {'accuracy': f"{correct}/{len(puzzle['clues'])}", 'correct': correct,
            'accuracy_pct': round(100 * correct / len(puzzle['clues']), 1),
            'by_difficulty': {d: f"{by_diff[d]}/{tot_diff[d]}" for d in ('easy', 'medium', 'hard')},
            'crossing_cells': crossings, 'avg_clue_words': round(avg_clue_words, 1),
            'quality_score': quality, 'rows': rows}
