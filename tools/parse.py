import re, json, sys
src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read().replace(' ', ' ').replace(' ', '\n')
# manual fix of a broken line in the source (q.1140)
t = t.replace("Медіальна межа цього А. А.Латеральним краєм прямого м'яза живота\nтрикутника утворена:",
              "Медіальна межа цього трикутника утворена:\nА. Латеральним краєм прямого м'яза живота")
lines = [l.strip() for l in t.split('\n')]
qre = re.compile(r'^(\d{1,4})\s*(?:[\.\)]\s*|(?=[^\d\s\.]))(.+)$')
ore = re.compile(r'^([A-EАВСЕДD])\s*[\.\)]\s*(.*)$')
qs, cur, topic = [], None, ''
for l in lines:
    if not l or l.startswith('Розділ '):
        continue
    m = ore.match(l)
    if m and cur is not None and len(cur['o']) < 5:
        cur['o'].append(m.group(2).strip()); continue
    m = qre.match(l)
    if m:
        n, txt = m.group(1), m.group(2).strip()
        g = re.match(r'^(\d)(?=[^\d\s])', txt)   # "56. 3Після" -> 563
        if g: n, txt = n + g.group(1), txt[1:]
        cur = {'n': int(n), 'q': txt, 'o': [], 't': topic}; qs.append(cur); continue
    if cur and not cur['o']:
        cur['q'] += ('' if cur['q'].endswith(('-',)) else ' ') + l
    elif cur and len(cur['o']) < 5 and cur['o']:
        cur['o'][-1] += ' ' + l
    else:
        topic = l
seen, res = set(), []
for q in qs:
    if len(q['o']) != 5:
        print('skip', q['n'], len(q['o']), q['q'][:50], file=sys.stderr); continue
    key = re.sub(r'\W', '', q['q'].lower())
    if key in seen: continue
    seen.add(key)
    res.append({'n': q['n'], 'q': re.sub(r'\s+', ' ', q['q']), 'a': [re.sub(r'\s+', ' ', o) for o in q['o']]})
print(len(qs), 'parsed,', len(res), 'unique', file=sys.stderr)
with open(out, 'w', encoding='utf-8') as f:
    f.write('// Згенеровано з "Анатомія 2026 база КРОК1.docx". Правильна відповідь — a[0].\nwindow.QUESTIONS=')
    json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
