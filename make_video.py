from os import makedirs
from os.path import exists, abspath
from json import load as jload, dump as jdump
from asyncio import run as arun
from subprocess import run as srun
from textwrap import wrap
from requests import get as rget
from PIL.Image import open as imopen, new as imnew
from PIL.ImageDraw import Draw
from PIL.ImageFont import truetype
from edge_tts import Communicate
from cities import CITIES

W,H=1920,1080
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
makedirs("work",exist_ok=True)
makedirs("output",exist_ok=True)

def font(s):
    return truetype(FONT,s)

def get_index():
    if exists("progress.json"):
        return jload(open("progress.json")).get("index",0)
    return 0

def fetch_image(query,path):
    try:
        r=rget("https://en.wikipedia.org/w/api.php",params={"action":"query","titles":query,"prop":"pageimages","format":"json","pithumbsize":1600},headers={"User-Agent":"VickyYatra/1.0"},timeout=20)
        pages=r.json()["query"]["pages"]
        for k in pages:
            p=pages[k]
            if "thumbnail" in p:
                img=rget(p["thumbnail"]["source"],headers={"User-Agent":"VickyYatra/1.0"},timeout=30)
                open(path,"wb").write(img.content)
                return True
    except Exception as e:
        print("image fail",query,e)
    return False

def make_frame(src,title,subtitle,out):
    if src and exists(src):
        im=imopen(src).convert("RGB")
    else:
        im=imnew("RGB",(W,H),(255,140,0))
    scale=max(W/im.width,H/im.height)
    im=im.resize((int(im.width_scale),int(im.height_scale)))
    x=(im.width-W)//2
    y=(im.height-H)//2
    im=im.crop((x,y,x+W,y+H))
    d=Draw(im,"RGBA")
    http://d.rectangle([0,H-300,W,H],fill=(0,0,0,170))
    http://d.rectangle([0,0,W,90],fill=(0,0,0,140))
    http://d.text((50,25),"VICKY ALL INDIA YATRA",font=font(42),fill=(255,200,0))
    lines=wrap(title,width=34)
    yy=H-270
    for line in lines[:2]:
        http://d.text((50,yy),line,font=font(72),fill=(255,255,255))
        yy+=85
    http://d.text((50,H-80),subtitle,font=font(40),fill=(255,220,120))
    http://im.save(out,quality=92)

async def tts(text,path):
    c=Communicate(text,"hi-IN-MadhurNeural",rate="-5%")
    await http://c.save(path)

def segment(img,audio,out):
    srun(["ffmpeg","-y","-loop","1","-i",img,"-i",audio,"-c:v","libx264","-tune","stillimage","-c:a","aac","-b:a","192k","-pix_fmt","yuv420p","-r","25","-shortest",out],check=True)

def main():
    idx=get_index()%len(CITIES)
    city=CITIES[idx]
    name=city["name"]
    state=city["state"]
    places=city["places"]
    foods=", ".join(city["food"])
    print("City",idx+1,name)
    scenes=[]
    http://scenes.append((name+" "+state,"Namaste doston! Main hoon Vicky, aur aaj humari All India Yatra pahunchi hai "+name+", "+state+" mein. Aaj hum yahan ki sabse khaas jagahen dekhenge, yahan ka khana khayenge, aur is sheher ki kahani samjhenge. To chaliye, yatra shuru karte hain!",name+", "+state))
    for i,p in enumerate(places):
        http://scenes.append((p,"Ab hum aa gaye hain "+p+". Ye "+name+" ki sabse mashhoor jagahon mein se ek hai. Yahan ki khoobsurati aur mahaul dekh kar aapko samajh aayega ki log door door se yahan kyun aate hain. Agar aap "+name+" aayen, to is jagah ko bilkul miss mat karna.",name+" | Jagah "+str(i+1)+"/"+str(len(places))))
    http://scenes.append((name+" Food","Ab baat karte hain khane ki! "+name+" mein aapko zaroor try karna chahiye: "+foods+". Yahan ka swaad hi is sheher ki asli pehchan hai. Pet bhar gaya, dil khush ho gaya!",name+" ka khana"))
    http://scenes.append(("Dhanyavaad","To doston, ye thi humari "+name+" ki yatra. Agle video mein hum ek naye sheher jayenge. Agar video pasand aaya to like karo, channel ko subscribe karo, aur comment mein batao ki Vicky ko agla sheher kaun sa ghumna chahiye. Jai Hind!","Subscribe karo"))
    parts=[]
    for i,(title,text,sub) in enumerate(scenes):
        raw="work/raw"+str(i)+".jpg"
        query=title if i>0 and i<=len(places) else name
        ok=fetch_image(query,raw)
        if not ok and i>0:
            ok=fetch_image(name,raw)
        frame="work/frame"+str(i)+".jpg"
        make_frame(raw if ok else None,title,sub,frame)
        audio="work/audio"+str(i)+".mp3"
        arun(tts(text,audio))
        part="work/part"+str(i)+".mp4"
        segment(frame,audio,part)
        http://parts.append(part)
        print("scene done",i,title)
    open("work/list.txt","w").write("\n".join("file '"+abspath(p)+"'" for p in parts))
    video="output/"+name.replace(" ","_")+".mp4"
    srun(["ffmpeg","-y","-f","concat","-safe","0","-i","work/list.txt","-c","copy",video],check=True)
    thumb="output/thumbnail.jpg"
    make_frame("work/raw1.jpg" if exists("work/raw1.jpg") else None,name.upper(),state+" | Vicky All India Yatra",thumb)
    meta={"title":name+" Yatra | "+state+" ki sabse khaas jagahen | Vicky All India Yatra","description":"Vicky All India Yatra mein aaj hum ghum rahe hain "+name+", "+state+". Jagahen: "+", ".join(places)+". Khana: "+foods+". Roz ek naya sheher, poora Bharat ek yatra mein.","tags":[name,state,"all india yatra","travel india","vicky all india yatra",name+" tour",name+" vlog"],"video":video,"thumbnail":thumb,"city":name,"index":idx}
    jdump(meta,open("output/meta.json","w"),ensure_ascii=False,indent=2)
    jdump({"index":idx+1},open("progress.json","w"))
    print("DONE",video)

if *name*=="*main*":
    main()
