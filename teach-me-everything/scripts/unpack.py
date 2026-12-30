#!/usr/bin/env python3
"""Get a study book's source back from the built HTML file, so the book can be updated.

Usage:
  python unpack.py BOOK.html -o BOOK_DIR [--force]

Every built book holds its whole source: the book data (meta, chapters, questions, flashcards, sources)
and the code of its own widgets. This writes it back out as a folder that build.py can build again:

  BOOK_DIR/book.json          everything except the chapters, with "order" listing the chapter ids
  BOOK_DIR/topics/NN-id.json  one file per chapter, in book order
  BOOK_DIR/widgets/*.js       the book's own widgets, if it has any

Use it when the person has the book file but not the folder it was built from (a new chat, or a book
someone sent them). It only reads the file; nothing in it is run.
"""
import argparse, json, os, re, sys

DATA = re.compile(r'<script id="book-data" type="application/json">(.*?)</script>', re.S)
WIDGET = re.compile(r'<script>/\* ([\w.\- ]+?\.js) \*/\n(.*?)\n</script>', re.S)


def unpack(html):
    m = DATA.search(html)
    if not m:
        raise ValueError('this file is not a study book built by teach-me-everything (no book data inside)')
    try:
        book = json.loads(m.group(1))
    except json.JSONDecodeError:
        raise ValueError('the book data inside this file is damaged, so it cannot be unpacked') from None
    if not isinstance(book, dict) or not isinstance(book.get('topics'), list):
        raise ValueError('this file is not a study book built by teach-me-everything (its data has no chapters)')
    widgets = [(name, code) for name, code in WIDGET.findall(html[m.end():])]
    return book, widgets


def safe_name(s):
    return re.sub(r'[^A-Za-z0-9_-]+', '-', str(s)).strip('-')[:60] or 'topic'


def write(book, widgets, out, force=False):
    if os.path.exists(os.path.join(out, 'book.json')) and not force:
        raise FileExistsError(f'{out} already has a book.json; pick another folder or pass --force')
    topics = book.pop('topics', None) or []
    book['order'] = [t.get('id') for t in topics]
    os.makedirs(os.path.join(out, 'topics'), exist_ok=True)
    with open(os.path.join(out, 'book.json'), 'w', encoding='utf-8') as f:
        json.dump(book, f, ensure_ascii=False, indent=1)
    for i, t in enumerate(topics):
        with open(os.path.join(out, 'topics', f'{i + 1:02d}-{safe_name(t.get("id"))}.json'), 'w', encoding='utf-8') as f:
            json.dump(t, f, ensure_ascii=False, indent=1)
    if widgets:
        os.makedirs(os.path.join(out, 'widgets'), exist_ok=True)
        for name, code in widgets:
            with open(os.path.join(out, 'widgets', os.path.basename(name)), 'w', encoding='utf-8') as f:
                f.write(code)
    return topics


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('html', help='the built book (index.html or any .html file it was saved as)')
    ap.add_argument('-o', '--out', required=True, help='folder to write the source into')
    ap.add_argument('--force', action='store_true', help='write into a folder that already has a book.json')
    a = ap.parse_args()
    try:
        with open(a.html, encoding='utf-8') as f:
            book, widgets = unpack(f.read())
        title = (book.get('meta') or {}).get('title', 'Study book')
        topics = write(book, widgets, a.out, a.force)
    except (OSError, ValueError) as e:
        sys.exit(f'Error: {e}')
    print(f'Unpacked "{title}": {len(topics)} chapters, {len(widgets)} widget file(s) -> {a.out}')
    print('Next: plan the change with guard.py start ' + a.out + ' --change ID (or --add / --remove), edit the files, '
          'run guard.py finish, then build with build.py ' + a.out + ' -o BOOK.html (all three are in this scripts folder).')


if __name__ == '__main__':
    main()
