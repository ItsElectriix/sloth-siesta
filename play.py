#!/usr/bin/env python3
"""Builds the Google Play version, SlothSiesta.aab, from the same game/index.html as the GitHub app.

Raise "code" in play/play.json for every upload to Play. Needs the same tools as build.py, plus bundletool.jar in $TOOLS.
"""
import base64, glob, json, os, re, shutil, subprocess, zipfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TOOLS, KEY = os.path.abspath(os.environ.get('TOOLS', '../tools')), os.path.abspath(os.environ.get('KEY', '../key'))
JAR = os.environ.get('ANDROID_JAR', '/usr/lib/android-sdk/platforms/android-23/android.jar')
v = json.load(open('play/play.json')); B = 'build/play'
def run(*a, **k): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, **k)
shutil.rmtree(B, ignore_errors=True)
for d in ('classes', 'base/manifest', 'base/dex', 'base/assets', 'tools'): os.makedirs(f'{B}/{d}')

s = open('game/index.html').read()
font = base64.b64encode(open('game/outfit.woff2', 'rb').read()).decode()
s, c = re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>', "<style>@font-face{font-family:Outfit;src:url(data:font/woff2;base64," + font + ") format('woff2');font-weight:100 900}</style>", s)
assert c == 1 and s.count('</body>') == 1
s = s.replace('</body>', open('play/play-only.html').read().replace('@VERSION@', v['name']) + '</body>')
open(f'{B}/base/assets/index.html', 'w', newline='\n').write(s)
shutil.copy('game/font-license.txt', f'{B}/base/assets/')

run('javac', '-nowarn', '-Xlint:-options', '-source', '8', '-target', '8', '-bootclasspath', JAR, '-d', f'{B}/classes', *glob.glob('play/java/**/*.java', recursive=True))
run('dalvik-exchange', '--dex', '--min-sdk-version=24', f'--output={B}/base/dex/classes.dex', f'{B}/classes')
with zipfile.ZipFile(f'{TOOLS}/apktool.jar') as z:
    open(f'{B}/tools/aapt2', 'wb').write(z.read('prebuilt/linux/aapt2_64')); open(f'{B}/tools/framework.apk', 'wb').write(z.read('prebuilt/android-framework.jar'))
os.chmod(f'{B}/tools/aapt2', 0o755)
run(f'{B}/tools/aapt2', 'compile', '--dir', 'play/res', '-o', f'{B}/res.zip')
run(f'{B}/tools/aapt2', 'link', '--proto-format', '--auto-add-overlay', '-I', f'{B}/tools/framework.apk', '--manifest', 'play/AndroidManifest.xml', '--min-sdk-version', '24', '--target-sdk-version', '36',
    '--version-code', str(v['code']), '--version-name', v['name'], '--compile-sdk-version-code', '36', '--compile-sdk-version-name', '16', '-R', f'{B}/res.zip', '-o', f'{B}/linked.zip')
with zipfile.ZipFile(f'{B}/linked.zip') as z: z.extractall(f'{B}/base')
os.rename(f'{B}/base/AndroidManifest.xml', f'{B}/base/manifest/AndroidManifest.xml')
shutil.make_archive(f'{B}/base', 'zip', f'{B}/base')
run('java', '-jar', f'{TOOLS}/bundletool.jar', 'build-bundle', f'--modules={B}/base.zip', f'--output={B}/SlothSiesta.aab')
pw = re.search(r'^Password: (.+)$', open(f'{KEY}/README.txt').read(), re.M).group(1)
run('jarsigner', '-keystore', f'{KEY}/sloth-siesta.jks', '-storepass:env', 'PW', '-sigalg', 'SHA256withRSA', '-digestalg', 'SHA-256', f'{B}/SlothSiesta.aab', 'sloth', env={**os.environ, 'PW': pw})
print('Built SlothSiesta.aab', v['name'], 'code', v['code'])
