"""Light (ivory) mode. Every fixed colour in the styles becomes a named colour with a dark and a light value,
so dark mode stays exactly as written and light mode reaches every screen. Hand-made light rules live in light.css."""
import re
INK,MUT,LOW,BG,CARD,C2,LINE,LN2,TRK='#17191e','#6b6a69','#85827c','#f4efe6','#fffcf6','#f0e9dc','#e6dfd2','#d8cfbf','#ddd6c9'
RT,RB,RL='#c9282c','#fbe6e0','#efbfb8'
# role -> dark colour -> light colour (b background, t text, f svg, l line, s shadow)
M={'b':{'#fff':INK,'rgba(28,30,36,.97)':'rgba(255,252,246,.98)','rgba(255,255,255,.14)':'rgba(23,25,30,.14)','rgba(255,255,255,.5)':'rgba(23,25,30,.45)','rgba(11,12,15,0)':'rgba(244,239,230,0)',
 'rgba(14,15,18,.7)':'rgba(244,239,230,.94)','rgba(14,15,18,.9)':'rgba(244,239,230,.94)','rgba(14,15,18,.88)':'rgba(255,252,246,.97)','rgba(22,24,29,.96)':'rgba(255,252,246,.97)','rgba(14,15,18,.94)':'rgba(255,252,246,.96)','rgba(14,15,18,.985)':'rgba(255,252,246,.985)',
 'rgba(8,9,12,.92)':'rgba(244,239,230,.96)','rgba(5,6,8,.72)':'rgba(23,25,30,.5)','rgba(0,0,0,.6)':'rgba(23,25,30,.45)','rgba(0,0,0,.55)':'rgba(23,25,30,.45)','rgba(47,191,113,.22)':'rgba(31,157,90,.18)'},
 't':{'#fff':INK,'#000':CARD,'#0b0c0f':CARD,'#2fbf71':'#197a45','#5a93ff':'#2456d8','#8fb4ff':'#2456d8','#7ee2a8':'#197a45','#f5c518':'#8f5f00','#cfb24a':'#8f5f00','#ffb066':'#c25a06','#e7eaf0':'#3a3b3e'},
 'f':{'#fff':INK,'#f3f4f6':INK,'#e9ebef':INK,'#8fb4ff':'#2456d8','#3a3f49':'#d2c9b9'},
 'l':{'rgba(255,255,255,.5)':'rgba(23,25,30,.45)','#3a3320':'#ecd9a6'},'s':{'#0e0f12':CARD,'#fff':INK,'rgba(255,255,255,.28)':'rgba(23,25,30,.2)','rgba(0,0,0,.5)':'rgba(60,45,20,.18)','rgba(0,0,0,.45)':'rgba(60,45,20,.18)','#000a':'rgba(60,45,20,.16)','rgba(0,0,0,.35)':'rgba(60,45,20,.14)','#000':'rgba(60,45,20,.12)','#ffffff12':'#fff0','#ffffff14':'#fff0','#0008':'#0000002e','#000b':'#0000002e'}}
def add(r,v,*k):
    for c in k:M[r].setdefault(c,v)
add('b',BG,'#0b0c0f','#0e0f12');add('b',CARD,'#000','#121418','#14161b','#16181d','#1b1e24');add('b',C2,'#1b1d22','#1d2027','#22262e','#262a32','#242830','#20242e');add('b',TRK,'#2a2d34','#2a2e37','#343842','#3a3b3f','#3a3e47')
add('b',RB,'#1c1214','#1e1416','#22161a','#24141566','#2a1618','#2a1c22','#3a2326');add('b','#fbf0d2','#1c1a14','#271f10','#2b2410','#2a2406')
add('t',LOW,'#5d636e','#6b717c','#7b818c','#7d8390');add('t',MUT,'#8a909c','#9aa0ab','#aab0bb');add('t','#3f4043','#c9ccd3','#c9cdd4','#c9ced8');add('t','#c4bbab','#3a3e47','#3a3f49','#4a4f5a')
add('t',RT,'#ff5a4e','#ff5a55','#ff6b66','#ff8a8d','#ffb3b5','#ffb3bd','#ffb4b5')
add('l',LINE,'#1d2027','#1f2228','#20232a','#262a33');add('l',LN2,'#2a2e37','#2c3038','#2c3039');add('l','#cfc6b6','#3a3e47','#3a3e48','#3a3f49');add('l',RL,'#3a2a2c','#4a2023','#5a2426','#7a3236')
# coloured things keep their own colours (white words on red or blue, and so on)
KEEP=re.compile(r'\.(fab|t|go|go2(?!\.cyg\.on)|fin2|rbb|bigst|rbtn|rcb|rco|wgo|wk3b|rnc|lft|wdb|i3\w*|tz[blrhkt]|cele|pr2|yel|blue|red|wht|pr|dlgp|vd|hero|ps|gwd|wh|ln|tmpz\.on|gl|cyb|dqr::-\w[\w-]*)(?![\w-])|\.tbc (span|svg)|\.tr2::after|\.tr2\.dn \.tk svg|\.gsr i|\.cd\.pd|\.rog:active|\.sr\.ok|\.mz|:root')
C=re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([\d., ]+\)')
def role(p):
    if 'shadow' in p or p=='filter':return 's'
    for k,r in (('background','b'),('border','l'),('outline','l')):
        if p.startswith(k):return r
    return {'color':'t','-webkit-text-fill-color':'t','fill':'f','stroke':'f'}.get(p)
def tok(css):
    """returns the styles with names in place of colours, and the list of names"""
    V={}
    def rule(m):
        sel,body=m[1],m[2]
        if sel.lstrip().startswith('@') or KEEP.search(sel.split('*/')[-1]):return m[0]
        def decl(d):
            r=role(d[1].strip())
            if not r or 'url(' in d[2]:return d[0]
            def c(x):
                o=x[0].lower();n=M[r].get(o)
                if not n:return x[0]
                k='--'+r+re.sub(r'[^0-9a-f]+','_',o.replace('rgba','').strip('#()'))
                V[k]=(o,n);return f'var({k})'
            return d[1]+':'+C.sub(c,d[2])
        return sel+'{'+re.sub(r'([\w-]+\s*):([^;{}]+)',decl,body)+'}'
    out=re.sub(r'([^{}]+)\{([^{}]*)\}',rule,css)
    return out,':root{'+''.join(f'{k}:{o};' for k,(o,n) in V.items())+'}[data-th=lt]{'+''.join(f'{k}:{n};' for k,(o,n) in V.items())+'}'
