#!/usr/bin/env python3
"""Refresh the "Recently shipped" block: python3 .github/scripts/update-readme.py [README.md]"""
import html, json, os, re, sys, urllib.parse, urllib.request

USER, PACKAGES = 'DikshantJangra', ['newtonclaw', 'blazeresolver']

def get(url):
    headers = {'User-Agent': 'profile-readme'}
    if url.startswith('https://api.github.com/') and os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)

def clean(title):
    """Titles are editable by other repos' maintainers: keep them as plain text."""
    t = html.escape(' '.join(title.split())[:100], quote=False)
    return re.sub(r'([\\`*_\[\]!])', r'\\\1', t)

def replace(readme, lines):
    new, n = re.subn(r'(<!-- shipped:start -->\n).*?(<!-- shipped:end -->)',
                     lambda m: m[1] + ''.join(l + '\n' for l in lines) + m[2], readme, flags=re.S)
    if n != 1: raise SystemExit('markers not found')
    return new

def main(path):
    lines = [f'- 📦 [{p}@{get(f"https://registry.npmjs.org/{p}/latest")["version"]}](https://www.npmjs.com/package/{p})' for p in PACKAGES]
    q = urllib.parse.quote(f'author:{USER} is:pr is:merged is:public -user:{USER} -org:blazeeats-in -org:krstationers')
    prs = {}  # one per repo, so a single busy project cannot fill the list
    for pr in get(f'https://api.github.com/search/issues?q={q}&sort=updated&per_page=30')['items']:
        prs.setdefault(pr['repository_url'].split('/repos/')[1], pr)
    for repo, pr in list(prs.items())[:3]:
        lines.append(f'- 🔀 [{clean(pr["title"])}]({pr["html_url"]}) in {repo}')
    with open(path) as f: old = f.read()
    with open(path, 'w') as f: f.write(replace(old, lines))

assert replace('a<!-- shipped:start -->\nold\n<!-- shipped:end -->b', ['x']) == 'a<!-- shipped:start -->\nx\n<!-- shipped:end -->b'
assert clean('<!-- x --> [a](b)') == r'&lt;\!-- x --&gt; \[a\](b)'
main(sys.argv[1] if len(sys.argv) > 1 else 'README.md')
