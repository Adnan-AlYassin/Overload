# Letter shapes (cap height 100). Drawn as polygons, not a font.
A_PEAK="M0,100 L31,0 L55,0 L86,100 L62,100 L43,36 L24,100 Z"
Q="M30,0 H56 A30,30 0 0 1 86,30 V70 A30,30 0 0 1 56,100 H30 A30,30 0 0 1 0,70 V30 A30,30 0 0 1 30,0 Z M33,22 A11,11 0 0 0 22,33 V67 A11,11 0 0 0 33,78 H53 A11,11 0 0 0 64,67 V33 A11,11 0 0 0 53,22 Z"
QT="M50,66 L71,66 L98,112 L77,112 Z"
W="M0,0 L23,0 L35,60 L47,0 L65,0 L77,60 L89,0 L112,0 L92,100 L68,100 L56,44 L44,100 L20,100 Z"
WID={'A':86,'Q':86,'W':112}
def word(x,y,s,cols,skew=-10,gap=12,bar=None):
    out=[];cx=0
    for i,(ch,c) in enumerate(zip('AQWA',cols)):
        if ch=='A':
            p=f'<path d="{A_PEAK}" fill="{c}"/>'
            if bar and i==bar[0]:p+=bar[1]
        elif ch=='Q':p=f'<path d="{Q}" fill="{c}" fill-rule="evenodd"/><path d="{QT}" fill="{c}"/>'
        else:p=f'<path d="{W}" fill="{c}"/>'
        out.append(f'<g transform="translate({cx},0)">{p}</g>');cx+=WID[ch]+gap
    return f'<g transform="translate({x},{y}) scale({s}) skewX({skew})">{"".join(out)}</g>',cx-gap
W_,R,BL,YE,GR,BG='#f3f4f6','#e5383b','#2f6bff','#f5c518','#2fbf71','#0e0f12'
def plates(side):
    # side=+1 right, -1 left; plates around x=0
    hs=[(54,R),(44,BL),(34,YE),(26,GR)];o='';x=0
    for h,c in hs:
        w=9;px=x if side>0 else -x-w
        o+=f'<rect x="{px}" y="{-h/2}" width="{w}" height="{h}" rx="2.5" fill="{c}"/>';x+=w+3
    return o
def barbell_A_icon():
    # chevron A with a barbell through it
    a=f'<g transform="translate(-43,-50)"><path d="{A_PEAK}" fill="{W_}"/></g>'
    bar=f'<rect x="-104" y="10" width="208" height="8" rx="4" fill="#9aa1ad"/><g transform="translate(40,14)">{plates(1)}</g><g transform="translate(-40,14)">{plates(-1)}</g>'
    return a+bar
cards=[]
# Concept 1: Peak
icon1=f'<rect width="300" height="300" rx="68" fill="{BG}"/><g transform="translate(150,152) scale(1.35) skewX(-10)"><g transform="translate(-78,-38)"><path d="{A_PEAK}" fill="{W_}"/></g><g transform="translate(-14,-62)"><path d="{A_PEAK}" fill="{R}"/></g></g>'
w1,wd1=word(0,0,1,[W_,W_,R,W_])
cards.append(('A · Peak','Two rising peaks: "stronger every time". Letters drawn as sharp shapes; both A\'s are upward arrows.',icon1,w1,wd1,None))
# Concept 2: Barbell A
icon2=f'<rect width="300" height="300" rx="68" fill="{BG}"/><g transform="translate(150,152) scale(1.18)">{barbell_A_icon()}</g>'
barA=f'<rect x="10" y="60" width="66" height="12" rx="3" fill="{R}"/><rect x="2" y="50" width="7" height="32" rx="2" fill="{R}"/><rect x="77" y="50" width="7" height="32" rx="2" fill="{R}"/>'
w2,wd2=word(0,0,1,[W_,W_,W_,W_],bar=(0,barA))
cards.append(('B · Barbell A','The A becomes a loaded barbell, the same plates as your Prime card. In the wordmark the first A gets a red barbell as its crossbar.',icon2,w2,wd2,None))
# Concept 3: Monogram badge
icon3=f'<rect width="300" height="300" rx="68" fill="{R}"/><g transform="translate(150,150) scale(1.0) skewX(-10)"><g transform="translate(-101,-104)"><path d="{A_PEAK}" fill="#fff"/><g transform="translate(98,0)"><path d="{Q}" fill="#fff" fill-rule="evenodd"/><path d="{QT}" fill="#fff"/></g></g><g transform="translate(-110,10)"><path d="{W}" fill="#fff"/><g transform="translate(124,0)"><path d="{A_PEAK}" fill="#fff"/></g></g></g>'
w3,wd3=word(0,0,1,[W_,W_,W_,R])
cards.append(('C · Monogram','A stacked AQ/WA block, like a gym badge. Bold as an app icon, and the red square stands out on any home screen.',icon3,w3,wd3,None))
sv=[]
H=560
for i,(t,desc,icon,wm,wd,_) in enumerate(cards):
    y=i*H
    sv.append(f'''<g transform="translate(0,{y})">
<text x="70" y="70" font-family="DM" font-size="34" font-weight="500" fill="#111">{t}</text>
<text x="70" y="108" font-family="DM" font-size="19" fill="#666">{desc}</text>
<g transform="translate(70,140)"><g filter="url(#sh)">{icon}</g></g>
<text x="220" y="476" text-anchor="middle" font-family="DM" font-size="16" fill="#777">App icon</text>
<rect x="420" y="140" width="1110" height="300" rx="40" fill="{BG}"/>
{wm.replace('translate(0,0) scale(1)',f'translate({975-wd*1.3/2+12},{205}) scale(1.3)')}
<text x="975" y="410" text-anchor="middle" font-family="AR" font-size="44" fill="#8a909c">أقوى</text>
<text x="975" y="476" text-anchor="middle" font-family="DM" font-size="16" fill="#777">Wordmark</text></g>''')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{H*len(cards)+20}" viewBox="0 0 1600 {H*len(cards)+20}"><defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-opacity=".35"/></filter><style>@font-face{{font-family:AR;src:url(ar700.woff2)}}@font-face{{font-family:DM;src:url(dm500.woff2)}}</style></defs><rect width="100%" height="100%" fill="#ebecef"/>{"".join(sv)}</svg>'''
open('logos.svg','w').write(svg)
open('logos.html','w').write('<html><body style="margin:0">'+svg+'</body></html>')
