"""src/index.src.html + 마스크 + 폰트를 합쳐 한 파일짜리 ../index.html 을 만듭니다.
사용법:  python3 src/build.py      (외부 라이브러리 필요 없음)"""
import base64, json, os
here = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(here, 'index.src.html'), encoding='utf8').read()
font = base64.b64encode(open(os.path.join(here, 'fonts', 'gyuri-sub.woff'), 'rb').read()).decode()
masks = ['data:image/png;base64,' + base64.b64encode(open(os.path.join(here, 'masks', f's{k}.png'), 'rb').read()).decode() for k in range(14)]
logo = base64.b64encode(open(os.path.join(here, 'logo.png'), 'rb').read()).decode()
mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp'}
texdir = os.path.join(here, 'textures')
tex = {f: f'data:{mime[f.rsplit(".", 1)[1].lower()]};base64,' + base64.b64encode(open(os.path.join(texdir, f), 'rb').read()).decode()
       for f in sorted(os.listdir(texdir)) if f.rsplit('.', 1)[-1].lower() in mime}
s = s.replace('__TEX__', json.dumps(tex)).replace('__LOGO__', logo).replace('__FONT__', font).replace('__MASKS__', json.dumps(masks))
out = os.path.join(here, '..', 'index.html')
open(out, 'w', encoding='utf8').write(s)
# 아이콘(파비콘·홈 화면 아이콘)을 index.html 옆으로 복사
import shutil
icodir = os.path.join(here, 'icons')
for f in ['favicon.ico', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'site.webmanifest']:
    shutil.copy(os.path.join(icodir, f), os.path.join(here, '..', f))
print('완료:', os.path.normpath(out), f'{len(s)//1024} KB')
