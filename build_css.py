"""見た目のファイル（css/site.css・css/home.css）を作る。

ページを開くたびにスマホの中で見た目を組み立てる作り（Tailwind の browser 版）をやめ、
あらかじめ作っておいた見た目のファイルを読み込む作りにするための道具。表示が速くなる。

使い方:
  python3 build_css.py          … 見た目のファイルを作り直し、全ページの読み込み先の ?v= を新しくする
  python3 build_css.py --check  … 作り直しが要るかだけ調べる（何も書き換えない。要る時は終了コード 1）

- 元ファイルは css/site.src.css（ふつうのページ）と css/home.src.css（トップページ。色が違う）。
  色や文字の決まり（@theme）を変える時は、この2つを直してから実行する。
- ページに新しい見た目の指定（class）を足したら、必ず実行する（実行しないと、その指定が効かない）。
  反映前の自動点検（check_site.py）が、作り直し忘れを見つけて止める。
- node（npm）が要る。Tailwind の道具は、このフォルダの外（ホームの .cache）に入れる。
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
TW_VERSION = '4.1.18'  # 固定（変えると見た目の細かい所が変わることがある）
TOOL_DIR = os.path.join(os.path.expanduser('~'), '.cache', f'kireisia-tailwind-{TW_VERSION}')
TARGETS = [('css/site.src.css', 'css/site.css'), ('css/home.src.css', 'css/home.css')]
# 読み込み先の書き方： href="css/site.css?v=xxxx" / "../css/site.css?v=xxxx" / "/css/site.css?v=xxxx"
REF_RE = re.compile(r'((?:\.\./|/)?css/(site|home)\.css)\?v=[0-9a-f]+')


def tool_bin():
    name = 'tailwindcss.cmd' if os.name == 'nt' else 'tailwindcss'
    return os.path.join(TOOL_DIR, 'node_modules', '.bin', name)


def ensure_tool():
    if os.path.exists(tool_bin()):
        return
    npm = shutil.which('npm')
    if not npm:
        sys.exit('[build_css] npm が見つかりません。node（npm）を入れてから、もう一度実行してください。')
    os.makedirs(TOOL_DIR, exist_ok=True)
    print(f'[build_css] 初回だけ、Tailwind {TW_VERSION} を {TOOL_DIR} に入れます…')
    subprocess.run([npm, 'install', '--prefix', TOOL_DIR, '--no-audit', '--no-fund', '--silent',
                    f'@tailwindcss/cli@{TW_VERSION}', f'tailwindcss@{TW_VERSION}'], check=True)


def build_one(src, out_path):
    """src（リポジトリからの相対パス）を元に、out_path に見た目のファイルを作る"""
    text = open(os.path.join(ROOT, src), encoding='utf-8').read()
    css_dir = os.path.dirname(os.path.join(ROOT, src))
    # @source "../xxx" を絶対パスに直す（道具のフォルダで組み立てるため）
    text = re.sub(r'@source "([^"]+)"',
                  lambda m: '@source "' + os.path.normpath(os.path.join(css_dir, m.group(1))).replace('\\', '/') + '"', text)
    fd, tmp_in = tempfile.mkstemp(suffix='.css', dir=TOOL_DIR)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(text)
    try:
        r = subprocess.run([tool_bin(), '-i', tmp_in, '-o', out_path, '--minify'], cwd=TOOL_DIR,
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0 or not os.path.exists(out_path):
            sys.exit(f'[build_css] {src} から作れませんでした:\n{r.stderr}')
    finally:
        os.remove(tmp_in)
    data = open(out_path, encoding='utf-8').read().replace('\r\n', '\n')
    if not data.endswith('\n'):
        data += '\n'
    return data


def page_files():
    files = [f for f in os.listdir(ROOT) if f.endswith('.html')]
    files += [os.path.join('blog', f) for f in os.listdir(os.path.join(ROOT, 'blog')) if f.endswith('.html')]
    return sorted(files)


def short_hash(data):
    return hashlib.md5(data.encode('utf-8')).hexdigest()[:10]


def main():
    check = '--check' in sys.argv[1:]
    ensure_tool()
    new = {}
    with tempfile.TemporaryDirectory(dir=TOOL_DIR) as d:
        for src, out in TARGETS:
            new[out] = build_one(src, os.path.join(d, os.path.basename(out)))
    hashes = {os.path.basename(out)[:-4]: short_hash(data) for out, data in new.items()}

    stale = []
    for out, data in new.items():
        p = os.path.join(ROOT, out)
        cur = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if cur != data:
            stale.append(out)
            if not check:
                open(p, 'w', encoding='utf-8', newline='\n').write(data)

    # 全ページの読み込み先の ?v= を、見た目のファイルの中身に合わせる（古い表示が残らないように）
    for f in page_files():
        p = os.path.join(ROOT, f)
        s = open(p, encoding='utf-8', newline='').read()
        t = REF_RE.sub(lambda m: f'{m.group(1)}?v={hashes[m.group(2)]}', s)
        if t != s:
            stale.append(f)
            if not check:
                open(p, 'w', encoding='utf-8', newline='').write(t)

    if check:
        if stale:
            print('[build_css] 作り直しが必要です: ' + '、'.join(stale[:10]) + ('…' if len(stale) > 10 else ''))
            sys.exit(1)
        print('[build_css] 見た目のファイルは最新です')
    else:
        print('[build_css] 作り直しました: ' + ('、'.join(stale) if stale else '変更なし'))


if __name__ == '__main__':
    main()
