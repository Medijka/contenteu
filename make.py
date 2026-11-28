import numpy as np, wave, subprocess, textwrap, math
from PIL import Image, ImageDraw, ImageFont
SR=44100
def music(dur):
    n=int(SR*dur); t=np.arange(n)/SR; out=np.zeros(n)
    bpm=104; beat=60/bpm
    # chord pad progression Am F C G
    chords=[[220,261.63,329.63],[174.61,220,261.63],[261.63,329.63,392],[196,246.94,293.66]]
    for i,tt in enumerate(t):pass
    seg=(t//(beat*4)).astype(int)%4
    for ci,ch in enumerate(chords):
        m=(seg==ci)
        for f in ch: out+=m*0.06*np.sin(2*np.pi*f*t)
    # kick
    k=np.zeros(n); h=np.zeros(n)
    b=0
    while b*beat<dur:
        s=int(b*beat*SR); L=int(0.25*SR)
        if s+L>n:break
        tt=np.arange(L)/SR
        k[s:s+L]+=np.sin(2*np.pi*(60+90*np.exp(-tt*30))*tt)*np.exp(-tt*12)*0.5
        s2=int((b+0.5)*beat*SR); L2=int(0.05*SR)
        if s2+L2<n: h[s2:s2+L2]+=np.random.randn(L2)*np.exp(-np.arange(L2)/SR*80)*0.08
        b+=1
    out+=k+h
    out*=np.minimum(1,t/1.0)*np.minimum(1,(dur-t)/1.5)
    out=out/np.max(np.abs(out))*0.45
    return (out*32767).astype(np.int16)

import numpy as np, subprocess, textwrap, math, wave
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",54)
W,H=720,1280
def whoosh(n,start):
    L=int(0.35*SR);t=np.arange(L)/SR
    x=np.random.randn(L)*np.sin(np.pi*t/0.35)**2*0.25
    return start,x
def audio(total,starts):
    m=music(total).astype(np.float64)/32767
    for s in starts:
        si=int(s*SR);_,x=whoosh(0,s)
        e=min(len(m),si+len(x)); m[si:e]+=x[:e-si]
    m=m/np.max(np.abs(m))*0.6
    return (m*32767).astype(np.int16)
def icon(d,kind,cx,cy,s,bob):
    cy+=bob; W_=(255,255,255); S=(0,0,0)
    if kind=="doc":
        d.rounded_rectangle([cx-s*.5,cy-s*.65,cx+s*.5,cy+s*.65],18,fill=W_)
        for i in range(5): d.rounded_rectangle([cx-s*.35,cy-s*.45+i*s*.22,cx+s*(.35 if i%2==0 else .1),cy-s*.37+i*s*.22],6,fill=(120,140,200))
    elif kind=="envelope":
        d.rounded_rectangle([cx-s*.7,cy-s*.45,cx+s*.7,cy+s*.45],16,fill=W_)
        d.line([cx-s*.7,cy-s*.4,cx,cy+s*.1,cx+s*.7,cy-s*.4],fill=(120,140,200),width=10)
    elif kind=="magnifier":
        d.ellipse([cx-s*.55,cy-s*.65,cx+s*.35,cy+s*.25],outline=W_,width=22)
        d.line([cx+s*.3,cy+s*.2,cx+s*.7,cy+s*.65],fill=W_,width=26)
    elif kind=="check":
        d.ellipse([cx-s*.6,cy-s*.6,cx+s*.6,cy+s*.6],fill=W_)
        d.line([cx-s*.3,cy,cx-s*.05,cy+s*.25,cx+s*.35,cy-s*.25],fill=(40,170,100),width=28,joint="curve")
    elif kind=="laptop":
        d.rounded_rectangle([cx-s*.6,cy-s*.5,cx+s*.6,cy+s*.3],14,fill=W_)
        d.rounded_rectangle([cx-s*.5,cy-s*.4,cx+s*.5,cy+s*.2],8,fill=(60,90,170))
        d.rounded_rectangle([cx-s*.8,cy+s*.3,cx+s*.8,cy+s*.42],8,fill=W_)
    elif kind=="bubble":
        d.rounded_rectangle([cx-s*.7,cy-s*.5,cx+s*.7,cy+s*.35],30,fill=W_)
        d.polygon([(cx-s*.3,cy+s*.3),(cx-s*.5,cy+s*.65),(cx,cy+s*.3)],fill=W_)
        for i in range(3): d.ellipse([cx-s*.4+i*s*.4,cy-s*.12,cx-s*.25+i*s*.4,cy+s*.03],fill=(120,140,200))
    elif kind=="star":
        pts=[]
        for i in range(10):
            r=s*.65 if i%2==0 else s*.28;a=-math.pi/2+i*math.pi/5
            pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
        d.polygon(pts,fill=(255,225,80))
def render(name,items,dur=4):
    fps=30;total=dur*len(items)
    wav=f"{name}.wav"
    w=wave.open(wav,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR)
    w.writeframes(audio(total,[i*dur for i in range(len(items))]).tobytes());w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"videos/{name}.mp4"],stdin=subprocess.PIPE)
    pal=PAL
    for si,(kind,txt) in enumerate(items):
        c1,c2=pal[si%4]
        grad=np.zeros((H,W,3),dtype=np.uint8)
        for ch in range(3): grad[:,:,ch]=np.linspace(c1[ch],c2[ch],H)[:,None]
        lines=textwrap.wrap(txt,16)
        for fi in range(dur*fps):
            tl=fi/fps;a=min(1,tl/0.45);e=1-(1-a)**3
            im=Image.fromarray(grad);d=ImageDraw.Draw(im,"RGBA")
            # soft circles for depth
            for k in range(3):
                ox=int(100+k*250+30*math.sin(tl+k));oy=int(150+k*400+40*math.cos(tl*0.8+k))
                d.ellipse([ox-120,oy-120,ox+120,oy+120],fill=(255,255,255,22))
            bob=int(12*math.sin(tl*3))
            sc=0.6+0.4*e
            icon(d,kind,W//2,380,int(250*sc),bob)
            # text card
            ch=len(lines)*74+50;y0=720
            d.rounded_rectangle([40,y0,W-40,y0+ch],34,fill=(0,0,0,int(110*e)))
            y=y0+25+int((1-e)*40)
            for l in lines:
                tw=d.textlength(l,font=F);d.text(((W-tw)/2,y),l,font=F,fill=(255,255,255,int(255*e)));y+=74
            prog=(si*dur+tl)/total
            d.rectangle([0,0,int(W*prog),12],fill=(255,255,255))
            p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close();p.wait()


import json,sys,os
PALS={"teal":[((17,153,142),(56,239,125)),((72,85,225),(0,201,255)),((142,45,226),(74,0,224)),((255,94,98),(255,153,102))],
"news":[((196,30,58),(120,10,30)),((25,35,70),(10,15,40)),((196,30,58),(90,10,30)),((40,50,95),(15,20,50))],
"sun":[((255,140,0),(255,200,60)),((230,60,90),(255,130,100)),((90,60,200),(150,90,240)),((20,150,170),(60,210,190))],
"night":[((20,30,80),(60,80,170)),((90,40,150),(170,80,200)),((15,90,110),(30,170,170)),((40,40,100),(100,70,180))]}
bank=json.load(open("bank.json"))
done=json.load(open("posted.json")) if os.path.exists("posted.json") else []
todo=[v for v in bank if v["name"] not in done]
if not todo:
    print("BANK EMPTY"); json.dump({},open("next.json","w")); sys.exit(0)
v=todo[0]; PAL=PALS[v["pal"]]
os.makedirs("videos",exist_ok=True)
render(v["name"],[tuple(i) for i in v["items"]],dur=4)
if os.path.exists(v["name"]+".wav"): os.remove(v["name"]+".wav")
json.dump(v,open("next.json","w"),ensure_ascii=False)
print("rendered",v["name"])
