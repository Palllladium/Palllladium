"""Update the single release link in the project card."""
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen


def update(tag):
    if not re.fullmatch(r'v?\d+\.\d+\.\d+', tag):
        raise ValueError(f'Unexpected release tag: {tag!r}')
    path = Path(__file__).resolve().parents[1] / 'README.md'
    text = path.read_text(encoding='utf-8')
    base = 'https://github.com/Palllladium/freehand-sidebar/releases/tag/'
    link = f'<a href="{base}{tag}">{tag}</a>'
    result, count = re.subn(r'<a href="' + re.escape(base) + r'[^"<>]+">[^<]+</a>', link, text)
    if count != 1:
        raise ValueError('Expected exactly one Freehand release link')
    if result != text:
        path.write_text(result, encoding='utf-8')
    print('Freehand Sidebar:', tag)


if __name__ == '__main__':
    req = Request('https://api.github.com/repos/Palllladium/freehand-sidebar/releases/latest')
    if token := os.getenv('GH_TOKEN'):
        req.add_header('Authorization', 'Bearer ' + token)
    with urlopen(req, timeout=30) as response:
        update(json.load(response)['tag_name'])
