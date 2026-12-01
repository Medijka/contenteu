import numpy as np, math, random, subprocess, textwrap, wave, json, sys, os
from PIL import Image, ImageDraw, ImageFont
W,H=720,1280; SR=44100; FPS=30
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc={}
def F(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(FB,s)
    return _fc[s]
def vgrad(c1,c2,h=H,w=W):
    a=np.zeros((h,w,3),dtype=np.uint8)
    for i in range(3): a[:,:,i]=np.linspace(c1[i],c2[i],h)[:,None]
    return Image.fromarray(a)
def ease(a): a=max(0,min(1,a)); return 1-(1-a)**3
def bounce(a):
    a=max(0,min(1,a)); return 1-(1-a)**3*math.cos(a*9)*(1-a) if a<1 else 1
# ---------------- scenes (static background + dynamic overlay) ----------------
def city():
    im=Image.new("RGB",(W,H),(46,50,100)); im.paste(vgrad((255,178,122),(112,72,165),860),(0,0))
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse([420,360,640,580],fill=(255,230,170,80)); d.ellipse([465,405,595,535],fill=(255,238,195))
    r=random.Random(3); x=-20
    while x<W:
        w=r.randint(50,90); h=r.randint(130,300)
        d.rectangle([x,760-h,x+w,760],fill=(82,58,124))
        for wy in range(760-h+14,745,26):
            for wx in range(x+8,x+w-10,20):
                if r.random()<.4: d.rectangle([wx,wy,wx+8,wy+12],fill=(255,214,120))
        x+=w+r.randint(0,5)
    cx=500;c=(50,34,92)
    for (x0,x1,y0,y1) in [(150,150,650,760),(95,95,545,650),(58,58,455,545),(32,32,385,455)]:
        d.rectangle([cx-x0,y0,cx+x1,y1],fill=c)
    d.polygon([(cx-32,385),(cx,255),(cx+32,385)],fill=c); d.line([cx,255,cx,215],fill=c,width=4)
    for (y0,y1,hw) in [(662,750,135),(556,640,85),(466,535,48)]:
        for yy in range(y0,y1,24):
            for wx in range(cx-hw,cx+hw,22): d.rectangle([wx,yy,wx+8,yy+12],fill=(255,206,110,210))
    im.paste(vgrad((70,100,185),(40,50,120),100,W),(0,760))
    d.rectangle([0,860,W,H],fill=(44,48,98)); d.rectangle([0,860,W,868],fill=(86,92,150))
    return im
def city_dyn(d,t):
    r=random.Random(9)
    for i in range(14):
        x=(r.randint(0,W)+math.sin(t*2+i)*8); y=775+r.randint(0,70)
        d.line([x,y,x+24+10*math.sin(t*3+i),y],fill=(255,230,170,110),width=3)
    x=(t*95)%(W+420)-230
    d.rounded_rectangle([x,714,x+190,764],10,fill=(214,52,72)); d.rectangle([x,736,x+190,746],fill=(255,240,210))
    for k in range(5): d.rectangle([x+14+k*34,720,x+36+k*34,732],fill=(255,244,214))
    d.ellipse([x+16,758,x+36,772],fill=(30,30,50)); d.ellipse([x+150,758,x+170,772],fill=(30,30,50))
    d.line([x+95,714,x+80,690,x+150,690],fill=(30,30,50),width=3)
    for i in range(3):
        bx=(t*60+i*260)%(W+80)-40; by=180+i*70+12*math.sin(t*4+i)
        d.line([bx-14,by,bx-5,by-8+4*math.sin(t*10+i),bx,by],fill=(40,30,80),width=4); d.line([bx,by,bx+5,by-8+4*math.sin(t*10+i),bx+14,by],fill=(40,30,80),width=4)
def office():
    im=Image.new("RGB",(W,H),(240,215,180)); im.paste(vgrad((252,236,208),(240,212,170),860),(0,0))
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle([60,130,330,470],14,fill=(255,255,255)); d.rectangle([76,146,314,454],fill=(150,205,255))
    r=random.Random(4)
    for x in range(76,314,26):
        h=r.randint(50,150); d.rectangle([x,454-h,x+22,454],fill=(90,110,170))
        for yy in range(454-h+8,448,18): d.rectangle([x+5,yy,x+10,yy+8],fill=(255,235,160))
    d.line([195,146,195,454],fill=(255,255,255),width=8); d.line([76,300,314,300],fill=(255,255,255),width=8)
    d.rectangle([0,860,W,H],fill=(196,150,104)); d.rectangle([0,860,W,872],fill=(160,115,72))
    d.rounded_rectangle([330,740,W,870],8,fill=(150,100,60)); d.rectangle([330,740,W,756],fill=(190,135,85))
    d.rounded_rectangle([430,470,690,690],18,fill=(40,44,66)); d.rounded_rectangle([442,482,678,678],10,fill=(235,244,255))
    d.rectangle([540,690,580,740],fill=(60,64,86)); d.rounded_rectangle([500,732,620,748],6,fill=(60,64,86))
    d.ellipse([30,620,110,700],fill=(0,0,0,0))
    d.polygon([(600,740),(612,700),(650,700),(662,740)],fill=(190,90,70))
    return im
def office_dyn(d,t):
    d.ellipse([478,130,602,254],fill=(255,255,255),outline=(90,70,50),width=6)
    a=t*1.2; d.line([540,192,540+34*math.cos(a),192+34*math.sin(a)],fill=(60,50,40),width=5)
    d.line([540,192,540+22*math.cos(a/12),192+22*math.sin(a/12)],fill=(60,50,40),width=7)
    for k,(w,c) in enumerate([(180,(90,130,220)),(140,(150,160,190)),(160,(150,160,190)),(100,(150,160,190)),(150,(150,160,190))]):
        d.rounded_rectangle([458,500+k*24,458+w,512+k*24],5,fill=c)
    if int(t*2)%2==0: d.rectangle([462,628,470,646],fill=(60,70,120))
    for i in range(3):
        sx=626+10*math.sin(t*3+i)+i*3; sy=690-((t*30+i*14)%50)
        d.ellipse([sx-6,sy-6,sx+6,sy+6],fill=(255,255,255,max(0,120-int(((t*30+i*14)%50)*2.4))))
    for k,(dx,dy) in enumerate([(0,0),(-40,25),(40,25),(-20,-30),(25,-35)]):
        d.ellipse([82+dx-26,640+dy-14,82+dx+26,640+dy+14],fill=(70,160,90))
    d.rectangle([66,700,98,744],fill=(190,90,70))
def board():
    im=Image.new("RGB",(W,H),(220,200,160)); im.paste(vgrad((236,220,184),(214,190,146),860),(0,0))
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle([40,170,680,620],18,fill=(138,92,52)); d.rounded_rectangle([60,190,660,600],10,fill=(30,72,62))
    d.rectangle([60,600,660,618],fill=(110,72,42)); d.rectangle([420,596,470,606],fill=(255,255,255))
    d.line([70,70,650,70],fill=(120,90,60),width=3)
    for i,c1 in enumerate([(0,91,187),(255,213,0),(255,255,255),(220,20,60),(0,91,187),(255,213,0)]):
        x=70+i*98; d.polygon([(x,72),(x+70,72),(x+35,150)],fill=c1,outline=(60,50,40))
    d.rectangle([0,860,W,H],fill=(176,134,96)); d.rectangle([0,860,W,872],fill=(140,100,66))
    return im
def board_dyn(d,t):
    r=random.Random(2)
    for i in range(40):
        x=90+r.randint(0,540); y=210+r.randint(0,370)
        d.ellipse([x,y,x+3,y+3],fill=(255,255,255,40))
def mail():
    im=Image.new("RGB",(W,H),(110,190,255)); im.paste(vgrad((96,176,255),(214,240,255),860),(0,0))
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse([-200,760,500,1300],fill=(98,190,120)); d.ellipse([260,800,980,1300],fill=(80,170,108))
    d.rectangle([0,880,W,H],fill=(80,170,108))
    return im
def mail_dyn(d,t):
    for i in range(5):
        x=(100+i*140+t*30*(1+i%3*.4))%(W+160)-80; y=120+i*120+20*math.sin(t*1.6+i)
        d.ellipse([x-50,y-18,x+50,y+18],fill=(255,255,255,200)); d.ellipse([x-20,y-34,x+36,y+10],fill=(255,255,255,200))
    for i in range(4):
        x=(i*190+t*70)%(W+200)-100; y=620-i*85+30*math.sin(t*2+i); s=1-i*.12
        d.rounded_rectangle([x-45*s,y-30*s,x+45*s,y+30*s],8,fill=(255,255,255),outline=(70,90,170),width=3)
        d.line([x-45*s,y-26*s,x,y+6*s,x+45*s,y-26*s],fill=(70,90,170),width=3)
SCENES={"city":(city,city_dyn),"office":(office,office_dyn),"board":(board,board_dyn),"mail":(mail,mail_dyn)}
# ---------------- character ----------------
def char(d,mood,cx,cy,s,t,talk=False,wave_arm=False):
    cy+=math.sin(t*3.2)*s*.03
    dough=(255,238,205);edge=(238,206,150);dark=(60,40,40);line=(200,160,110)
    d.ellipse([cx-s*.55,cy+s*.56,cx+s*.55,cy+s*.7],fill=(0,0,0,55))
    for sx in(-1,1): d.ellipse([cx+sx*s*.28-s*.15,cy+s*.42,cx+sx*s*.28+s*.15,cy+s*.6],fill=(70,90,180))
    up=wave_arm or mood=="point"; wv=math.sin(t*9)*s*.06 if up else 0
    if up:
        d.line([cx+s*.55,cy+s*.05,cx+s*.8,cy-s*.35+wv],fill=edge,width=int(s*.16))
        d.ellipse([cx+s*.71,cy-s*.47+wv,cx+s*.9,cy-s*.27+wv],fill=dough,outline=line,width=3)
    else: d.ellipse([cx+s*.5,cy-s*.02,cx+s*.78,cy+s*.22],fill=dough,outline=line,width=3)
    d.ellipse([cx-s*.78,cy-s*.02,cx-s*.5,cy+s*.22],fill=dough,outline=line,width=3)
    d.ellipse([cx-s*.62,cy-s*.58,cx+s*.62,cy+s*.5],fill=dough,outline=line,width=4)
    for i in range(11):
        x=cx-s*.5+i*s*.1;y=cy+s*.44-(i-5)**2*s*.004
        d.ellipse([x-s*.06,y-s*.06,x+s*.06,y+s*.06],fill=edge,outline=line,width=2)
    for sx in(-1,1): d.ellipse([cx+sx*s*.36-s*.1,cy+s*.08,cx+sx*s*.36+s*.1,cy+s*.2],fill=(255,150,150,170))
    ey=cy-s*.1; blink=(t%3.4)<0.13
    for sx in(-1,1):
        ex=cx+sx*s*.22
        if mood=="happy" or blink: d.arc([ex-s*.09,ey-s*.06,ex+s*.09,ey+s*.1],200,340,fill=dark,width=6)
        else:
            r=s*(.13 if mood=="wow" else .1); d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=dark); d.ellipse([ex-r*.4,ey-r*.6,ex+r*.2,ey-r*.1],fill=(255,255,255))
    if mood=="think": d.line([cx+s*.12,cy-s*.3,cx+s*.34,cy-s*.36],fill=dark,width=6)
    my=cy+s*.14
    if talk:
        h=s*(.03+.09*abs(math.sin(t*13))); d.ellipse([cx-s*.08,my,cx+s*.08,my+h*2],fill=(150,50,60))
    elif mood=="wow": d.ellipse([cx-s*.09,my-s*.02,cx+s*.09,my+s*.16],fill=(150,50,60))
    elif mood=="think": d.line([cx-s*.07,my+s*.04,cx+s*.08,my+s*.02],fill=dark,width=6)
    else: d.arc([cx-s*.14,my-s*.1,cx+s*.14,my+s*.1],20,160,fill=dark,width=6)
    cap=(35,45,90)
    d.polygon([(cx-s*.5,cy-s*.58),(cx,cy-s*.78),(cx+s*.5,cy-s*.58),(cx,cy-s*.42)],fill=cap); d.rectangle([cx-s*.22,cy-s*.5,cx+s*.22,cy-s*.4],fill=cap)
    d.line([cx+s*.4,cy-s*.58,cx+s*.45,cy-s*.3],fill=(255,205,60),width=5); d.ellipse([cx+s*.4,cy-s*.32,cx+s*.5,cy-s*.22],fill=(255,205,60))
    if mood=="think": d.text((cx+s*.55,cy-s*.95),"?",font=F(s*.4),fill=(255,255,255))
# ---------------- audio ----------------
def _noise(L,decay,hp=False):
    x=np.arange(L)/SR;y=np.random.randn(L)
    if hp: y=np.diff(y,prepend=0)
    return y*np.exp(-x*decay)
def music(dur,style):
    n=int(SR*dur);out=np.zeros(n)
    def add(t0,y,g=1.0):
        s_=int(t0*SR)
        if s_>=n or s_<0: return
        e=min(n,s_+len(y));out[s_:e]+=y[:e-s_]*g
    if style=="lofi":
        beat=60/82;chords=[[146.83,174.61,220.0,261.63],[196.0,246.94,293.66,349.23],[130.81,164.81,196.0,246.94],[110.0,130.81,164.81,196.0]]
        for b in range(int(dur/(beat*4))+1):
            ch=chords[b%4];t0=b*beat*4;L=int(beat*4*SR);x=np.arange(L)/SR
            env=np.minimum(1,x/.08)*np.exp(-x*.35)
            pad=sum(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2*f*x)*np.exp(-x*2) for f in ch)*(1+.12*np.sin(2*np.pi*4.5*x))
            add(t0,pad*env,.06)
            for off in (0,2.5):
                xb=np.arange(int(beat*1.8*SR))/SR;add(t0+off*beat,np.sin(2*np.pi*(ch[0]/2)*xb)*np.exp(-xb*2.5),.34)
                xk=np.arange(int(.25*SR))/SR;add(t0+off*beat,np.sin(2*np.pi*(52+90*np.exp(-xk*28))*xk)*np.exp(-xk*11),.55)
            for sn in (1,3):
                xs=np.arange(int(.2*SR))/SR;add(t0+sn*beat,_noise(len(xs),16)*.5+np.sin(2*np.pi*185*xs)*np.exp(-xs*22)*.4,.26)
            for k in range(8):
                tt=t0+(k//2)*beat+(0 if k%2==0 else beat*.66);add(tt,_noise(int(.04*SR),90,True),.05+.03*(k%2==0))
        r=np.random.RandomState(1)
        for _ in range(int(dur*14)): add(r.rand()*dur,np.random.randn(int(.003*SR))*.5,.03)
        out=np.convolve(out,np.ones(5)/5,"same")
    elif style=="pop":
        beat=60/118;roots=[110.0,87.31,130.81,98.0];chords=[[220,261.63,329.63],[174.61,220,261.63],[261.63,329.63,392],[196,246.94,293.66]]
        for b in range(int(dur/(beat*4))+1):
            t0=b*beat*4;ch=chords[b%4];L=int(beat*4*SR);x=np.arange(L)/SR
            pump=1-.75*np.exp(-(x%beat)*9);pad=sum(np.sin(2*np.pi*f*x)+.25*np.sin(2*np.pi*3*f*x) for f in ch)
            add(t0,pad*pump*np.minimum(1,x/.05),.05)
            for k in range(4):
                tb=t0+k*beat;xk=np.arange(int(.25*SR))/SR
                add(tb,np.sin(2*np.pi*(55+100*np.exp(-xk*30))*xk)*np.exp(-xk*10),.6)
                add(tb+beat/2,_noise(int(.05*SR),80,True),.09)
                if k%2==1:
                    xs=np.arange(int(.15*SR))/SR;add(tb,_noise(len(xs),24)*np.minimum(1,xs*200),.22)
            for k in range(8):
                tb=t0+k*beat/2;xb=np.arange(int(beat*.5*SR))/SR;f=roots[b%4]
                add(tb,(np.sin(2*np.pi*f*xb)+.4*np.sin(2*np.pi*2*f*xb))*np.exp(-xb*6),.28)
                f2=ch[(k*3)%3]*2;xl=np.arange(int(beat*.45*SR))/SR
                add(tb,(np.sin(2*np.pi*f2*xl)+.3*np.sin(2*np.pi*2*f2*xl))*np.exp(-xl*9),.07)
        out=np.convolve(out,np.ones(3)/3,"same")
    else:
        return music(dur,"lofi")
    t=np.arange(n)/SR;out*=np.minimum(1,t/1.0)*np.minimum(1,(dur-t)/1.5)
    return out/np.max(np.abs(out))*.55
def sfx(buf,t0,kind):
    s=int(t0*SR)
    if kind=="alarm":
        L=int(.5*SR);x=np.arange(L)/SR;f=np.where((x*8).astype(int)%2==0,880,660);y=np.sign(np.sin(2*np.pi*f*x))*.12*np.minimum(1,(.5-x)*8)
    elif kind=="whoosh":
        L=int(.3*SR);x=np.arange(L)/SR;y=np.random.randn(L)*np.sin(np.pi*x/.3)**2*.18
    else:
        L=int(.16*SR);x=np.arange(L)/SR;y=np.sin(2*np.pi*(700+900*x/.16)*x)*np.exp(-x*18)*.35
    e=min(len(buf),s+L)
    if e>s: buf[s:e]+=y[:e-s]

def _add(buf,t0,y):
    s=int(t0*SR)
    if s>=len(buf): return
    e=min(len(buf),s+len(y)); buf[s:e]+=y[:e-s]
def boom(buf,t0):
    L=int(.9*SR);x=np.arange(L)/SR
    _add(buf,t0,np.sin(2*np.pi*(55+90*np.exp(-x*20))*x)*np.exp(-x*4)*.9+np.random.randn(L)*np.exp(-x*9)*.25)
def drumroll(buf,t0,d):
    t=0.0
    while t<d:
        gap=max(.045,.16-.12*t/d);L=int(.05*SR);x=np.arange(L)/SR
        _add(buf,t0+t,np.random.randn(L)*np.exp(-x*60)*(.1+.3*t/d));t+=gap
def vignette():
    yy,xx=np.mgrid[0:H,0:W];r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    arr=np.zeros((H,W,4),dtype=np.uint8);arr[:,:,3]=(np.clip((r-.6)/.8,0,1)*120).astype(np.uint8);return Image.fromarray(arr,"RGBA")
VIG=vignette()
def spot_mask(cx,cy,rad):
    yy,xx=np.mgrid[0:H,0:W];r=np.sqrt((xx-cx)**2+(yy-cy)**2)/rad
    return Image.fromarray((np.clip(r,0,1)*255).astype(np.uint8),"L")
SPOT=spot_mask(250,800,340)
BLACK=Image.new("RGB",(W,H),(0,0,0))
def glitch(im,t):
    a=np.array(im);r=random.Random(int(t*30))
    a[:,:,0]=np.roll(a[:,:,0],14,axis=1);a[:,:,2]=np.roll(a[:,:,2],-14,axis=1)
    for _ in range(4):
        y=r.randint(0,H-80);h=r.randint(20,80);a[y:y+h]=np.roll(a[y:y+h],r.randint(-60,60),axis=1)
    return Image.fromarray(a)
def zoom_shake(im,t,sl):
    z=1.0;dx=dy=0
    if t<.2: z+=.10*(1-t/.2)
    sk=sl.get("shake")
    if sk is not None and 0<=t-sk<.5:
        k=1-(t-sk)/.5;dx=math.sin(t*90)*14*k;dy=math.cos(t*77)*14*k;z=max(z,1.05)
    if z==1.0 and not dx and not dy: return im
    bw=W/z;bh=H/z;x0=max(0,min(W-bw,(W-bw)/2+dx));y0=max(0,min(H-bh,(H-bh)/2+dy))
    return im.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+bw,y0+bh))
def confetti(d,t):
    cols=[(255,80,100),(255,210,60),(80,200,255),(120,230,140),(255,255,255),(200,120,255)]
    for i in range(80):
        r=random.Random(i);ang=r.uniform(-math.pi*.95,-math.pi*.05);sp=r.uniform(350,950)
        x=360+math.cos(ang)*sp*t;y=380+math.sin(ang)*sp*t+800*t*t;sz=r.randint(8,16);rot=r.uniform(0,6)+t*r.uniform(-10,10)
        pts=[(x+math.cos(rot+k*math.pi/2)*sz,y+math.sin(rot+k*math.pi/2)*sz*.5) for k in range(4)]
        if y<H+30: d.polygon(pts,fill=r.choice(cols)+(int(255*max(0,1-t/2.4)),))
def cold(t,title="УВАГА!",sub="3 СЛОВА, ЯКІ ТЕБЕ ПІДСТАВЛЯТЬ"):
    im=Image.new("RGB",(W,H),(0,0,0));d=ImageDraw.Draw(im,"RGBA")
    if t>=.1:
        d.rectangle([0,0,W,H],fill=(110,0,12) if int(t*4)%2==0 else (70,0,10))
        a=bounce((t-.1)/.35);s=int(250*a);cx,cy=360,500
        if s>10:
            d.polygon([(cx,cy-s),(cx+int(s*1.12),cy+int(s*.82)),(cx-int(s*1.12),cy+int(s*.82))],fill=(255,205,0),outline=(0,0,0))
            f=F(int(s*1.1));tw=d.textlength("!",font=f);d.text((cx-tw/2,cy-s*.45),"!",font=f,fill=(30,20,20))
        f=F(92);tw=d.textlength(title,font=f);d.text(((W-tw)/2+8*math.sin(t*50),130),title,font=f,fill=(255,255,255))
        ln=sub;fs=44
        while d.textlength(ln,font=F(fs))>W-60: fs-=2
        tw=d.textlength(ln,font=F(fs));d.text(((W-tw)/2,880),ln,font=F(fs),fill=(255,230,80))
    return glitch(im,t) if t<.6 else im

import re
VOICES={"uk":"uk-UA-OstapNeural","pl":"pl-PL-ZofiaNeural"}
def split_lang(text):
    text=text.replace("№","номер ").replace("="," це ").replace("«","").replace("»","").replace("🥟","")
    segs=[]
    for tok in text.split():
        lang="pl" if re.search(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]",tok) and not re.search(r"[А-Яа-яІіЇїЄєҐґ]",tok) else "uk"
        if segs and segs[-1][0]==lang: segs[-1][1]+=" "+tok
        else: segs.append([lang,tok])
    return segs
def _tts_seg(txt,voice):
    import asyncio,edge_tts,tempfile
    for _ in range(3):
        try:
            path=tempfile.mktemp(suffix=".mp3");asyncio.run(edge_tts.Communicate(txt,voice,rate="+6%").save(path))
            raw=subprocess.run(["ffmpeg","-v","error","-i",path,"-f","s16le","-ar",str(SR),"-ac","1","-"],capture_output=True).stdout
            a=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768
            if len(a)>SR*.2: return a
        except Exception as e: print("tts fail:",e)
    return None
def _fake_seg(txt,voice):
    L=int(len(txt)*.06*SR);x=np.arange(L)/SR
    return np.random.randn(L)*.1*(0.5+0.5*np.sin(2*np.pi*4*x))
def synth(text):
    if os.environ.get("NO_TTS"): return None
    fn=_fake_seg if os.environ.get("FAKE_TTS") else _tts_seg
    arrs=[]
    for lang,txt in split_lang(text):
        a=fn(txt,VOICES[lang])
        if a is None: return None
        arrs+= [a,np.zeros(int(.06*SR))]
    v=np.concatenate(arrs);return v/max(.05,np.max(np.abs(v)))*.9

# ---------------- render ----------------
def render(name,slides,dur=4.6,style="a",out_dir="videos"):
    os.makedirs(out_dir,exist_ok=True)
    voices=[synth(sl.get("say",sl["text"])) for sl in slides]
    dls=[(max(sl.get("dur",3.0),len(v)/SR+.9) if v is not None else sl.get("dur",dur)) for sl,v in zip(slides,voices)]
    durs=[dl+sl.get("cold",0) for dl,sl in zip(dls,slides)];total=sum(durs)
    starts=[sum(durs[:i]) for i in range(len(slides))]
    aud=music(total,style)
    for i,sl in enumerate(slides):
        c=sl.get("cold",0);st=starts[i]
        if c: boom(aud,st+.08);sfx(aud,st+.15,"alarm")
        sfx(aud,st+c,"whoosh")
        if sl.get("word"): sfx(aud,st+c+sl.get("word_t",.6)+.1,"pop")
        if sl.get("banner"): sfx(aud,st+c+.05,"alarm")
        if sl.get("drama"): drumroll(aud,st+.2,durs[i]-.35)
        if sl.get("confetti") is not None: boom(aud,st+c+sl["confetti"]);sfx(aud,st+c+sl["confetti"]+.1,"pop")
    env=np.full(len(aud),.9)
    spans=[]
    for i,v in enumerate(voices):
        if v is None: continue
        s0=int((starts[i]+slides[i].get("cold",0)+.3)*SR);spans.append((s0,v));env[s0:s0+len(v)]=.42
    k=int(.15*SR);env=np.convolve(env,np.ones(k)/k,"same");aud=aud*env
    for s0,v in spans:
        e0=min(len(aud),s0+len(v))
        if s0<len(aud): aud[s0:e0]+=v[:e0-s0]
    aud=aud/max(1,np.max(np.abs(aud)))
    wav=f"{name}.wav";w=wave.open(wav,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR)
    w.writeframes((np.clip(aud,-1,1)*32767).astype(np.int16).tobytes());w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-c:a","aac","-shortest",f"{out_dir}/{name}.mp4"],stdin=subprocess.PIPE)
    for si,sl in enumerate(slides):
        bg_fn,dyn=SCENES[sl["scene"]];bg=bg_fn();text=sl["text"];word=sl.get("word");cd=sl.get("cold",0)
        fsub=40;lines=textwrap.wrap(text,22)
        if len(lines)>3: fsub=34;lines=textwrap.wrap(text,27)
        lh=fsub+16;wt=sl.get("word_t",.6);vl=(len(voices[si])/SR if voices[si] is not None else None);dl=dls[si]
        for fi in range(int(durs[si]*FPS)):
            tg=fi/FPS
            if tg<cd:
                p.stdin.write(cold(tg,sl.get("cold_title","УВАГА!"),sl.get("cold_sub","3 СЛОВА, ЯКІ ТЕБЕ ПІДСТАВЛЯТЬ")).tobytes());continue
            t=tg-cd;im=bg.copy();d=ImageDraw.Draw(im,"RGBA");dyn(d,t)
            if word:
                a=bounce((t-wt)/.7)
                if a>0:
                    if sl["scene"]=="board":
                        fs=104
                        while d.textlength(word[0],font=F(fs))>540: fs-=4
                        f1=F(fs);f2=F(58 if d.textlength(word[1],font=F(58))<560 else 46);tw=d.textlength(word[0],font=f1)
                        if sl.get("strike"):
                            st=sl["strike"];f3=F(40);tw3=d.textlength(st,font=f3);xx=(W-tw3)/2
                            d.text((xx,205),st,font=f3,fill=(200,200,200,int(200*min(1,a))))
                            d.line([xx-8,230,xx+tw3+8,222],fill=(255,70,80,int(255*min(1,a))),width=7)
                        d.text(((W-tw)/2,262-(1-a)*80),word[0],font=f1,fill=(255,255,255,int(255*min(1,a))))
                        tw=d.textlength(word[1],font=f2);d.text(((W-tw)/2,420),word[1],font=f2,fill=(255,224,110,int(255*min(1,a))))
                        d.line([200,400,520,400],fill=(255,255,255,120),width=3)
                    else:
                        y0=170-(1-a)*320
                        d.rounded_rectangle([200,y0,680,y0+250],28,fill=(255,255,255,240));d.rounded_rectangle([200,y0,680,y0+34],28,fill=(70,90,200));d.rectangle([200,y0+20,680,y0+34],fill=(70,90,200))
                        fs=70
                        while d.textlength(word[0],font=F(fs))>430: fs-=4
                        f1=F(fs);tw=d.textlength(word[0],font=f1);d.text((440-tw/2,y0+60),word[0],font=f1,fill=(35,45,120))
                        fs2=46
                        while d.textlength(word[1],font=F(fs2))>440: fs2-=2
                        f2=F(fs2);tw=d.textlength(word[1],font=f2);d.text((440-tw/2,y0+160),word[1],font=f2,fill=(220,70,80))
            rev=min(1,max(0,(t-.3)/((vl*.92) if vl else dl*.42)))
            jump=-abs(math.sin(min(t,.5)*math.pi/.5))*40*(1 if t<.5 else 0)
            rise=(1-ease(t/.3))*260 if (si==0) else 0
            char(d,sl["mood"],250,800+jump+rise,300,t,talk=((.3<t<.3+vl) if vl else (0<rev<1)),wave_arm=(si==0 and t<3))
            ph=len(lines)*lh+40;py=1240-ph
            d.rounded_rectangle([30,py,690,1240],30,fill=(255,255,255,238))
            shown=int(len(text)*rev+.5);cnt=0;y=py+22
            for ln in lines:
                tw=d.textlength(ln,font=F(fsub));part=ln[:max(0,shown-cnt)];cnt+=len(ln)+1
                d.text(((W-tw)/2,y),part,font=F(fsub),fill=(30,36,70));y+=lh
            if sl.get("badge"):
                r=int(46*(1+.12*math.sin(t*6)))
                d.ellipse([640-r,150-r,640+r,150+r],fill=(226,48,70),outline=(255,255,255),width=5)
                bt="№"+sl["badge"];tw=d.textlength(bt,font=F(34));d.text((640-tw/2,150-20),bt,font=F(34),fill=(255,255,255))
            if sl.get("banner") and t<2.4:
                a=ease(t/.25);sh=int(8*math.sin(t*40))*(1 if t<1.4 else 0);y0=int(120-(1-a)*200)
                d.polygon([(0,y0+sh),(W,y0+sh-18),(W,y0+sh+150),(0,y0+sh+168)],fill=(226,30,50))
                ln=sl["banner"];fs=50
                while d.textlength(ln,font=F(fs))>W-50: fs-=2
                tw=d.textlength(ln,font=F(fs));d.text(((W-tw)/2,y0+sh+52),ln,font=F(fs),fill=(255,255,255))
            if sl.get("confetti") is not None and t>=sl["confetti"]: confetti(d,t-sl["confetti"])
            d.rounded_rectangle([20,20,470,76],28,fill=(0,0,0,110));d.text((40,30),"ВАРІК · польська для життя",font=F(26),fill=(255,255,255))
            d.rectangle([0,0,int(W*((starts[si]+tg)/total)),8],fill=(255,255,255))
            if t<.25: d.rectangle([0,0,W,H],fill=(255,255,255,int(200*(1-t/.25))))
            im=im.convert("RGBA");im=Image.alpha_composite(im,VIG).convert("RGB")
            if sl.get("drama"):
                f=min(1,t/.6)*.82;im=Image.composite(im,BLACK,SPOT.point(lambda v:int(255*(1-(v/255)*f)))) if False else Image.composite(BLACK,im,SPOT.point(lambda v:int(v*f)))
            im=zoom_shake(im,t,sl)
            g=sl.get("glitch")
            if g is not None and 0<=t-g<.4: im=glitch(im,t)
            p.stdin.write(im.tobytes())
    p.stdin.close();p.wait();os.remove(wav)

if __name__=="__main__":
    import datetime
    from zoneinfo import ZoneInfo
    tz=ZoneInfo("Europe/Warsaw"); now=datetime.datetime.now(tz)
    HORIZON=int(os.environ.get("HORIZON","7"))
    bank=json.load(open("bank.json"))
    sched=json.load(open("posted.json")) if os.path.exists("posted.json") else {}
    if isinstance(sched,list): sched={n:"old" for n in sched}
    taken=set(sched.values())
    valid=[]; i=0
    while len(valid)<HORIZON:
        d=(now+datetime.timedelta(days=i)).date(); i+=1
        dt=datetime.datetime.combine(d,datetime.time(18,0),tz)
        if dt>now+datetime.timedelta(minutes=45): valid.append(dt)
    slots=[dt for dt in valid if dt.date().isoformat() not in taken]
    todo=[v for v in bank if v["name"] not in sched]
    pairs=list(zip(slots,todo))
    items=[]
    if not pairs:
        print("QUEUE FULL or BANK EMPTY"); json.dump([],open("queue.json","w")); sys.exit(0)
    voice_ok=False
    if not os.environ.get("NO_TTS"):
        if os.environ.get("FAKE_TTS") or _tts_seg("Перевірка голосу.",VOICES["uk"]) is not None: voice_ok=True
        else:
            os.environ["NO_TTS"]="1"; print("VOICE UNAVAILABLE: rendering without voice")
    for dt,v in pairs:
        render(v["name"],v["slides"],style=v.get("style","lofi"),out_dir="videos")
        items.append({k:v[k] for k in ("name","title","caption","hashtags")}|{"dueAt":dt.isoformat(),"voice":voice_ok})
        print("rendered",v["name"],dt.isoformat(),"voice",voice_ok)
    json.dump(items,open("queue.json","w"),ensure_ascii=False)
