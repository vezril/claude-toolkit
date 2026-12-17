#!/usr/bin/env python3
"""Check a finished textbook digest set before it is handed to the Librarian.

Usage: check_digest_set.py <digest-dir> [--skill-dir <dir>]

<digest-dir> holds "00 - Index.md" and one "NN - <Chapter title>.md" per chapter.
The required frontmatter keys and section headings are READ FROM THE TEMPLATES in
<skill-dir>/templates, so the templates stay the only definition of the format and
this checker cannot disagree with them. A key whose template line is marked
"# optional" may be left blank; every other key must be filled in.

Checks:
  - the index exists, and lists every chapter file (and no chapter that is absent)
  - every file has its template's frontmatter keys, filled, with the right type
  - every file has its template's "## " sections, each with content under it
  - the file number matches the chapter number in its frontmatter (both are the book's
    own chapter number; a partial set may legitimately have gaps)
  - no "[[wikilink]]" anywhere: linking is the Librarian's job, not the digester's
  - no leftover template scaffolding (<placeholders>, TODO)
  - every chapter records a check_quotes.py run that found 0 quotes unverified

Exit code 1 if anything fails. Standard library only.
"""
import os, re, sys

CHAPTER_RE = re.compile(r'^(\d{2}) - (.+)\.md$')
INDEX_NAME = '00 - Index.md'
RESULT_RE = re.compile(r'check_quotes\.py result:\s*`?(\d+) quotes checked, (\d+) not found verbatim')


def split_frontmatter(text):
    """({key: value}, {optional keys}, body). Empty mapping when there is no frontmatter."""
    m = re.match(r'---\n(.*?)\n---\n?(.*)', text, re.S)
    if not m:
        return {}, set(), text
    keys, optional = {}, set()
    for line in m.group(1).split('\n'):
        if not line.strip() or line.startswith('#') or ':' not in line:
            continue
        k, _, v = line.partition(':')
        k = k.strip()
        v, _, comment = v.partition('#')
        keys[k] = v.strip()
        if 'optional' in comment.lower():
            optional.add(k)
    return keys, optional, m.group(2)


def sections(body):
    """{heading: content} for every '## ' heading, in order."""
    out, current = {}, None
    for line in body.split('\n'):
        if line.startswith('## '):
            current = line[3:].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: '\n'.join(v).strip() for k, v in out.items()}


def is_scaffolding(content, template_content):
    """Content that is still the template's own prompt text, or an unfilled <slot>."""
    if not content:
        return True
    norm = re.sub(r'\s+', ' ', content).strip()
    if norm and norm == re.sub(r'\s+', ' ', template_content).strip():
        return True
    stripped = re.sub(r'^\s*[-|#>*\d.]+', '', norm)
    return bool(re.match(r'^\(.*\)$', stripped.strip()))


def check_file(path, tpl_keys, tpl_optional, tpl_sections, want_type, problems):
    name = os.path.basename(path)
    text = open(path, encoding='utf-8').read()
    keys, _, body = split_frontmatter(text)
    if not keys:
        problems.append(f'{name}: no YAML frontmatter')
        return {}, {}
    for k in tpl_keys:
        if k not in keys:
            problems.append(f'{name}: frontmatter is missing "{k}"')
        elif not keys[k] and k not in tpl_optional:
            problems.append(f'{name}: frontmatter "{k}" is blank')
    if keys.get('type') != want_type:
        problems.append(f'{name}: type is "{keys.get("type")}", expected "{want_type}"')
    secs = sections(body)
    for h, tpl_content in tpl_sections.items():
        if h not in secs:
            problems.append(f'{name}: missing section "## {h}"')
        elif is_scaffolding(secs[h], tpl_content):
            problems.append(f'{name}: section "## {h}" is empty or still template text')
    for m in re.finditer(r'\[\[[^\]]+\]\]', text):
        problems.append(f'{name}: wikilink {m.group()} - the Librarian adds links, not this digest')
    for m in re.finditer(r'(?m)^.*\bTODO\b.*$', text):
        problems.append(f'{name}: leftover TODO: {m.group().strip()[:60]}')
    for m in re.finditer(r'<[a-z][a-z0-9 _/-]{2,}>', text):
        problems.append(f'{name}: unfilled placeholder {m.group()}')
    return keys, secs


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    digest_dir = sys.argv[1]
    skill_dir = (sys.argv[sys.argv.index('--skill-dir') + 1] if '--skill-dir' in sys.argv
                 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tpl_dir = os.path.join(skill_dir, 'templates')
    try:
        chapter_tpl = open(os.path.join(tpl_dir, 'textbook-chapter-digest.md'), encoding='utf-8').read()
        index_tpl = open(os.path.join(tpl_dir, 'textbook-index.md'), encoding='utf-8').read()
    except OSError as e:
        sys.exit(f'cannot read the templates ({e}); pass --skill-dir <skill directory>')
    if not os.path.isdir(digest_dir):
        sys.exit(f'not a directory: {digest_dir}')

    c_keys, c_opt, c_body = split_frontmatter(chapter_tpl)
    i_keys, i_opt, i_body = split_frontmatter(index_tpl)
    c_sections, i_sections = sections(c_body), sections(i_body)

    problems, notes = [], []
    files = sorted(os.listdir(digest_dir))
    chapters = {}
    for name in files:
        m = CHAPTER_RE.match(name)
        if not m or name == INDEX_NAME:
            continue
        chapters[int(m.group(1))] = name

    index_path = os.path.join(digest_dir, INDEX_NAME)
    index_text = ''
    if not os.path.exists(index_path):
        problems.append(f'{INDEX_NAME} is missing')
    else:
        index_text = open(index_path, encoding='utf-8').read()
        check_file(index_path, i_keys, i_opt, i_sections, 'textbook-digest-index', problems)

    if not chapters:
        problems.append('no chapter digests found (expected files named "NN - Title.md")')

    for n in sorted(chapters):
        name = chapters[n]
        path = os.path.join(digest_dir, name)
        keys, secs = check_file(path, c_keys, c_opt, c_sections,
                                'textbook-chapter-digest', problems)
        if keys.get('chapter') and keys['chapter'].split()[0].strip('.:') != str(n):
            problems.append(f'{name}: frontmatter chapter "{keys["chapter"]}" '
                            f'does not match the file number {n:02d}')
        verification = secs.get('Verification', '')
        m = RESULT_RE.search(verification)
        if not m:
            problems.append(f'{name}: Verification has no check_quotes.py result line '
                            '(run the checker and paste its output)')
        elif m.group(2) != '0':
            problems.append(f'{name}: check_quotes.py reported {m.group(2)} quotes '
                            'not found verbatim; fix them and re-run')
        elif m.group(1) == '0':
            problems.append(f'{name}: check_quotes.py checked 0 quotes; a chapter digest '
                            'with no verifiable quotation is not evidence of a real read')
        # A prerequisite outside the set is normal for a partial digest, so this is a
        # note for the Librarian, not a failure.
        for prereq in re.findall(r'\b(?:ch|chapter)\.?\s*(\d{1,2})\b', keys.get('prerequisites', ''),
                                 re.I):
            if int(prereq) not in chapters:
                notes.append(f'{name}: prerequisite chapter {prereq} is not digested in '
                             'this set; the Librarian will have nothing to link it to')
        if index_text and name[:-3] not in index_text:
            problems.append(f'{INDEX_NAME}: does not list "{name[:-3]}"')

    for m in re.finditer(r'^\s*[-|]\s*\[?(\d{2}) - ([^\]|\n]+?)\]?\s*(?:\||$)', index_text, re.M):
        if int(m.group(1)) not in chapters:
            problems.append(f'{INDEX_NAME}: lists chapter {m.group(1)}, which has no file')

    print(f'{len(chapters)} chapter digests checked, {len(problems)} problems')
    for p in problems:
        print('  PROBLEM:', p)
    for n in notes:
        print('  NOTE:', n)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
