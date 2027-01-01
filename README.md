# dubdub Crossword Assignment

Creator agent experiments (10x10, 15 clues) plus final puzzles in the official format: 9x9 grid, 8 words, 3 persona plays (sports/entertainment/current-affairs fans)
**only** from `data/news_2026-12-31.json` (no external news APIs). A separate
player agent solves from clues + lengths only (answers are stripped before it
sees the puzzle). Five improvement rounds are run and logged with actual scores.

## Starter-file note (important)
The official Drive folder contained ONLY `check_puzzle.py` and
`sample_puzzle.json` — no news file. `data/news_2026-12-31.json` was therefore
compiled from public Dec 31, 2026 headlines (sources recorded inside the file;
each puzzle word cites The Hindu's Dec 31 top-news page). No external news APIs
are used at runtime; code reads only that file.

## Layout
- `crossword/creator.py` — CreatorAgent (selection, clue levels 0-4, placement)
- `crossword/player.py` — PlayerAgent (own lexicon, clue/tag scoring, optional crossing propagation)
- `crossword/grid.py` — placement + `validate_puzzle`
- `crossword/scoring.py` — accuracy by difficulty, quality score, player-blind public view
- `run_rounds.py` — 5 rounds (best of 5 seeds/round, same seeds each round)
- `check_puzzle.py` — OFFICIAL checker (copied from Drive)
- `official_sample_puzzle.json` — official sample
- `official_format.py` — generates the 3 final puzzles in official schema
- `make_summary.py` — 1-page `summary.md` / `summary.pdf`
- `puzzles/best_puzzle_{1,2,3}.json` — official schema: puzzle_id, news_date, 9x9 grid, 8 words (id/direction/row/col/answer/clue/topic/source), 3 persona plays
- `outputs/improvement_log.{md,json}`, `outputs/player_output.json`

Agents are deterministic (no API keys needed) with LLM-pluggable interfaces:
replace `CreatorAgent.make_clue` / `PlayerAgent.solve` keeping signatures.

## Run
```bash
python3 run_rounds.py
python3 official_format.py
python3 check_puzzle.py puzzles/best_puzzle_1.json puzzles/best_puzzle_2.json puzzles/best_puzzle_3.json
python3 tests/test_crossword.py
python3 make_summary.py
```
Requires Python 3.10+; matplotlib only for the PDF summary.
