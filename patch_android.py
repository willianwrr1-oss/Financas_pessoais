"""Ajustes no projeto Android gerado pelo Capacitor: permissões, versão, ícones e splash."""
import os, re
from PIL import Image, ImageDraw

RES = 'android/app/src/main/res'
RUN = os.environ.get('RUN', '1')
COR = '#820AD1'

# 1) permissão de alarme exato (concedida na instalação no Android 13+)
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
if 'USE_EXACT_ALARM' not in s:
    s = s.replace('<uses-permission android:name="android.permission.INTERNET" />',
                  '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.USE_EXACT_ALARM" />')
    assert 'USE_EXACT_ALARM' in s, 'manifest não alterado'
open(p, 'w', encoding='utf-8').write(s)

# 2) versão (cada compilação tem versionCode maior, para atualizar por cima)
p = 'android/app/build.gradle'
s = open(p, encoding='utf-8').read()
s, n1 = re.subn(r'versionCode \d+', 'versionCode ' + RUN, s)
s, n2 = re.subn(r'versionName "[^"]*"', 'versionName "1.3.' + RUN + '"', s)
assert n1 == 1 and n2 == 1, 'build.gradle não alterado'
open(p, 'w', encoding='utf-8').write(s)

# 3) ícones
base = Image.open('icon-512.png').convert('RGBA')
fg = Image.open('icon-foreground.png').convert('RGBA')
for dens, (leg, ada) in {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}.items():
    d = f'{RES}/mipmap-{dens}'
    os.makedirs(d, exist_ok=True)
    im = base.resize((leg, leg), Image.LANCZOS)
    im.save(f'{d}/ic_launcher.png')
    m = Image.new('L', (leg, leg), 0)
    ImageDraw.Draw(m).ellipse((0, 0, leg - 1, leg - 1), fill=255)
    r = Image.new('RGBA', (leg, leg), (0, 0, 0, 0))
    r.paste(im, (0, 0), m)
    r.save(f'{d}/ic_launcher_round.png')
    fg.resize((ada, ada), Image.LANCZOS).save(f'{d}/ic_launcher_foreground.png')
open(f'{RES}/values/ic_launcher_background.xml', 'w', encoding='utf-8').write(
    f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">{COR}</color>\n</resources>\n')

# 4) tela de abertura (splash) roxa com o ícone
p = f'{RES}/values/styles.xml'
s = open(p, encoding='utf-8').read()
novo = ('<item name="windowSplashScreenBackground">@color/ic_launcher_background</item>\n'
        '        <item name="windowSplashScreenAnimatedIcon">@mipmap/ic_launcher_foreground</item>\n'
        '        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>')
s, n = re.subn(r'<item name="android:background">@drawable/splash</item>', novo, s)
assert n == 1, 'styles.xml não alterado'
open(p, 'w', encoding='utf-8').write(s)
print('Projeto Android ajustado (versionCode %s)' % RUN)
