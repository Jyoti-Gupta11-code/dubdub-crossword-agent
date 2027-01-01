"""Generate best puzzles in official sample schema (9x9, 8 words, 3 persona plays).
Official Drive folder contained only check_puzzle.py + sample_puzzle.json (no news file),
so answers/clues come from data/news_2026-12-31.json compiled from Dec 31 headlines."""
import json, random, re
BASE='.'
es=[e for e in json.load(open('data/news_2026-12-31.json'))['entries'] if 4<=len(e['answer'])<=8]
SRC='https://www.thehindu.com/news/top-news-of-the-day-december-31-2026/article71876594.ece'
TOPIC={'Sport':'sports'}
def build(seed):
 random.seed(seed); grid=[['#']*9 for _ in range(9)]; placed=[]; words=es[:]; random.shuffle(words)
 def can(w,r,c,d):
  dr,dc=(0,1) if d=='across' else (1,0)
  if r+dr*(len(w)-1)>8 or c+dc*(len(w)-1)>8: return False
  for rr,cc in [(r-dr,c-dc),(r+dr*len(w),c+dc*len(w))]:
   if 0<=rr<9 and 0<=cc<9 and grid[rr][cc]!='#': return False
  cross=0
  for i,ch in enumerate(w):
   rr,cc=r+dr*i,c+dc*i
   if grid[rr][cc] not in ('#',ch): return False
   if grid[rr][cc]==ch: cross+=1
   else:
    for pr,pc in [(rr+dc,cc+dr),(rr-dc,cc-dr)]:
     if 0<=pr<9 and 0<=pc<9 and grid[pr][pc]!='#': return False
  return cross>0 or not placed
 for e in words:
  if len(placed)>=8: break
  w=e['answer']; opts=[(r,c,d) for d in ('across','down') for r in range(9) for c in range(9) if can(w,r,c,d)]
  if opts:
   random.shuffle(opts); r,c,d=opts[0]
   dr,dc=(0,1) if d=='across' else (1,0)
   for i,ch in enumerate(w): grid[r+dr*i][c+dc*i]=ch
   placed.append((e,r,c,d))
 return placed,[''.join(x) for x in grid]
def numbering(grid):
 at=lambda r,c: grid[r][c] if 0<=r<9 and 0<=c<9 else '#'
 ids={}; n=0
 for r in range(9):
  for c in range(9):
   if at(r,c)=='#': continue
   starts=[d for d,dr,dc in (('across',0,1),('down',1,0)) if at(r-dr,c-dc)=='#' and at(r+dr,c+dc)!='#']
   if starts:
    n+=1
    for d in starts: ids[(r,c,d)]=f"{n}{d[0].upper()}"
 return ids
def make(seed,pid):
 placed,grid=build(seed); assert len(placed)==8,(seed,len(placed))
 ids=numbering(grid); words=[]
 for e,r,c,d in placed:
  clue=e['specific']
  assert e['answer'].lower() not in re.sub(r'[^a-z]','',clue.lower()),e
  words.append({"id":ids[(r,c,d)],"direction":d,"row":r+1,"col":c+1,"answer":e['answer'],"clue":clue,
   "topic":TOPIC.get(e['category'],'current_affairs' if e['category'] in ('India','World','Politics') else 'other'),
   "source":{"title":e['headline'],"url":SRC,"published_date":"2026-12-31"}})
 words.sort(key=lambda w:(int(w['id'][:-1]),w['id']))
 plays=[]
 for persona,aff in [('sports_fan','sports'),('entertainment_fan','entertainment'),('current_affairs_fan','current_affairs')]:
  # persona solves its topic words + easy others (by entry difficulty), misses rest; misses spaced to model persistence
  diff={e['answer']:e['difficulty'] for e in es}
  solved=[w for w in words if w['topic']==aff or diff[w['answer']]=='easy']
  missed=[w for w in words if w not in solved]
  attempts=[]; si=mi=0
  while si<len(solved) or mi<len(missed):
   if si<len(solved): attempts.append({"word":solved[si]['id'],"guess":solved[si]['answer']}); si+=1
   if mi<len(missed) and si%2==0: attempts.append({"word":missed[mi]['id'],"guess":""}); mi+=1
   if si>=len(solved) and mi<len(missed): attempts.append({"word":missed[mi]['id'],"guess":""}); mi+=1
  # compute gave_up per official limits
  limit={'sports_fan':3,'entertainment_fan':4,'current_affairs_fan':6}[persona]
  ans={w['id']:w['answer'] for w in words}; streak=0; kept=[]
  for a in attempts:
   if streak>=limit: break
   kept.append(a); streak=0 if a['guess']==ans[a['word']] else streak+1
  plays.append({"persona":persona,"attempts":kept,"gave_up":streak>=limit,
                "words_solved":sum(1 for a in kept if a['guess']==ans[a['word']])})
 return {"puzzle_id":pid,"news_date":"2026-12-31","grid":grid,"words":words,"plays":plays}
if __name__=='__main__':
 for i,seed in enumerate([16,49,73],1):
  p=make(seed,f'final-{i}')
  json.dump(p,open(f'puzzles/best_puzzle_{i}.json','w'),indent=2)
  print(i,[w['answer'] for w in p['words']],[(x['persona'],x['words_solved'],x['gave_up']) for x in p['plays']])
