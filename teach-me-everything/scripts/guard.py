#!/usr/bin/env python3
"""Edit guard for updating a book: change only what was planned, and keep readers' progress.

Usage:
  python guard.py start  BOOK_DIR [--change ID|PART[,…]] [--add ID[,ID]] [--remove ID[,ID]] [--force]
  python guard.py allow  BOOK_DIR PART --why "reason"
  python guard.py keep   BOOK_DIR ID --why "reason"
  python guard.py verify BOOK_DIR
  python guard.py finish BOOK_DIR

start   saves a copy of the book as it is now and the plan (BOOK_DIR/.update.json), then lists the topics that
        build on the ones you change or remove. --change takes topic ids or parts ("minds:quiz"); when only practice
        changes (quiz, flashcards, examples), no other topic is listed. With --add or --remove it also lists the
        places that name a chapter by number, since the chapters after it get renumbered. Each listed topic needs a decision before verify passes:
        `allow` it (or a part of it) with the reason it must change, or `keep` it with the reason it is still right.
allow   adds a part to the plan. A PART is a topic id ("arrays"), one field or list of it ("arrays:quiz",
        "arrays:summary"), one item ("arrays:quiz[2]", "arrays:blocks[4]"), "meta.title", "book.test",
        "source:<id>", "widget:<file>.js" or "order".
keep    records that a listed topic was reread and needs no change.
verify  compares the book with the saved copy. It fails when something changed outside the plan, a listed topic
        has no decision, a planned topic was not added or removed, or a change would cost readers their progress
        (a chapter id or the book's id changed, or quiz questions or flashcards moved: their progress is saved by
        position). It warns when a planned part did not change. On success it prints what changed, for meta.updates.
finish  runs verify and, when it passes, deletes BOOK_DIR/.update.json.

Always allowed: meta.updates, new sources, new widget files. Blocks and examples are matched by content, so
inserting one block shows as one added block, not as every later block changed.

Idea credit: the plan / decide / verify flow comes from PrisunSaif's concept-graph proposal
(github.com/atharva557/teach-me-everything/issues/2). This code is our own.
"""
import argparse, difflib, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402  (load, find_dependents)

STATE = '.update.json'
PRACTICE = ('quiz', 'flashcards', 'examples')  # changing only these does not change what later topics rely on
MATCHED = ('blocks', 'examples')        # matched by content
POSITIONAL = ('quiz', 'flashcards')     # progress is saved by position
ALWAYS = ('meta.updates',)


def fp(x):
    return hashlib.sha1(json.dumps(x, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:16]


def preview(x, n=70):
    if x is None: return ''
    if isinstance(x, dict):
        for k in ('q', 'front', 'title', 'simple', 'text', 'problem'):
            if isinstance(x.get(k), str): x = x[k]; break
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
    s = ' '.join(s.split())
    return s if len(s) <= n else s[:n - 1] + '…'


def show_diff(before, after, n=60):
    """before/after around the first place two values differ, so a change late in a long text still shows."""
    a = before if isinstance(before, str) else json.dumps(before, ensure_ascii=False, sort_keys=True)
    b = after if isinstance(after, str) else json.dumps(after, ensure_ascii=False, sort_keys=True)
    a, b = ' '.join(a.split()), ' '.join(b.split())
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]: i += 1
    start = max(0, i - 20)
    cut = lambda s: ('…' if start else '') + s[start:start + n] + ('…' if len(s) > start + n else '')
    return f'before: {cut(a)}  after: {cut(b)}'


def snapshot(book_dir):
    build.errors.clear(); build.warnings.clear()
    book, widgets = build.load(book_dir)
    if build.errors:
        sys.exit('The book does not load: ' + '; '.join(build.errors))
    topics = book.pop('topics', None) or []
    return {'book': book, 'topics': {t.get('id'): t for t in topics}, 'tids': [t.get('id') for t in topics],
            'widgets': {fn: fp(code) for fn, code in widgets}}


def diff(old, new):
    """Every change between two snapshots: (part, kind, before, after), kind = changed / added / removed / moved."""
    out = []
    ob, nb = old['book'], new['book']
    om, nm = ob.get('meta') or {}, nb.get('meta') or {}
    for k in sorted(set(om) | set(nm)):
        if fp(om.get(k)) != fp(nm.get(k)):
            out.append((f'meta.{k}', 'added' if k not in om else 'removed' if k not in nm else 'changed', om.get(k), nm.get(k)))
    osrc = {s.get('id'): s for s in ob.get('sources') or [] if isinstance(s, dict)}
    nsrc = {s.get('id'): s for s in nb.get('sources') or [] if isinstance(s, dict)}
    for k in sorted(set(osrc) | set(nsrc), key=str):
        if fp(osrc.get(k)) != fp(nsrc.get(k)):
            out.append((f'source:{k}', 'added' if k not in osrc else 'removed' if k not in nsrc else 'changed', osrc.get(k), nsrc.get(k)))
    for k in sorted(set(ob) | set(nb)):
        if k in ('meta', 'sources', 'order', 'topics'): continue
        if fp(ob.get(k)) != fp(nb.get(k)):
            out.append((f'book.{k}', 'added' if k not in ob else 'removed' if k not in nb else 'changed', ob.get(k), nb.get(k)))
    for fn in sorted(set(old['widgets']) | set(new['widgets'])):
        a, b = old['widgets'].get(fn), new['widgets'].get(fn)
        if a != b:
            out.append((f'widget:{fn}', 'added' if a is None else 'removed' if b is None else 'changed', None, None))
    common = [t for t in old['tids'] if t in new['topics']]
    if common != [t for t in new['tids'] if t in old['topics']]:
        out.append(('order', 'changed', None, None))
    for tid in old['tids']:
        if tid not in new['topics']:
            out.append((tid, 'removed', old['topics'][tid].get('title'), None))
    for tid in new['tids']:
        if tid not in old['topics']:
            out.append((tid, 'added', None, new['topics'][tid].get('title')))
        else:
            out += diff_topic(tid, old['topics'][tid], new['topics'][tid])
    return out


def diff_topic(tid, a, b):
    out = []
    for k in [k for k in a if k not in MATCHED + POSITIONAL] + [k for k in b if k not in a and k not in MATCHED + POSITIONAL]:
        if fp(a.get(k)) != fp(b.get(k)):
            out.append((f'{tid}:{k}', 'added' if k not in a else 'removed' if k not in b else 'changed', a.get(k), b.get(k)))
    for k in MATCHED:
        x, y = a.get(k) or [], b.get(k) or []
        sm = difflib.SequenceMatcher(None, [fp(i) for i in x], [fp(i) for i in y], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal': continue
            for d in range(max(i2 - i1, j2 - j1)):
                i, j = i1 + d, j1 + d
                if i < i2 and j < j2: out.append((f'{tid}:{k}[{j}]', 'changed', x[i], y[j]))
                elif j < j2: out.append((f'{tid}:{k}[{j}]', 'added', None, y[j]))
                else: out.append((f'{tid}:{k}[{i}]', 'removed', x[i], None))
    for k in POSITIONAL:
        x, y = a.get(k) or [], b.get(k) or []
        hy = [fp(i) for i in y]
        for i in range(max(len(x), len(y))):
            if i >= len(y): out.append((f'{tid}:{k}[{i}]', 'removed', x[i], None))
            elif i >= len(x): out.append((f'{tid}:{k}[{i}]', 'added', None, y[i]))
            elif fp(x[i]) != hy[i]:
                h = fp(x[i])
                moved = h in hy and hy.index(h) != i
                out.append((f'{tid}:{k}[{i}]', 'moved' if moved else 'changed', x[i], y[i]))
    return out


def covers(pattern, part):
    return part == pattern or part.startswith(pattern + ':') or part.startswith(pattern + '[')


def topic_of(part):
    if part.startswith(('meta.', 'book.', 'source:', 'widget:')) or part == 'order': return None
    return part.split(':')[0]


def ids(s):
    return [x.strip() for x in (s or '').split(',') if x.strip()]


def load_state(book_dir):
    p = os.path.join(book_dir, STATE)
    if not os.path.exists(p):
        sys.exit(f'No update in progress in {book_dir}. Start one with: guard.py start {book_dir} --change ID')
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save_state(book_dir, st):
    with open(os.path.join(book_dir, STATE), 'w', encoding='utf-8') as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


def cmd_start(a):
    p = os.path.join(a.book_dir, STATE)
    if os.path.exists(p) and not a.force:
        sys.exit(f'An update is already in progress ({p}). Finish it with verify/finish, or start again with --force.')
    snap = snapshot(a.book_dir)
    parts, add, remove = ids(a.change), ids(a.add), ids(a.remove)
    if not (parts or add or remove):
        sys.exit('Say what the update touches: --change, --add or --remove (topic ids).')
    change = list(dict.fromkeys(topic_of(x) for x in parts))
    bad = [t for t in change + remove if t not in snap['topics']]
    if bad:
        sys.exit(f'No topic has id {", ".join(bad)}. Ids: {", ".join(snap["tids"])}')
    taken = [t for t in add if t in snap['topics']]
    if taken:
        sys.exit(f'{", ".join(taken)} already exists; use --change for an existing topic.')
    book = dict(snap['book']); book['topics'] = [snap['topics'][t] for t in snap['tids']]
    # A topic whose only planned parts are practice (new questions, cards, examples) changes nothing later topics use.
    teaching = [t for t in change if any(topic_of(x) == t and (x == t or x.split(':')[1].split('[')[0] not in PRACTICE)
                                         for x in parts)]
    hit, via, ahead = build.find_dependents(book, teaching + remove)
    review = [t for t in hit + ahead if t not in change + remove]
    allow = [{'part': x, 'why': 'planned change'} for x in parts + add]
    st = {'snapshot': snap, 'change': change, 'add': add, 'remove': remove, 'review': review,
          'allow': allow, 'keep': []}
    save_state(a.book_dir, st)
    num = {t: i + 1 for i, t in enumerate(snap['tids'])}
    title = lambda t: snap['topics'][t].get('title', t)
    print(f'Saved the book as it is now and the plan in {p}.')
    if parts: print('Changing: ' + ', '.join(f'{num[topic_of(x)]}. {title(topic_of(x))}' + (f' ({x.split(":", 1)[1]})' if ':' in x else '')
                                          for x in parts))
    if add: print('Adding: ' + ', '.join(add))
    if remove: print('Removing: ' + ', '.join(f'{num[t]}. {title(t)}' for t in remove))
    if review:
        print('\nReread these and decide for each one before verify:')
        for t in review:
            why = ('builds on ' + title(via[t])) if t in via else 'points ahead to a changed topic'
            print(f'  {num[t]}. {title(t)}  [{t}]  ({why})')
        print('Then either:  guard.py allow BOOK_DIR <id or part> --why "what it says that is no longer true"')
        print('         or:  guard.py keep  BOOK_DIR <id> --why "why it is still right"')
    elif change and not teaching:
        print('\nOnly practice is changing (questions, flashcards, examples), so no other topic needs a decision.')
    else:
        print('\nNo other topic builds on or links to these, so nothing else needs a decision.')
    if add or remove:
        hits = []
        for t in snap['tids']:
            for where, text in build.iter_text(snap['topics'][t], t):
                for m in re.finditer(r'\b[Cc]hapters?\s+\d+', text):
                    hits.append(f'  {where}: ...{text[max(0, m.start() - 30):m.end() + 30]}...')
        if hits:
            print('\nAdding or removing a chapter renumbers the ones after it. These places name a chapter by number; '
                  'check each after the change (a [[link]] stays right by itself):')
            print('\n'.join(hits[:30]) + (f'\n  ...and {len(hits) - 30} more' if len(hits) > 30 else ''))
        else:
            print('\nNo text names a chapter by its number, so renumbering is safe.')
    print('Make the edits, then run: guard.py verify BOOK_DIR')


def cmd_allow(a):
    st = load_state(a.book_dir)
    st['allow'].append({'part': a.part, 'why': a.why})
    save_state(a.book_dir, st)
    print(f'Allowed {a.part}: {a.why}')


def cmd_keep(a):
    st = load_state(a.book_dir)
    if a.id not in st['snapshot']['topics']:
        sys.exit(f'No topic has id "{a.id}".')
    st['keep'].append({'id': a.id, 'why': a.why})
    save_state(a.book_dir, st)
    print(f'Keeping {a.id} as it is: {a.why}')


def verify(book_dir):
    st = load_state(book_dir)
    old, new = st['snapshot'], snapshot(book_dir)
    changes = diff(old, new)
    patterns = [x['part'] for x in st['allow']] + list(ALWAYS)
    errs, warns = [], []
    title = lambda t: (old['topics'].get(t) or new['topics'].get(t) or {}).get('title', t)

    # progress
    om, nm = old['book'].get('meta') or {}, new['book'].get('meta') or {}
    if (om.get('id') or om.get('title')) != (nm.get('id') or nm.get('title')):
        errs.append('Readers would lose all their progress: it is saved under meta.id, or the title when there is no id. '
                    f'Set "id": "{om.get("id") or om.get("title")}" in meta to keep it.')
    moved = {}
    for part, kind, before, after in changes:
        if kind == 'moved':
            moved.setdefault(part.split('[')[0], []).append(part.split('[')[1].rstrip(']'))
    for lst, idx in moved.items():
        errs.append(f'{lst}: existing items moved (now at {", ".join(idx)}). Quiz answers and flashcards are saved by '
                    'their place in the list, so readers\' progress would land on the wrong items. Put them back, '
                    'edit items in place and add new ones at the end.')
    for part, kind, before, after in changes:
        if kind == 'removed' and topic_of(part) and '[' in part and part.split(':')[1].startswith(POSITIONAL):
            warns.append(f'{part} was removed: readers lose what they saved for it (fine only at the end of the list).')
    for t in old['tids']:
        if t not in new['topics'] and t not in st['remove']:
            errs.append(f'Topic "{t}" ({title(t)}) is gone but the plan did not remove it. If its id was renamed, '
                        'readers lose their progress on it: keep the old id.')

    # plan
    for t in st['add']:
        if t not in new['topics']: errs.append(f'The plan adds topic "{t}", but no topic file has that id.')
    for t in st['remove']:
        if t in new['topics']: errs.append(f'The plan removes topic "{t}", but it is still in the book.')
    decided = {x['id'] for x in st['keep']} | {topic_of(x['part']) for x in st['allow']}
    for t in st['review']:
        if t not in decided:
            errs.append(f'"{t}" ({title(t)}) builds on or points to a changed topic and has no decision: '
                        f'guard.py allow BOOK_DIR {t} --why "…" or guard.py keep BOOK_DIR {t} --why "…"')
    kept = {x['id'] for x in st['keep']}
    for part, kind, before, after in changes:
        if kind in ('added',) and (part.startswith(('source:', 'widget:'))): continue
        if topic_of(part) in st['remove'] and kind == 'removed': continue
        if kind == 'moved' or (part in old['topics'] and kind == 'removed'): continue  # reported above
        if not any(covers(p, part) for p in patterns):
            what = {'changed': 'changed', 'added': 'was added', 'removed': 'was removed', 'moved': 'changed'}[kind]
            extra = f'  {show_diff(before, after)}' if kind in ('changed', 'moved') and (before or after) else ''
            note = ' (marked keep)' if topic_of(part) in kept else ''
            errs.append(f'{part} {what} outside the plan{note}.{extra} Undo it, or add it: guard.py allow BOOK_DIR {part} --why "…"')
    for x in st['allow']:
        p = x['part']
        if not any(covers(p, part) for part, *_ in changes) and topic_of(p) not in st['add']:
            warns.append(f'{p} is in the plan but did not change ({x["why"]}).')
    return st, new, changes, errs, warns


def summary(old, new, changes):
    by = {}
    for part, kind, *_ in changes:
        by.setdefault(topic_of(part) or 'book', []).append((part, kind))
    num = {t: i + 1 for i, t in enumerate(new['tids'])}
    lines = []
    for key, items in by.items():
        if key == 'book':
            name = 'Book'
        else:
            name = (f'{num[key]}. {new["topics"][key].get("title", key)}' if key in num
                    else f'{(old["topics"].get(key) or {}).get("title", key)} (removed)')
        counts = {}
        for part, kind in items:
            if part == key: counts[f'topic {kind}'] = 1; continue
            field = part.split(':', 1)[1].split('[')[0] if ':' in part and key != 'book' else part
            counts[f'{field} {kind}'] = counts.get(f'{field} {kind}', 0) + 1
        lines.append(f'  {name}: ' + ', '.join(f'{v} {k}' if v > 1 else k for k, v in counts.items()))
    return lines


def report(book_dir):
    st, new, changes, errs, warns = verify(book_dir)
    old = st['snapshot']
    for w in warns: print('WARN  ', w)
    for e in errs: print('ERROR ', e)
    if changes:
        print('\nWhat changed:')
        for line in summary(old, new, changes): print(line)
    else:
        print('\nNothing has changed yet.')
    if errs:
        print(f'\n{len(errs)} problem(s). Fix them and run verify again.')
        return False
    print('\nThe update stays inside the plan and keeps readers\' progress. Now run build.py --check.')
    return True


def main():
    for stream in (sys.stdout, sys.stderr):
        try: stream.reconfigure(errors='replace')
        except Exception: pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('start'); s.add_argument('book_dir'); s.add_argument('--change'); s.add_argument('--add')
    s.add_argument('--remove'); s.add_argument('--force', action='store_true')
    s = sub.add_parser('allow'); s.add_argument('book_dir'); s.add_argument('part'); s.add_argument('--why', required=True)
    s = sub.add_parser('keep'); s.add_argument('book_dir'); s.add_argument('id'); s.add_argument('--why', required=True)
    s = sub.add_parser('verify'); s.add_argument('book_dir')
    s = sub.add_parser('finish'); s.add_argument('book_dir')
    a = ap.parse_args()
    if a.cmd == 'start': cmd_start(a)
    elif a.cmd == 'allow': cmd_allow(a)
    elif a.cmd == 'keep': cmd_keep(a)
    elif a.cmd == 'verify': sys.exit(0 if report(a.book_dir) else 1)
    elif a.cmd == 'finish':
        if not report(a.book_dir): sys.exit(1)
        os.remove(os.path.join(a.book_dir, STATE))
        print(f'Removed {STATE}.')


if __name__ == '__main__':
    main()
