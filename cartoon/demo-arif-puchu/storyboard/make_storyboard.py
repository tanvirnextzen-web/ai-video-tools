from PIL import Image, ImageDraw, ImageFont
import math, os
BASE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(BASE,"storyboard-options.jpg")
FB="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FR="/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def keyed(name):
    im=Image.open(os.path.join(BASE,name+".png")).convert("RGBA")
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if r>225 and g>230 and b>235: px[x,y]=(r,g,b,0)
    # crop to alpha bbox (ignore soft shadow bottom by trimming)
    bb=im.getchannel("A").getbbox()
    im=im.crop(bb)
    # remove bottom shadow rows: keep 96%
    im=im.crop((0,0,im.width,int(im.height*0.97)))
    return im
CH={n:keyed(n) for n in ["arif","puchu","rasel","mitu","bhulu"]}
def paste(base,name,x,y,h,flip=False,rot=0):
    im=CH[name]; w=int(im.width*h/im.height)
    im=im.resize((w,h),Image.LANCZOS)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    base.alpha_composite(im,(int(x-w/2),int(y-h)))
    return w
def bg(d,W,H,rain=False):
    d.rectangle([0,0,W,H],fill=(168,178,190) if rain else (191,232,247))
    if rain:
        for i in range(0,W,36):
            for j in range(0,240,54): d.line([i+j%20,j,i+j%20-10,j+26],fill=(90,140,190),width=3)
    else:
        d.ellipse([W-110,18,W-40,88],fill=(255,226,122))
        for cx,cy in [(90,55),(300,38)]: d.ellipse([cx-55,cy-18,cx+55,cy+18],fill=(255,255,255))
    for hx,c in [(-30,(246,215,168)),(150,(249,198,192)),(340,(205,234,192)),(520,(192,216,249))]:
        d.rectangle([hx,205,hx+150,330],fill=c); d.polygon([(hx-12,205),(hx+75,145),(hx+162,205)],fill=(138,90,59))
        d.rectangle([hx+58,258,hx+95,330],fill=(107,66,38))
    for tx in [70,285,505]:
        d.rectangle([tx-7,285,tx+7,350],fill=(138,90,59)); d.ellipse([tx-52,205,tx+52,300],fill=(79,163,74))
    d.rectangle([0,330,W,H],fill=(109,184,79)); d.rectangle([0,330,W,344],fill=(93,165,66))
def kite(d,x,y,s=1,rot=0):
    pts=[(x,y-55*s),(x+42*s,y),(x,y+70*s),(x-42*s,y)]
    d.polygon(pts,fill=(226,88,74),outline=(140,43,33)); d.line([pts[0],pts[2]],fill=(255,255,255),width=3); d.line([pts[1],pts[3]],fill=(255,201,60),width=3)
    for i in range(4):
        ty=y+70*s+i*22*s; d.polygon([(x-12*s,ty),(x+12*s,ty),(x,ty+16*s)],fill=(255,201,60) if i%2 else (46,158,91))
def umbrella(d,x,y,mode="normal"):
    if mode=="normal":
        d.pieslice([x-120,y-95,x+120,y+75],180,360,fill=(46,158,91),outline=(20,90,50),width=4)
        for a in range(180,361,36):
            d.line([x,y-8,x+120*math.cos(math.radians(a)),y-8+85*math.sin(math.radians(a))],fill=(20,90,50),width=2)
        d.line([x,y-95,x,y+105],fill=(90,60,30),width=6); d.arc([x-22,y+82,x+22,y+128],0,180,fill=(90,60,30),width=6)
    else: # inverted bowl
        d.pieslice([x-120,y-55,x+120,y+55],0,180,fill=(46,158,91),outline=(20,90,50),width=4)
        if mode=="bowl": d.ellipse([x-95,y-18,x+95,y+22],fill=(110,180,230))
        for a in range(0,181,36):
            d.line([x,y+8,x+120*math.cos(math.radians(a)),y+8+48*math.sin(math.radians(a))],fill=(20,90,50),width=2)
        d.line([x,y+10,x,y+125],fill=(90,60,30),width=6)
def ball(d,x,y,r=26):
    d.ellipse([x-r,y-r,x+r,y+r],fill=(226,88,74),outline=(140,43,33),width=3); d.arc([x-r,y-r//2,x+r,y+r//2],0,180,fill=(255,255,255),width=4)
def bubble(d,W,text):
    f=font(30); tw=d.textlength(text,font=f); x=(W-tw)/2
    d.rounded_rectangle([x-18,12,x+tw+18,66],18,fill=(255,255,255),outline=(60,60,60),width=3)
    d.text((x,20),text,font=f,fill=(30,30,30))
def panel(story,idx):
    W,H=600,430; im=Image.new("RGBA",(W,H),(255,255,255,255)); d=ImageDraw.Draw(im)
    rain = story==2 and idx<6
    bg(d,W,H,rain=rain)
    ground=392
    if story==1:
        if idx==0:
            paste(im,"arif",150,ground,250); paste(im,"rasel",300,ground,245); paste(im,"puchu",470,ground,135,flip=True)
            kite(d,470,300,0.8); d.arc([390,250,540,380],20,300,fill=(80,80,80),width=3)
            d.rounded_rectangle([150,78,450,122],12,fill=(255,201,60)); d.text((300,86),"ক) টানবো   খ) ছাড়বো",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"আরিফ: টানবো, না ছাড়বো?")
        elif idx==1:
            d.line([40,150,560,150],fill=(90,90,90),width=3)
            for i,c in enumerate([(255,143,171),(120,200,255),(255,220,120)]): d.rectangle([70+i*90,150,135+i*90,225],fill=c)
            paste(im,"rasel",180,ground,250); paste(im,"arif",330,ground,250); paste(im,"puchu",500,ground,135,flip=True)
            d.ellipse([205,285,245,325],fill=(200,140,80),outline=(120,80,40),width=4); kite(d,430,335,0.7)
            d.line([225,300,420,320],fill=(80,80,80),width=2); bubble(d,W,"রাসেল: হাওয়া কই?")
        elif idx==2:
            paste(im,"rasel",130,ground,250,rot=8); paste(im,"arif",300,ground,250); paste(im,"puchu",480,ground,150,flip=True)
            kite(d,480,238,0.75); d.line([150,290,455,240],fill=(80,80,80),width=2); bubble(d,W,"পুচু: আমি ঘুড়ি নই!")
        elif idx==3:
            paste(im,"arif",300,ground,255,rot=-14); paste(im,"rasel",130,ground,250); paste(im,"puchu",500,ground,135,flip=True)
            for r in [55,75,95]: d.ellipse([300-r,285-r//3,300+r,285+r//3],outline=(80,80,80),width=3)
            kite(d,470,300,0.7); bubble(d,W,"রাসেল: আরো জোরে দৌড়াও!")
        elif idx==4:
            paste(im,"arif",150,ground,250); paste(im,"rasel",290,ground,245); paste(im,"puchu",470,ground,150,flip=True)
            kite(d,455,120,0.9); d.line([300,300,450,180],fill=(80,80,80),width=2)
            for i in range(5): d.line([60+i*30,120+i*18,150+i*30,120+i*18],fill=(255,255,255),width=5)
            bubble(d,W,"পুচু: হাওয়া এলো!")
        else:
            paste(im,"arif",170,ground,255); paste(im,"rasel",330,ground,245); paste(im,"puchu",500,ground,140,flip=True)
            kite(d,430,95,1.0); d.line([190,285,425,160],fill=(80,80,80),width=2)
            d.rounded_rectangle([120,78,480,122],12,fill=(255,201,60)); d.text((300,86),"ক) আরিফ   খ) পুচু",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"আরিফ: পরেরবার কে টানবে?")
    elif story==2:
        if idx==0:
            paste(im,"mitu",230,ground,250); paste(im,"arif",390,ground,250); paste(im,"puchu",520,ground,130,flip=True)
            umbrella(d,300,150,"inv")
            d.rounded_rectangle([170,78,430,122],12,fill=(255,201,60)); d.text((300,86),"ক) সোজা   খ) উল্টো",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"মিতু: ছাতা ধরবো কোনদিকে?")
        elif idx==1:
            paste(im,"mitu",200,ground,250); paste(im,"arif",360,ground,250); paste(im,"puchu",500,ground,135,flip=True)
            umbrella(d,285,175,"normal"); d.rounded_rectangle([330,270,395,320],10,fill=(255,180,80),outline=(180,100,30),width=3)
            for i in range(3): d.arc([338+i*18,235,360+i*18,272],180,360,fill=(255,255,255),width=4)
            bubble(d,W,"আরিফ: জিলাপি বাঁচাও!")
        elif idx==2:
            paste(im,"mitu",200,ground,250); paste(im,"arif",350,ground,250); paste(im,"puchu",505,ground,150,flip=True)
            umbrella(d,285,165,"normal")
            for i in range(14): d.ellipse([455+i*8,235+(i%4)*22,463+i*8,248+(i%4)*22],fill=(110,180,230))
            bubble(d,W,"পুচু: আমি ভিজে গেলাম!")
        elif idx==3:
            paste(im,"mitu",210,ground,250,rot=6); paste(im,"arif",380,ground,250); paste(im,"puchu",520,ground,130,flip=True)
            umbrella(d,300,148,"bowl"); bubble(d,W,"মিতু: এবার পানি জমছে!")
        elif idx==4:
            paste(im,"mitu",190,ground,250); paste(im,"arif",360,ground,250); paste(im,"puchu",520,ground,135,flip=True)
            umbrella(d,275,145,"bowl")
            d.polygon([(455,345),(515,345),(500,395),(470,395)],fill=(190,90,50)); d.ellipse([465,300,505,350],fill=(79,163,74))
            d.line([390,205,480,320],fill=(110,180,230),width=9); bubble(d,W,"আরিফ: জিলাপি বেঁচে গেছে!")
        else:
            # rain stopped: redraw sunny sky top
            d.rectangle([0,0,W,150],fill=(191,232,247)); d.ellipse([490,18,560,88],fill=(255,226,122))
            paste(im,"mitu",200,ground,250); paste(im,"arif",360,ground,250); paste(im,"puchu",515,ground,145,flip=True)
            d.rounded_rectangle([325,275,400,325],10,fill=(255,180,80),outline=(180,100,30),width=3)
            for i in range(3): d.arc([335+i*20,238,358+i*20,276],180,360,fill=(255,255,255),width=4)
            d.rounded_rectangle([190,78,410,122],12,fill=(255,201,60)); d.text((300,86),"হ্যাঁ / না ?",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"মিতু: বৃষ্টি আবার আসবে?")
    else:
        # puddle + plank base
        def plank(angle_deg):
            d.ellipse([90,355,520,415],fill=(110,160,210)); d.ellipse([140,368,470,405],fill=(140,190,230))
            d.polygon([(275,392),(335,392),(320,355),(290,355)],fill=(190,90,50))
            a=math.radians(angle_deg); cx,cy=305,352; L=235
            x1,y1=cx-L*math.cos(a),cy-L*math.sin(a); x2,y2=cx+L*math.cos(a),cy+L*math.sin(a)
            d.line([x1,y1,x2,y2],fill=(170,115,60),width=20); d.line([x1,y1-8,x2,y2-8],fill=(205,150,90),width=6)
            return (x1,y1),(x2,y2)
        if idx==0:
            (x1,y1),(x2,y2)=plank(10); paste(im,"arif",305,352,250,rot=8); paste(im,"puchu",515,ground,135,flip=True); ball(d,455,360)
            d.rounded_rectangle([160,78,440,122],12,fill=(255,201,60)); d.text((300,86),"ক) লাফ   খ) দাঁড়াও",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"আরিফ: লাফ দেবো, না দাঁড়াবো?")
        elif idx==1:
            plank(4); paste(im,"arif",105,ground,250); paste(im,"puchu",520,ground,135,flip=True); ball(d,460,360)
            bubble(d,W,"আরিফ: জুতা ভিজবে না!")
        elif idx==2:
            plank(-8); paste(im,"arif",330,368,250,rot=-6); paste(im,"puchu",525,ground,140,flip=True); ball(d,455,362)
            bubble(d,W,"পুচু: আরেকটু এগিয়ে এসো!")
        elif idx==3:
            plank(14); paste(im,"bhulu",105,ground,150); paste(im,"arif",390,300,250,rot=12); paste(im,"puchu",540,ground,125,flip=True); ball(d,470,362)
            bubble(d,W,"আরিফ: ভুলু, নামো এখনই!")
        elif idx==4:
            plank(3); paste(im,"bhulu",110,ground,150); paste(im,"arif",430,ground,250); paste(im,"puchu",300,ground,135,flip=True); ball(d,395,330)
            bubble(d,W,"আরিফ: পেয়ে গেছি!")
        else:
            plank(-4); paste(im,"bhulu",115,ground,155); paste(im,"arif",360,ground,255); paste(im,"puchu",525,ground,140,flip=True); ball(d,360,300)
            d.rounded_rectangle([150,78,450,122],12,fill=(255,201,60)); d.text((300,86),"তারা: ১ ২ ৩ ৪ ৫",font=font(28),fill=(40,30,0),anchor="ma")
            bubble(d,W,"আরিফ: ভুলুকে কয় তারা?")
    return im

STORIES=[
 (1,"১. ঘুড়ি উড়বে তো?  — আরিফ + পুচু + রাসেল",(226,88,74),
  ["০–৪সে. হুক: ঘুড়ি মাটিতে, সুতো লেজে","৫–১১সে. হাওয়া নেই, ঘুড়ি পড়ে","১২–২১সে. ঘুড়ি পুচুর মাথায় টুপি","২২–৩২সে. সুতো কোমরে, আরিফ ঘোরে","৩৩–৪৩সে. পুচু টানে, হাওয়া আসে","৪৪–৫০সে. ঘুড়ি ওড়ে, কমেন্ট প্রশ্ন"]),
 (2,"২. ছাতা উল্টে গেল!  — আরিফ + পুচু + মিতু",(46,158,91),
  ["০–৪সে. হুক: উল্টো ছাতা, বৃষ্টি","৫–১১সে. জিলাপি বাঁচানোর চেষ্টা","১২–২১সে. পানি পুচুর গায়ে","২২–৩২সে. ছাতায় পানি জমে","৩৩–৪৩সে. পানি টবে ঢালে","৪৪–৫০সে. বৃষ্টি থামে, জিলাপি খায়"]),
 (3,"৩. পাটাতন দুলছে!  — আরিফ + পুচু + ভুলু",(43,108,176),
  ["০–৪সে. হুক: পাটাতনে আরিফ দুলছে","৫–১১সে. বল ওপারে, জুতা বাঁচাবে","১২–২১সে. টিপটিপ পা, পাটাতন নামে","২২–৩২সে. ভুলু উঠতেই লাফ","৩৩–৪৩সে. ভুলু ভর, বল গড়িয়ে আসে","৪৪–৫০সে. বল পেলো, তারা দাও"]),
]
PW,PH=600,430; CAP=64; COLS=3; GAP=18; M=30
W=M*2+COLS*PW+(COLS-1)*GAP
sec_h=76+2*(PH+CAP)+GAP
H=110+3*sec_h+30
canvas=Image.new("RGB",(W,H),(255,248,235)); d=ImageDraw.Draw(canvas)
d.text((W//2,18),"পুচুর উল্টা বুঝ — স্টোরিবোর্ড (৩টা অপশন)",font=font(46),fill=(50,35,20),anchor="ma")
d.text((W//2,72),"অ্যানিমে স্টুডিও চরিত্র দিয়ে — প্রতিটা ৫০ সেকেন্ড, ৬ প্যানেল",font=font(26,False),fill=(110,90,70),anchor="ma")
y=110
for sid,title,color,caps in STORIES:
    d.rounded_rectangle([M,y,W-M,y+62],16,fill=color)
    d.text((M+24,y+8),title,font=font(36),fill=(255,255,255))
    y+=76
    for i in range(6):
        col,row=i%3,i//3; x=M+col*(PW+GAP); yy=y+row*(PH+CAP+GAP)
        p=panel(sid,i); canvas.paste(p,(x,yy))
        d.rectangle([x,yy,x+PW,yy+PH],outline=(90,70,50),width=3)
        d.rectangle([x,yy+PH,x+PW,yy+PH+CAP],fill=(255,255,255),outline=(90,70,50),width=3)
        d.text((x+PW//2,yy+PH+12),caps[i],font=font(27),fill=(45,35,25),anchor="ma")
    y+=2*(PH+CAP)+GAP
canvas.save(OUT,quality=90)
print(OUT,canvas.size,os.path.getsize(OUT))
