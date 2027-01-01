"""Run 5 improvement rounds; write log, best-3 puzzles, summary. Honest actual outputs."""
import json, os
from crossword.creator import CreatorAgent
from crossword.player import PlayerAgent
from crossword.scoring import public_view, score
from crossword.grid import validate_puzzle

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, 'data/news_2026-12-31.json')

ROUNDS = [
 (1, 0, False, 'Baseline: vague topic-only clues, player clue-only.'),
 (2, 1, False, 'Creator adds category + date to every clue.'),
 (3, 2, False, 'Creator writes specific headline-based clues with distinctive keywords.'),
 (4, 3, True,  'Creator adds category+length; player now uses crossing letters (constraint propagation).'),
 (5, 4, True,  'Creator ambiguity-filters answers (rarer lengths) + dated specific clues; player crossings on.'),
]

def run(seed_base=7):
    log, finals = [], []
    for rnd, level, crossings, change in ROUNDS:
        best = None
        for seed in range(seed_base, seed_base + 5):  # same seeds each round = fair comparison
            puzzle = CreatorAgent(NEWS, clue_level=level, seed=seed).create()
            errors = validate_puzzle(puzzle)
            assert not errors, errors
            player = PlayerAgent(use_crossings=crossings)
            result = score(puzzle, player.solve(public_view(puzzle)))
            entry = {'round': rnd, 'seed': seed, 'clue_level': level,
                     'player_crossings': crossings, 'change': change,
                     **{k: result[k] for k in ('accuracy', 'correct', 'accuracy_pct',
                        'by_difficulty', 'crossing_cells', 'avg_clue_words', 'quality_score')},
                     'rows': result['rows']}
            if best is None or (entry['correct'], entry['quality_score']) > (best['correct'], best['quality_score']):
                best = entry; best_puzzle = puzzle
            if rnd == 5:
                finals.append((entry, puzzle))
        log.append(best)
        print(f"Round {rnd}: {best['accuracy']} ({best['accuracy_pct']}%) "
              f"by difficulty {best['by_difficulty']} quality {best['quality_score']} - {change}")
    # 3 best final-round puzzles (distinct seeds), ranked by accuracy then quality
    finals.sort(key=lambda t: (t[0]['correct'], t[0]['quality_score']), reverse=True)
    os.makedirs(os.path.join(BASE, 'puzzles'), exist_ok=True)
    os.makedirs(os.path.join(BASE, 'outputs'), exist_ok=True)
    for i, (entry, puzzle) in enumerate(finals[:3], 1):
        puzzle['player_result'] = {k: entry[k] for k in
            ('accuracy', 'accuracy_pct', 'by_difficulty', 'quality_score', 'crossing_cells')}
        puzzle['player_rows'] = entry['rows']
        with open(os.path.join(BASE, f'puzzles/best_puzzle_{i}.json'), 'w') as f:
            json.dump(puzzle, f, indent=2)
    with open(os.path.join(BASE, 'outputs/improvement_log.json'), 'w') as f:
        json.dump(log, f, indent=2)
    with open(os.path.join(BASE, 'outputs/player_output.json'), 'w') as f:
        json.dump({'rounds': [{k: e[k] for k in ('round', 'accuracy', 'by_difficulty')} | {'rows': e['rows']}
                              for e in log]}, f, indent=2)
    lines = ['# Improvement log (actual run outputs; best of 5 seeds per round, same seeds each round)\n']
    prev = None
    for e in log:
        delta = '' if prev is None else f" ({e['correct']-prev:+d} vs previous round)"
        lines.append(f"## Round {e['round']} - {e['accuracy']} correct{delta}\n"
                     f"- Change: {e['change']}\n- By difficulty: {e['by_difficulty']}\n"
                     f"- Quality: {e['quality_score']}/100, crossing cells: {e['crossing_cells']}, "
                     f"avg clue words: {e['avg_clue_words']}\n"
                     f"- Missed: {', '.join(r['answer']+' (guessed '+ (r['player_guess'] or 'blank') +')' for r in e['rows'] if not r['correct']) or 'none'}\n")
        prev = e['correct']
    open(os.path.join(BASE, 'outputs/improvement_log.md'), 'w').write('\n'.join(lines))
    return log, finals[:3]

if __name__ == '__main__':
    run()
