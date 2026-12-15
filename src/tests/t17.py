# Workout share card: every exercise with its own set count, no cut letters, top 5 + "N more", Arabic labels.
import sys
from playwright.sync_api import sync_playwright
from chrome import CHROME, ARGS
LOG = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
def sets(n, w=50, r=8): return [{'w': w, 'r': r, 't': 'n'} for _ in range(n)]
def W(name, ex, prs=()):
    return {'name': name, 'd': '2026-12-14', 'sec': 3000, 'vol': 9000, 'sets': sum(n for e, n in ex), 'prs': [{'e': e, 'w': 80, 'r': 5} for e in prs],
            'ex': [{'e': e, 's': sets(n, 100 if i == 0 else 50)} for i, (e, n) in enumerate(ex)]}
REC = r"""async s=>{await document.fonts.ready;const T=[],P=CanvasRenderingContext2D.prototype,o=P.fillText;
P.fillText=function(t,x,y,m){T.push({t:String(t),x,y,w:this.measureText(String(t)).width,al:this.textAlign,dir:this.direction});return o.apply(this,arguments)};
let c;try{c=sumCard(s)}finally{P.fillText=o}return {T,w:c.width,h:c.height}}"""
def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS); pg = b.new_page(); ERR = []
        pg.on('pageerror', lambda e: ERR.append(str(e))); pg.goto('http://localhost:8765/'); pg.wait_for_timeout(600)
        def card(s, lang='en'):
            pg.evaluate(f"S.lang='{lang}';applyDir()"); return pg.evaluate(REC, s)
        # 18 sets over 6 exercises (the reported bug: only 3 listed, 2 sets each)
        six = W('Push Pull', [('Bench Press', 4), ('Barbell Row', 4), ('Overhead Press', 3), ('Lat Pulldown', 3), ('Biceps Curl', 2), ('Triceps Pushdown', 2)])
        r = card(six); txt = [q['t'] for q in r['T']]; j = ' | '.join(txt)
        ok(r['w'] == 1080 and r['h'] == 1350, 'card is 1080×1350')
        ok(all(e['e'] in txt for e in six['ex']), 'all 6 exercises listed (was only 3)')
        ok(all(f"{len(e['s'])} sets" in txt for e in six['ex']) and txt.count('4 sets') == 2 and txt.count('2 sets') == 2, 'each exercise shows its own set count')
        ok('18' in txt, 'Sets tile shows 18')
        ok('Heaviest lift' in txt and '100 × 8' in txt and 'New PRs' not in txt, 'no PRs: shows Heaviest lift 100 × 8 instead of New PRs 0')
        # 9 exercises: top 5 + "+4 more"
        nine = W('Full Body', [(f'Exercise {k}', 2 + (k % 3)) for k in range(1, 10)], prs=['Exercise 1'])
        r = card(nine); txt = [q['t'] for q in r['T']]
        shown = [e['e'] for e in nine['ex'] if e['e'] in txt]
        ok(len(shown) == 5 and '+4 more' in txt, f'9 exercises: 5 shown + "+4 more" ({len(shown)} shown)')
        ok('New PRs' in txt and 'Heaviest lift' not in txt, 'with a PR: New PRs tile kept')
        # very long names: wrapped, nothing cut, nothing outside the card
        lg = W('Upper Body Hypertrophy Session With A Very Long Name', [('Incline Dumbbell Bench Press (30°, neutral grip)', 4), ('Single-Arm Cable Lateral Raise Behind The Back', 3), ('Chest-Supported T-Bar Row', 3)])
        for lang in ('en', 'ar'):
            r = card(lg, lang); T = r['T']; txt = [q['t'] for q in T]
            for e in lg['ex']:
                parts = [q['t'] for q in T if q['t'] in e['e']]
                ok(' '.join(w for q in parts for w in q.split()) .replace(' ', '') == e['e'].replace(' ', '') or e['e'] in txt, f'{lang}: "{e["e"][:22]}…" kept whole (wrapped, not cut)')
            def inside(q):
                x0 = q['x'] - (0 if (q['al'] == 'left') else q['w']) if q['al'] in ('left', 'right') else q['x'] - q['w'] / 2
                return x0 >= 60 and x0 + q['w'] <= 1020
            bad = [q['t'] for q in T if not inside(q)]
            ok(not bad, f'{lang}: all text inside the card margins {bad[:3]}')
            ok(not any(q['t'].endswith('…') for q in T), f'{lang}: no "…" truncation')
        r = card(six, 'ar'); txt = [q['t'] for q in r['T']]
        ok('أتقل وزن' in txt and 'المجموعات' in txt and 'التمارين' in txt and '4 مجموعات' in txt, 'Arabic labels on the card')
        ok('Bench Press' in txt, 'Arabic: exercise names stay as typed')
        r = card(nine, 'ar'); ok('و4 كمان' in [q['t'] for q in r['T']], 'Arabic: "و4 كمان" for the extra exercises')
        # the Body page has no 3D button
        pg.evaluate("S.lang='en';applyDir();render()"); pg.evaluate("SH={k:'body'};sheet()"); pg.wait_for_timeout(200)
        ok('3D' not in pg.inner_text('body'), 'Body page has no 3D view button')
        ok(not ERR, f'no page errors {ERR[:2]}')
        b.close()
main()
for l in LOG: print(l)
f = sum(1 for l in LOG if l.startswith('FAIL'))
print(f'PASS {len(LOG)-f} FAIL {f}')
