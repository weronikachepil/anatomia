import re, json, sys
src, out = sys.argv[1], sys.argv[2]
raw = open(src, encoding='utf-8').read().replace('\u00a0', ' ').replace('\u2028', ' ')
raw = raw.replace('Еозинофіли\u2028E Макрофаги', 'Еозинофіли E. Макрофаги').replace('Еозинофіли E Макрофаги', 'Еозинофіли E. Макрофаги')
items, cur = [], None
for l in raw.split('\n'):
    if l.startswith('\t•\t'):
        cur = l[3:].strip(); items.append(cur)
    elif l.strip() and items and re.match(r'^[AА]\s?\.', l.strip()):
        items[-1] += ' ' + l.strip()
chain = re.compile(r'^(.*)\s[AА]\s?\.\s*(.*?)\s+[BВ]\s?\.\s*(.*?)\s+[CС]\s?\.\s*(.*?)\s+D\s?\.\s*(.*?)\s+[EЕ]\s?\.\s*(.*)$')
res, seen, n = [], set(), 0
for it in items:
    n += 1
    m = chain.match(' ' + it)
    if not m:
        print('skip', n, it[:120], file=sys.stderr); continue
    q, *a = [re.sub(r'\s+', ' ', g).strip() for g in m.groups()]
    key = re.sub(r'\W', '', (q + a[0]).lower())
    if key in seen: continue
    seen.add(key)
    res.append({'n': n, 'q': q, 'a': a})
print(len(items), 'items,', len(res), 'unique', file=sys.stderr)
with open(out, 'w', encoding='utf-8') as f:
    f.write('// Згенеровано з "Гістологія (мед.).docx". Правильна відповідь — a[0].\nwindow.QUESTIONS_HISTO=')
    json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
