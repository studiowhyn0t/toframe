"""src/index.src.html + 마스크 + 폰트 + 이미지를 합쳐 사이트 파일을 만듭니다.
사용법:  python3 src/build.py      (외부 라이브러리 없어도 됨, fontTools가 있으면 폰트도 자동으로 다시 줄임)

만들어지는 것
- ../index.html           웹사이트용. 폰트·도형·이미지는 ../assets/ 에 따로 두고 주소로 불러옴
                          → 한 번 받은 파일은 브라우저가 기억해서, 다시 와도 또 받지 않음 (데이터 전송량 절약)
- ../toframe-single.html  예전처럼 모든 게 한 파일에 들어간 버전 (더블클릭 실행·아티팩트 게시용)
"""
import base64, hashlib, json, os, re, shutil

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..'))
src = open(os.path.join(here, 'index.src.html'), encoding='utf8').read()

# ── 폰트: 화면에 실제로 나오는 글자만 남긴 아주 작은 폰트 (사용자가 글자를 입력하는 곳이 없어서 가능)
font_path = os.path.join(here, 'fonts', 'gyuri-ui.woff')
orig_ttf = [f for f in os.listdir(os.path.join(here, 'fonts')) if f.endswith('.ttf')]
# 주석(설명글)에 쓰인 글자는 화면에 안 나오니 빼고 셈
# /* */ 와 // 주석은 <script>·<style> 안에서만 지움 — HTML의 accept="image/*" 같은 글자를
# 주석 시작으로 오해해 화면 글자 수백 개가 폰트에서 빠졌던 문제 방지
def _strip_code(m):
    body = re.sub(r'/\*.*?\*/', '', m.group(2), flags=re.S)
    if m.group(1) == 'script':
        body = re.sub(r'(^|\s)//[^\n]*', r'\1', body)
    return body
_vis = re.sub(r'<!--.*?-->', '', src, flags=re.S)
_vis = re.sub(r'<(script|style)\b[^>]*>(.*?)</\1>', _strip_code, _vis, flags=re.S)
used = sorted({c for c in _vis if ord(c) > 0x7f} | {chr(c) for c in range(0x20, 0x7f)})
try:
    from fontTools import subset
    o = subset.Options(); o.flavor = 'woff'; o.layout_features = ['*']; o.notdef_outline = True
    f = subset.load_font(os.path.join(here, 'fonts', orig_ttf[0]), o)
    s = subset.Subsetter(o); s.populate(text=''.join(used)); s.subset(f); subset.save_font(f, font_path, o)
    open(os.path.join(here, 'fonts', 'ui-chars.txt'), 'w', encoding='utf8').write(''.join(used))
except ImportError:
    # fontTools가 없으면 기존 폰트를 그대로 씀. 새로 쓴 글자가 폰트에 없으면 알려줌
    have = set(open(os.path.join(here, 'fonts', 'ui-chars.txt'), encoding='utf8').read())
    miss = [c for c in used if c not in have and not c.isspace()]
    if miss:
        print('※ 폰트에 없는 글자가 있어요:', ''.join(miss))
        print('  pip install fonttools 후 다시 빌드하면 자동으로 들어가요.')

mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp', 'woff': 'font/woff'}
texdir = os.path.join(here, 'textures')
files = {
    'font': font_path,
    'logo': os.path.join(here, 'logo.png'),
    'masks': [os.path.join(here, 'masks', f's{k}.png') for k in range(14)],
    'tex': {f: os.path.join(texdir, f) for f in sorted(os.listdir(texdir)) if f.rsplit('.', 1)[-1].lower() in mime},
}

def data_uri(p):
    return f'data:{mime[p.rsplit(".", 1)[1].lower()]};base64,' + base64.b64encode(open(p, 'rb').read()).decode()

# 웹용: 내용이 바뀌면 이름도 바뀌도록 파일 이름에 지문(hash)을 붙여 assets/ 에 복사
adir = os.path.join(root, 'assets')
if os.path.isdir(adir):
    shutil.rmtree(adir)
os.makedirs(adir)
def asset_url(p):
    b = open(p, 'rb').read()
    name, ext = os.path.splitext(os.path.basename(p))
    out = f'{name}.{hashlib.sha1(b).hexdigest()[:10]}{ext}'
    open(os.path.join(adir, out), 'wb').write(b)
    return '/assets/' + out

def render(link):
    s = src
    s = s.replace('url(data:font/woff;base64,__FONT__)', f'url({link(files["font"])})')
    s = s.replace('data:image/png;base64,__LOGO__', link(files['logo']))
    s = s.replace('__MASKS__', json.dumps([link(p) for p in files['masks']]))
    s = s.replace('__TEX__', json.dumps({k: link(p) for k, p in files['tex'].items()}))
    assert '__FONT__' not in s and '__LOGO__' not in s
    return s

web = render(asset_url)
# 폰트를 미리 받기 시작해서 글자가 늦게 바뀌어 보이는 걸 줄임
font_url = re.search(r'url\((/assets/gyuri-ui\.[^)]+)\)', web).group(1)
web = web.replace('</head>', f'<link rel="preload" href="{font_url}" as="font" type="font/woff" crossorigin>\n</head>', 1)
open(os.path.join(root, 'index.html'), 'w', encoding='utf8').write(web)
single = render(data_uri)
open(os.path.join(root, 'toframe-single.html'), 'w', encoding='utf8').write(single)

# 아이콘(파비콘·홈 화면 아이콘)을 index.html 옆으로 복사
icodir = os.path.join(here, 'icons')
for f in ['favicon.ico', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'site.webmanifest']:
    shutil.copy(os.path.join(icodir, f), os.path.join(root, f))
tot = sum(os.path.getsize(os.path.join(adir, f)) for f in os.listdir(adir))
print(f'완료: index.html {len(web.encode())//1024} KB + assets {tot//1024} KB (처음 한 번만) / toframe-single.html {len(single.encode())//1024} KB')
