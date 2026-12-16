# Erzeugt TikTok-Untertitel (ASS) aus voice/words.json: 1-3 Wörter, aktives Wort gelb, kleiner Pop beim Erscheinen.
import json, sys
import os
w = json.load(open(os.environ.get('WORDS', 'voice/words.json')))['words']
SKIP = {int(x) for x in os.environ.get('SKIP', '').split(',') if x}
w = [x for x in w if x['line'] not in SKIP]
# words shown as a big graphic instead (no double text): LINE:word,...
SKIPW = {tuple(x.split(':')) for x in os.environ.get('SKIPW', '').split(',') if x}
w = [x for x in w if (str(x['line']), x['w']) not in SKIPW]
CUTS = [float(c) for c in os.environ.get('CUTS', '').split(',') if c]
DISP = {'Popai': 'Popeye', 'Oggie': 'Augie', 'Fanni': 'Funny', 'Speik': 'Spike', 'Bluui': 'Bluey'}
for x in w: x['w'] = DISP.get(x['w'], x['w'])
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/captions.ass'
Y = int(sys.argv[2]) if len(sys.argv) > 2 else 1290
YMAP = {int(a): int(b) for a, b in (x.split(':') for x in os.environ.get('YMAP', '').split(',') if x)}
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
# satzzeichen aus voice/lines.txt: nach . ? ! : , wird immer ein neuer Block begonnen
import os
END = set()
if os.path.exists('voice/lines.txt'):
    L = [l.split() for l in open('voice/lines.txt', encoding='utf-8').read().splitlines() if l.strip()]
    for li, toks in enumerate(L):
        ws = [k for k, x in enumerate(w) if x['line'] == li]
        if len(ws) == len(toks):
            for k, tok in zip(ws, toks):
                if tok[-1] in '.?!:,': END.add(k)
chunks, cur = [], []
for i, x in enumerate(w):
    cur.append(x)
    nxt = w[i + 1] if i + 1 < len(w) else None
    txt = ' '.join(c['w'] for c in cur)
    if (nxt is None or nxt['line'] != x['line'] or len(cur) >= 2 or len(txt) + 1 + len(nxt['w']) > 14
            or nxt['t0'] - x['t1'] > 0.25 or i in END):
        chunks.append(cur); cur = []
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,116,&H00FFFFFF,&H00FFFFFF,&H00261724,&H00000000,-1,0,0,0,100,100,1,0,1,8,0,5,60,60,0,1
Style: Sh,Inter ExtraBold,116,&HA0000000,&HA0000000,&HA0000000,&H00000000,-1,0,0,0,100,100,1,0,1,14,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
from PIL import ImageFont
_FC = {}
def tw(txt, fs):
    if fs not in _FC: _FC[fs] = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', fs)
    return _FC[fs].getlength(txt) * 1.01 + len(txt) * 1  # spacing 1
def rrect(w, h, r):
    x0, y0, x1, y1 = 0, 0, w, h; k = 0.55 * r
    return (f"m {r} 0 l {w-r} 0 b {w-r+k} 0 {w} {r-k} {w} {r} l {w} {h-r} b {w} {h-r+k} {w-r+k} {h} {w-r} {h} "
            f"l {r} {h} b {r-k} {h} 0 {h-r+k} 0 {h-r} l 0 {r} b 0 {r-k} {r-k} 0 {r} 0")
ev = []
for k, ch in enumerate(chunks):
    end_all = chunks[k + 1][0]['t0'] if k + 1 < len(chunks) else ch[-1]['t1'] + 0.6
    end_all = min(end_all, ch[-1]['t1'] + 0.2)
    nc = [c for c in CUTS if c > ch[0]['t0'] + 0.05]
    if nc: end_all = min(end_all, nc[0] - 0.04)
    line_txt = ' '.join(y['w'].upper() for y in ch)
    fs = 116
    while tw(line_txt, fs) + 16 > 780 and fs > 60: fs -= 2
    y = YMAP.get(ch[0]['line'], Y)
    for j, x in enumerate(ch):
        a = x['t0']
        b = ch[j + 1]['t0'] if j + 1 < len(ch) else end_all
        parts = [('{\\c&H3FD2FF&}' + y_['w'].upper() + '{\\c&HFFFFFF&}') if y_ is x else y_['w'].upper() for y_ in ch]
        pop = '{\\fscx84\\fscy84\\t(0,90,\\fscx104\\fscy104)\\t(90,160,\\fscx100\\fscy100)}' if j == 0 else ''
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\\an5\\pos(540,{y+7})\\fs{fs}\\blur9}}{pop}{line_txt}")
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{fs}\\blur0.6}}{pop}{' '.join(parts)}")
open(OUT, 'w').write(head + '\n'.join(ev) + '\n')
print(len(chunks), 'chunks')
