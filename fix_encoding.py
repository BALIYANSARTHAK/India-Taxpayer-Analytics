#!/usr/bin/env python3
with open('src/generate_report.py', 'r', encoding='utf-8') as f:
    content = f.read()

replacements = [
    ('\u2192', '->'),
    ('\u2190', '<-'),
    ('\u2014', '-'),
    ('\u2013', '-'),
    ('\u2022', '-'),
    ('\u20b9', 'Rs.'),
    ('\u2019', "'"),
    ('\u2018', "'"),
    ('\u201c', '"'),
    ('\u201d', '"'),
    ('\u2026', '...'),
]
for old, new in replacements:
    content = content.replace(old, new)

# Strip any remaining non-latin-1 chars
content = content.encode('latin-1', errors='replace').decode('latin-1')

with open('src/generate_report.py', 'w', encoding='latin-1') as f:
    f.write(content)
print('Sanitized')
