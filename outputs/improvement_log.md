# Improvement log (actual run outputs; best of 5 seeds per round, same seeds each round)

## Round 1 - 4/15 correct
- Change: Baseline: vague topic-only clues, player clue-only.
- By difficulty: {'easy': '1/5', 'medium': '2/5', 'hard': '1/5'}
- Quality: 56.0/100, crossing cells: 8, avg clue words: 4.0
- Missed: SHARMA (guessed UNESCO), RUSSIA (guessed UNESCO), HORMUZ (guessed UNESCO), UKRAINE (guessed TURKIYE), GEMINI (guessed UNESCO), LADAKH (guessed UNESCO), KISHAN (guessed UNESCO), TIGER (guessed VIRUS), TAIWAN (guessed UNESCO), KASHMIR (guessed VACCINE), PRISON (guessed UNESCO)

## Round 2 - 3/15 correct (-1 vs previous round)
- Change: Creator adds category + date to every clue.
- By difficulty: {'easy': '1/5', 'medium': '1/5', 'hard': '1/5'}
- Quality: 77.0/100, crossing cells: 11, avg clue words: 7.0
- Missed: LADAKH (guessed UNESCO), TAIWAN (guessed UNESCO), NIPAH (guessed VIRUS), FARMERS (guessed MONSOON), DELHI (guessed RUPEE), SHARMA (guessed UNESCO), GEMINI (guessed UNESCO), TRUCE (guessed VIRUS), HORMUZ (guessed UNESCO), PRISON (guessed UNESCO), RUSSIA (guessed UNESCO), KISHAN (guessed UNESCO)

## Round 3 - 15/15 correct (+12 vs previous round)
- Change: Creator writes specific headline-based clues with distinctive keywords.
- By difficulty: {'easy': '5/5', 'medium': '5/5', 'hard': '5/5'}
- Quality: 86.8/100, crossing cells: 12, avg clue words: 8.9
- Missed: none

## Round 4 - 15/15 correct (+0 vs previous round)
- Change: Creator adds category+length; player now uses crossing letters (constraint propagation).
- By difficulty: {'easy': '5/5', 'medium': '5/5', 'hard': '5/5'}
- Quality: 92.8/100, crossing cells: 12, avg clue words: 10.9
- Missed: none

## Round 5 - 15/15 correct (+0 vs previous round)
- Change: Creator ambiguity-filters answers (rarer lengths) + dated specific clues; player crossings on.
- By difficulty: {'easy': '5/5', 'medium': '5/5', 'hard': '5/5'}
- Quality: 100/100, crossing cells: 12, avg clue words: 14.1
- Missed: none
