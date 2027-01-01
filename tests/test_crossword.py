import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from crossword.creator import CreatorAgent
from crossword.player import PlayerAgent
from crossword.scoring import public_view, score
from crossword.grid import validate_puzzle

NEWS = os.path.join(os.path.dirname(__file__), '..', 'data/news_2026-12-31.json')

def test_puzzle_valid_and_player_blind():
    puzzle = CreatorAgent(NEWS, clue_level=4, seed=11).create()
    assert validate_puzzle(puzzle) == []
    public = public_view(puzzle)
    assert all('answer' not in c for c in public['clues'])  # player sees clues only
    result = score(puzzle, PlayerAgent(use_crossings=True).solve(public))
    assert 0 <= result['correct'] <= 15

if __name__ == '__main__':
    test_puzzle_valid_and_player_blind(); print('tests passed')
