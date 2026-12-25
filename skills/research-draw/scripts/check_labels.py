"""Check native figlib labels against a reviewed paper vocabulary. See references/labels.md."""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from xml.etree import ElementTree as ET


def clean(text):
    return ' '.join(unicodedata.normalize('NFC', text).split())


class Label(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        self.parts.append({'br': '\n', 'sub': '_{', 'sup': '^{'}.get(tag, ''))

    def handle_endtag(self, tag):
        if tag in ('sub', 'sup'):
            self.parts.append('}')


def inventory(stem):
    """Keep figlib node ids and script levels. draw.io stores one HTML label per cell."""
    labels = {}
    for cell in ET.parse(str(stem)+'.drawio').iter('mxCell'):
        if not cell.get('value'):
            continue
        key = cell.get('id', '')
        if key.startswith('n_'):
            key = key[2:]
        if key in labels:
            raise ValueError(f'duplicate cell {key}')
        parser = Label()
        parser.feed(cell.get('value'))
        parser.close()
        labels[key] = ''.join(parser.parts)
    if not labels:
        raise ValueError('no editable labels found in '+str(stem)+'.drawio')
    return labels


def svg_lines(stem):
    # figlib emits one text per line. dy is relative to the preceding tspan.
    for line in ET.parse(str(stem)+'.svg').findall('.//{*}text'):
        parts = [line.text or '']
        dy = 0
        for span in line:
            dy += float(span.get('dy', 0))
            value = ''.join(span.itertext())
            if abs(dy) > 0.05:
                value = ('_{' if dy > 0 else '^{') + value + '}'
            parts.extend([value, span.tail or ''])
        yield line.get('data-node'), clean(''.join(parts))


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key '+key)
        result[key] = value
    return result


ACRONYM = re.compile(r'(?<!\w)\w*[A-Z]\w*[A-Z]\w*(?!\w)')
REF = re.compile(r'\[\[([\w.-]+)\]\]')


def check_terms(terms, base=Path('.')):
    """Compare the vocabulary with the paper. Needs no drawing, so run it before the first one."""
    if not terms:
        raise ValueError('empty vocabulary')
    issues, sources = [], {}
    for key, term in terms.items():
        filename, text = term['source'], term['text']
        anchor = term.get('tex', text)
        if not filename.strip() or not text.strip() or not anchor.strip():
            raise ValueError(f'{key} needs text and paper source')
        if filename not in sources:
            sources[filename] = clean((base / filename).read_text(encoding='utf-8'))
        if clean(anchor) not in sources[filename]:
            issues.append(f'SOURCE {key}: missing {anchor!r} in {filename}')
    return issues, sources


def paper_names(literal, terms, sources):
    """Paper acronyms typed as plain text, which would skip the vocabulary."""
    known = {name for term in terms.values() for name in ACRONYM.findall(term['text'])}
    known.update(name for text in sources.values() for name in ACRONYM.findall(text))
    return [name for name in dict.fromkeys(ACRONYM.findall(literal)) if name in known]


def check(stem, spec, base=Path('.')):
    labels = inventory(stem)
    expected = spec['figures'][Path(stem).name]
    terms = spec['terms']
    if not expected:
        raise ValueError('empty expected labels')
    issues, sources = check_terms(terms, base)
    used = set()
    for key in sorted(labels.keys() | expected.keys()):
        if key not in expected:
            issues.append(f'UNREVIEWED {key}: {labels[key]!r}')
            continue
        refs = []
        def expand(match):
            name = match.group(1)
            used.add(name)
            refs.append(terms[name]['source'])
            return terms[name]['text']
        wanted = REF.sub(expand, expected[key])
        for name in paper_names(REF.sub(' ', expected[key]), terms, sources):
            issues.append(f'LITERAL {key}: {name!r} is a paper name, reference it as [[key]]')
        if key not in labels or clean(labels[key]) != clean(wanted):
            source = ' / '.join(dict.fromkeys(refs))
            issues.append(f'LABEL {key}: expected {wanted!r}, got {labels.get(key)!r} ({source or "reviewed label"})')
    if not used:
        issues.append("UNREVIEWED no paper terms referenced")
    lines = list(svg_lines(stem))
    if any(key is not None for key, _ in lines):
        grouped = {}
        for key, line in lines:
            grouped.setdefault(key, []).append(line)
        for key in labels.keys() | grouped.keys():
            value = clean(' '.join(grouped.get(key, [])))
            if key not in labels or value != clean(labels[key]):
                issues.append(f'EXPORT SVG {key}: {value!r}, draw.io: {labels.get(key)!r}')
    else:
        # Older exports don't identify the node owning each SVG line.
        draw = Counter(clean(line) for label in labels.values() for line in label.split('\n') if clean(line))
        svg = Counter(line for _, line in lines if line)
        for side, diff in [('draw.io', draw-svg), ('SVG', svg-draw)]:
            for text, count in diff.items():
                issues.append(f'EXPORT {side} only ({count}): {text!r}')
    return issues


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stem', nargs='?', help='path without .svg or .drawio. Omit to check only the vocabulary, before drawing')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--list', action='store_true', help='print current labels for review')
    mode.add_argument('--paper', type=Path, help='reviewed JSON vocabulary and expected labels')
    args = p.parse_args()
    if args.list and not args.stem:
        p.error('--list needs a figure')
    try:
        if args.list:
            print(json.dumps(inventory(args.stem), ensure_ascii=False, indent=2))
            return 0
        spec = json.loads(args.paper.read_text(encoding='utf-8'), object_pairs_hook=unique)
        issues = check(args.stem, spec, args.paper.parent) if args.stem else check_terms(spec['terms'], args.paper.parent)[0]
    except (ValueError, OSError, ET.ParseError, KeyError, TypeError, AttributeError) as exc:
        p.error(f'cannot check {args.stem or args.paper}: {exc}')
    for issue in issues:
        print(issue)
    print(f'{args.stem}: {len(issues)} label issues against {args.paper}' if args.stem else f'{args.paper}: {len(issues)} vocabulary issues')
    return int(bool(issues))


if __name__ == '__main__':
    sys.exit(main())
