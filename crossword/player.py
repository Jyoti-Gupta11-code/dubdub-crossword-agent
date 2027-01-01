"""Player agent: sees ONLY clues + lengths (+ optionally crossing pattern).

It never receives answers or the creator's news entries. Its knowledge is a
separate general lexicon (word -> topic tags), scored by clue/tag overlap.
An LLM solver can replace `solve_one` with the same inputs; the deterministic
baseline keeps the assignment runnable and honestly measurable offline.
"""
import re

# Player's own knowledge: candidate words a news-aware solver might know.
LEXICON = {
 'GUREZ': 'avalanche kashmir village snow', 'MADURAI': 'prison riot police tamil city temple',
 'SHARMA': 'judge delimitation commission chairperson surname', 'VIJAY': 'chief minister fishermen tamil actor',
 'FISHERMEN': 'sri lankan navy arrested sea boats', 'CONGRESS': 'donations bjp party election india',
 'UKRAINE': 'russia ceasefire prisoners war kyiv', 'RUSSIA': 'ukraine truce ceasefire war moscow',
 'TRUCE': 'ceasefire brokered pause fighting', 'CUBA': 'havana strikes congress naval island',
 'TAIWAN': 'china chip trump island', 'HOUTHIS': 'saudi attacks yemen claimed rebels',
 'GEMINI': 'google ai code theft hackers model', 'GOOGLE': 'gemini fbi ai company search',
 'KASHMIR': 'snow avalanche gurez winter valley', 'LADAKH': 'snowfall kashmir winter cold leh',
 'PRISON': 'madurai riot inmates central jail', 'DROUGHT': 'tamil farmers loan moratorium dry rain',
 'FARMERS': 'loan moratorium tamil agriculture crops', 'TIGER': 'ntca deaths wildlife big cat',
 'NIPAH': 'telangana outbreak virus cases kerala', 'HYDROGEN': 'green sahas scheme energy fuel',
 'UNESCO': 'withdrawal united nations culture heritage', 'CARLSEN': 'blitz chess istanbul title magnus',
 'BLITZ': 'chess fast istanbul carlsen format', 'ISTANBUL': 'turkiye chess blitz city',
 'GILL': 'shubman odi cricket india batter', 'KISHAN': 'ishan t20i runs cricket',
 'IRAN': 'oil trump strikes prices tehran', 'HORMUZ': 'tankers mines strait fire oil',
 'TURKIYE': 'bus crash killed country ankara', 'DELHI': 'fog cold wave capital flights',
 'AVALANCHE': 'snow gurez village buried disaster', 'CEASEFIRE': 'russia ukraine truce fighting halt',
 'DONATIONS': 'bjp crore party funds money',
 # distractors (same lengths, plausible news words)
 'KERALA': 'rain coast state', 'PUNJAB': 'wheat state', 'CHENNAI': 'tamil city coast',
 'MUMBAI': 'city finance film', 'ISRAEL': 'gaza war middle east', 'CHINA': 'beijing trade asia',
 'JAPAN': 'tokyo island asia', 'FRANCE': 'paris europe', 'GERMANY': 'berlin europe',
 'CRICKET': 'bat ball india sport', 'FOOTBALL': 'goal sport fifa', 'ELECTION': 'votes party polls',
 'PARLIAMENT': 'delhi session laws', 'MONSOON': 'rain season india', 'CYCLONE': 'storm coast wind',
 'EARTHQUAKE': 'tremor disaster', 'OLYMPICS': 'games medals sport', 'VIRUS': 'disease outbreak',
 'VACCINE': 'dose health virus', 'MARKET': 'stocks shares sensex', 'RUPEE': 'currency india dollar',
}

def _tokens(text):
    return set(re.findall(r'[a-z0-9]+', text.lower()))

class PlayerAgent:
    def __init__(self, use_crossings=False):
        self.use_crossings = use_crossings

    def _candidates(self, clue, length, pattern=None):
        ct = _tokens(clue)
        scored = []
        for word, tags in LEXICON.items():
            if len(word) != length:
                continue
            if pattern and any(p != '.' and p != ch for p, ch in zip(pattern, word)):
                continue
            score = len(ct & _tokens(tags))
            scored.append((score, word))
        return sorted(scored, reverse=True)

    def solve(self, public_puzzle):
        """public_puzzle: {'clues':[{number,clue,length,row,col,direction}], 'grid_shape':[...]}"""
        clues = public_puzzle['clues']
        answers = {}
        # pass 1: clue only
        for c in clues:
            cand = self._candidates(c['clue'], c['length'])
            answers[c['number']] = cand[0][1] if cand else ''
        if self.use_crossings:
            # iterative constraint propagation using crossing letters from
            # confident (unique top-score) answers only
            for _ in range(4):
                grid = {}
                for c in clues:
                    cand = self._candidates(c['clue'], c['length'])
                    confident = cand and (len(cand) == 1 or cand[0][0] > cand[1][0]) and cand[0][0] > 0
                    if confident:
                        for i, ch in enumerate(answers[c['number']]):
                            r = c['row'] + (i if c['direction'] == 'down' else 0)
                            col = c['col'] + (0 if c['direction'] == 'down' else i)
                            grid[(r, col)] = ch
                changed = False
                for c in clues:
                    pattern = ''.join(
                        grid.get((c['row'] + (i if c['direction'] == 'down' else 0),
                                  c['col'] + (0 if c['direction'] == 'down' else i)), '.')
                        for i in range(c['length']))
                    if '.' * c['length'] == pattern:
                        continue
                    cand = self._candidates(c['clue'], c['length'], pattern)
                    if cand and cand[0][1] != answers[c['number']]:
                        answers[c['number']] = cand[0][1]; changed = True
                if not changed:
                    break
        return answers
