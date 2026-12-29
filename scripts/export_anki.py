"""Export explicitly marked recall questions to an Anki UTF-8 TSV."""
import argparse
import csv
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BLOCK = re.compile(r'^<!-- anki:([^\n]*?) -->[ \t]*\n(.*?)^<!-- /anki -->[ \t]*$', re.M | re.S)
HEAD = re.compile(r'^#{3,6} (.+?) \{#([a-zA-Z][a-zA-Z0-9_-]*)\}[ \t]*$')


def source_chunks(path):
    if path.suffix == '.ipynb':
        for cell in json.loads(path.read_text(encoding='utf-8'))['cells']:
            if cell['cell_type'] == 'markdown':
                yield ''.join(cell['source'])
    else:
        yield path.read_text(encoding='utf-8')


def render_md(value, pandoc):
    result = subprocess.run(pandoc + ['--from=markdown', '--to=html', '--mathjax'],
                            input=value, text=True, encoding='utf-8',
                            capture_output=True, check=True)
    return result.stdout.strip().replace('\n', ' ')


def collect(base_url, pandoc):
    seen = set()
    rows = []
    for path in sorted((ROOT / 'notes').rglob('*')):
        if path.suffix not in ('.qmd', '.ipynb') or any(p.startswith('.') for p in path.relative_to(ROOT).parts):
            continue
        for chunk in source_chunks(path):
            matches = list(BLOCK.finditer(chunk))
            if len(matches) != chunk.count('<!-- anki:') or len(matches) != chunk.count('<!-- /anki -->'):
                raise ValueError(f'Unmatched or invalid Anki block: {path}')
            for match in matches:
                tags, body = match.groups()
                lines = body.strip().splitlines()
                heading = HEAD.fullmatch(lines[0]) if lines else None
                if not heading or not '\n'.join(lines[1:]).strip():
                    raise ValueError(f'Expected question heading with stable ID and nonempty answer: {path}')
                question, card_id = heading.groups()
                if card_id in seen:
                    raise ValueError(f'Duplicate card ID: {card_id} ({path})')
                seen.add(card_id)
                relative = path.relative_to(ROOT).with_suffix('.html').as_posix()
                url = f'{base_url.rstrip("/")}/{quote(relative, safe="/")}#{quote(card_id)}'
                link = f'<a href="{html.escape(url, quote=True)}">Read full note</a>'
                rows.append([card_id, render_md(question, pandoc), render_md('\n'.join(lines[1:]), pandoc), link, ' '.join(['quarto', *tags.split()])])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True, help='Published website root, e.g. https://USERNAME.github.io/knowledge-base/')
    parser.add_argument('--output', type=Path, default=ROOT / 'exports' / 'flashcards.tsv')
    args = parser.parse_args()
    parsed = urlsplit(args.base_url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.query or parsed.fragment:
        parser.error('--base-url must be an HTTP(S) website root without query or fragment')
    pandoc = ['quarto', 'pandoc'] if shutil.which('quarto') else ['pandoc'] if shutil.which('pandoc') else None
    if not pandoc:
        parser.error('Install Quarto (or standalone Pandoc) and add it to PATH.')
    try:
        rows = collect(args.base_url, pandoc)
    except (ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Export failed: {error}\n')
    if not rows:
        parser.exit(1, 'No marked flashcards found; export not changed.\n')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8', newline='') as f:
        f.write('#separator:tab\n#html:true\n#columns:ID\tFront\tBack\tSource\tTags\n')
        csv.writer(f, delimiter='\t', lineterminator='\n').writerows(rows)
    print(f'Exported {len(rows)} cards to {args.output}')


if __name__ == '__main__':
    main()
