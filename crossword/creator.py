"""Creator agent: builds a puzzle ONLY from the provided news file.

Clue levels (the improvement lever across rounds):
 0 vague topic clue | 1 +category/date | 2 specific headline clue
 3 specific + length/category | 4 specific + disambiguating detail, ambiguity-filtered answers
An LLM can replace `make_clue` (same signature); default is deterministic so
runs are reproducible without API keys. No external news APIs are used.
"""
import json, random
from .grid import place_words

class CreatorAgent:
    def __init__(self, news_path, clue_level=2, seed=0):
        self.news = json.load(open(news_path))
        self.clue_level, self.seed = clue_level, seed

    def _select(self, rng):
        by = {d: [e for e in self.news['entries'] if e['difficulty'] == d]
              for d in ('easy', 'medium', 'hard')}
        for v in by.values():
            rng.shuffle(v)
            v.sort(key=lambda e: abs(len(e['answer']) - 6))  # mid-length fits 10x10 best
        # level 4: prefer answers whose length is rarer in the pool (less ambiguity)
        if self.clue_level >= 4:
            from collections import Counter
            lc = Counter(len(e['answer']) for e in self.news['entries'])
            for v in by.values():
                v.sort(key=lambda e: lc[len(e['answer'])] + 3*abs(len(e['answer'])-6))
        return [e for d in ('easy', 'medium', 'hard') for e in by[d][:5]]

    def make_clue(self, e):
        if self.clue_level == 0:
            return e['vague']
        if self.clue_level == 1:
            return f"[{e['category']}, Dec 31] {e['vague']}"
        if self.clue_level == 2:
            return e['specific']
        if self.clue_level == 3:
            return f"[{e['category']}] {e['specific']} ({len(e['answer'])})"
        return f"[{e['category']}, Dec 31 2026] {e['specific']} ({len(e['answer'])})"

    def create(self):
        rng = random.Random(self.seed)
        last = None
        for trial in range(25):
            entries = self._select(rng)
            try:
                grid, placed = place_words([e['answer'] for e in entries],
                                           seed=self.seed * 100 + trial)
            except RuntimeError as exc:
                last = exc; continue
            by_ans = {e['answer']: e for e in entries}
            clues = []
            for i, p in enumerate(sorted(placed, key=lambda p: (p['row'], p['col'])), 1):
                e = by_ans[p['answer']]
                clues.append({'number': i, 'clue': self.make_clue(e), 'answer': p['answer'],
                              'difficulty': e['difficulty'], 'category': e['category'],
                              'row': p['row'], 'col': p['col'], 'direction': p['direction'],
                              'length': len(p['answer']), 'source_headline': e['headline']})
            return {'date': self.news['date'], 'grid': grid, 'clues': clues,
                    'meta': {'clue_level': self.clue_level, 'seed': self.seed}}
        raise RuntimeError(f'creator failed: {last}')
