# dubdub Crossword Assignment - Summary (Jyoti Gupta)

**Task:** self-improving creator/player agents for news crosswords; 5 rounds, then 3 final puzzles in official format (9x9, 8 words, 3 persona plays).

**Honesty note:** official Drive folder contained only check_puzzle.py + sample_puzzle.json, no news file. data/news_2026-12-31.json was compiled from public Dec 31, 2026 headlines (sources in file; words cite The Hindu Dec 31 top-news page). No external news APIs at runtime. Agents are deterministic (LLM-pluggable); scores are actual outputs.

## Improvement rounds (15-clue experiment)
| Round | Change | Player | Quality/100 |
|---|---|---|---|
| 1 | Vague topic-only clues | 4/15 | 56 |
| 2 | + category/date in clues | 3/15 | 77 |
| 3 | Specific headline clues | 15/15 | 86.8 |
| 4 | + length/category; player uses crossings | 15/15 | 92.8 |
| 5 | Ambiguity-filtered answers + dated specific clues | 15/15 | 100 |

Limitation: specific clues contain keywords the player lexicon knows, so hard clues saturate. Next: indirect hard clues + LLM player, recalibrate difficulty from miss rates.

## Final puzzles
All 3 PASS official check_puzzle.py (9x9, 8 connected words, sources 2026-12-31, persona plays within give-up limits). Puzzle 1 plays: sports_fan 6/8, entertainment_fan 3/8, current_affairs_fan 4/8.
```
#####GILL
###I#O###
###S#O###
B##TIGER#
L##A#L#U#
IRAN#E#S#
T##B###S#
Z##U###I#
#DELHI#A#
```
1A (sports) Surname of Shubman, India's ODI No.1 batter -> GILL
1D (other) Company working with the FBI after Gemini code theft -> GOOGLE
2D (sports) Turkish city hosting the World Blitz chess title -> ISTANBUL
3D (sports) Fast chess format of the world title won in Istanbul -> BLITZ
4A (other) Big cat whose 166 deaths in 2026 were logged by NTCA -> TIGER
5D (current_affairs) Country that began a New Year truce with Ukraine -> RUSSIA
6A (current_affairs) Country possible US strikes on which spiked oil prices -> IRAN
7A (current_affairs) Capital under dense fog and cold wave disrupting flights -> DELHI

## Run
python3 run_rounds.py; python3 official_format.py; python3 check_puzzle.py puzzles/best_puzzle_1.json puzzles/best_puzzle_2.json puzzles/best_puzzle_3.json
