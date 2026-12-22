"""Check source syntax, static references, time series and published file hashes."""
import ast
import csv
import hashlib
from html.parser import HTMLParser
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ('src', 'href') and v and not v.startswith(('https://', '#', 'data:')):
                assert (self.path.parent / v.split("#", 1)[0]).is_file(), (self.path, v)


for path in root.rglob('*'):
    if any(p.startswith('.') for p in path.relative_to(root).parts):
        continue
    if path.suffix == '.py':
        ast.parse(path.read_text(encoding='utf8'), str(path))
    if path.suffix == '.html':
        parser = Links()
        parser.path = path
        parser.feed(path.read_text(encoding='utf8'))
        parser.close()
    if path.suffix == '.csv':
        with path.open(encoding='utf-8-sig') as f:
            header, *rows = csv.reader(f)
        assert len(rows) == 151
        for i, row in enumerate(rows):
            assert len(row) == len(header) and float(row[0]) == i
            assert all(math.isfinite(float(x)) for x in row)

for line in (root / 'SHA256SUMS').read_text().splitlines():
    digest, name = line.split('  ', 1)
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
print('Project files passed')
