"""Build 1-page summary.md + summary.pdf from actual run outputs."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
log = json.load(open(os.path.join(BASE, 'outputs/improvement_log.json')))
best = json.load(open(os.path.join(BASE, 'puzzles/best_puzzle_1.json')))
rows = '\n'.join(f"| {e['round']} | {e['change']} | {e['accuracy']} | "
                 f"{e['by_difficulty']['easy']} | {e['by_difficulty']['medium']} | "
                 f"{e['by_difficulty']['hard']} | {e['quality_score']} |" for e in log)
grid = '\n'.join(' '.join(r) for r in best['grid'])
clues = '\n'.join(f"{c['number']}. ({c['difficulty']}, {c['direction']}, {c['length']}) {c['clue']} -> {c['answer']}"
                  for c in best['clues'])
md = f"""# dubdub Crossword Assignment - Summary (Jyoti Gupta)

**Task:** Creator agent builds a 10x10 news crossword (15 clues, 5 easy/5 medium/5 hard)
only from Dec 31, 2026 news; a separate player agent solves from clues only;
iterate 5 rounds and improve.

**Honesty note on starter files:** the shared Drive folder listed
`check_puzzle.py` + `sample_puzzle.json`, not `news_2026-12-31.json` /
`player_output.json`, and Drive was not connected for download. So
`data/news_2026-12-31.json` was compiled from public Dec 31, 2026 headlines
(sources inside the file) and the code reads only that file - no external
news APIs. Swap in the official starter file and re-run; nothing else changes.
Creator/player are deterministic agents (LLM-pluggable interfaces) so results
are reproducible offline; scores below are actual run outputs, not estimates.

## Improvement rounds (actual)
| Round | Change | Player | Easy | Medium | Hard | Quality/100 |
|---|---|---|---|---|---|---|
{rows}

Final player score: **{log[-1]['accuracy']}** (brief target 8/10; here 15 clues).
Best puzzle player result: {best['player_result']}.

**Limitation:** specific clues contain distinctive keywords the player's
lexicon also knows, so rounds 3-5 saturate at 15/15 and hard clues are not
yet harder in practice. Next step: indirect/wordplay hard clues + an LLM
player, then re-calibrate difficulty from miss rates.

## How it works
- Creator (`crossword/creator.py`): selects 5/5/5 by difficulty from the news
  file, writes clues at increasing specificity, places words with backtracking
  (crossings preferred) into a 10x10 grid.
- Player (`crossword/player.py`): receives clues+lengths only (answers stripped
  by `public_view`), scores its own lexicon by clue/tag overlap, optionally
  propagates crossing letters from confident answers.
- Scoring (`crossword/scoring.py`): accuracy overall/by difficulty, crossing
  cells, clue specificity, quality/100. Validator checks 10x10, 15 clues,
  5/5/5, answer-grid match, no orphan letters.

## Best puzzle grid
```
{grid}
```
{clues}

## Run
```
python3 run_rounds.py        # 5 rounds -> outputs/ + puzzles/best_puzzle_*.json
python3 check_puzzle.py puzzles/best_puzzle_1.json
python3 tests/test_crossword.py
python3 make_summary.py      # this summary (md + pdf)
```
"""
open(os.path.join(BASE, 'summary.md'), 'w').write(md)
# 1-page PDF via matplotlib text rendering
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig = plt.figure(figsize=(8.27, 11.69))
fig.text(0.06, 0.97, md.replace('# ', '').replace('## ', ''), va='top', ha='left',
         fontsize=6.2, family='monospace', wrap=True)
fig.savefig(os.path.join(BASE, 'summary.pdf'))
print('summary.md + summary.pdf written; final round', log[-1]['accuracy'])
