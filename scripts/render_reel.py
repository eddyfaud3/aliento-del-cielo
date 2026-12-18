#!/usr/bin/env python3
"""Build a vertical illustrated story video using local open-source tools."""
import argparse, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
OUT = Path("output")
SCENES = [
    ("Cuando todo parece perdido", "mateo", "Mateo siente que todo se derrumba."),
    ("Una noche difícil", "mateo", "En medio de la soledad, busca una respuesta."),
    ("Una palabra de esperanza", "elias", "Don Elías se sienta a su lado."),
    ("Dios no te abandona", "elias", "No ver la salida no significa estar abandonado."),
    ("Una mano amiga", "sara", "Sara aparece con una oportunidad para comenzar."),
    ("Sigue adelante con fe", "todos", "Dios también obra por medio de quienes nos ayudan."),
]

def font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= max_width: line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def draw_person(d, x, y, kind):
    skin=(184,126,91)
    shirt,hair,beard={"mateo":((82,111,78),(35,27,24),True),"elias":((112,78,54),(165,164,155),True),"sara":((112,54,74),(45,30,28),False)}[kind]
    d.rounded_rectangle((x-72,y+95,x+72,y+310),radius=18,fill=shirt)
    d.rectangle((x-17,y+68,x+17,y+115),fill=skin)
    d.ellipse((x-58,y,x+58,y+105),fill=skin)
    d.arc((x-62,y-12,x+62,y+70),180,360,fill=hair,width=25)
    if kind=="mateo":
        for dx in [-42,-20,0,20,42]: d.ellipse((x+dx-13,y-10,x+dx+13,y+18),fill=hair)
    elif kind=="elias": d.arc((x-60,y-8,x+60,y+80),180,360,fill=hair,width=18)
    else: d.ellipse((x-70,y-22,x+70,y+120),outline=hair,width=22)
    if beard: d.arc((x-40,y+38,x+40,y+112),0,180,fill=hair,width=13)
    for dx in [-20,20]: d.ellipse((x+dx-4,y+42,x+dx+4,y+50),fill=(30,25,22))

def make_scene(title, character, caption, path):
    img=Image.new("RGB",(W,H)); px=img.load()
    top=(17,27,48); bottom=(66,79,91)
    for yy in range(H):
        t=yy/H; c=tuple(int(top[i]*(1-t)+bottom[i]*t) for i in range(3))
        for xx in range(W): px[xx,yy]=c
    d=ImageDraw.Draw(img,"RGBA")
    d.ellipse((520,135,635,250),fill=(246,224,177,235))
    for xx,yy in [(70,470),(590,530),(160,620),(490,700)]:
        d.rounded_rectangle((xx,yy,xx+65,yy+95),radius=8,fill=(255,194,112,90))
    d.rectangle((0,930,W,H),fill=(23,34,39,255))
    d.rounded_rectangle((150,790,570,825),radius=10,fill=(91,61,43,255))
    d.rectangle((185,815,205,960),fill=(65,46,37,255)); d.rectangle((510,815,530,960),fill=(65,46,37,255))
    if character in ("mateo","todos"): draw_person(d,300,610,"mateo")
    if character in ("elias","todos"): draw_person(d,485,600,"elias")
    if character=="sara": draw_person(d,380,600,"sara")
    d.rounded_rectangle((38,55,682,245),radius=28,fill=(5,12,24,170))
    f=font(43,True); yy=88
    for line in wrap(d,title,f,580)[:2]: d.text((68,yy),line,font=f,fill="white"); yy+=57
    d.rounded_rectangle((38,1010,682,1205),radius=26,fill=(5,12,24,190))
    cf=font(30); yy=1045
    for line in wrap(d,caption,cf,580)[:3]: d.text((68,yy),line,font=cf,fill="white"); yy+=43
    img.save(path,quality=92)

def run(cmd): subprocess.run(cmd,check=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--title",required=True); ap.add_argument("--reference",default="Salmo 34:18")
    ap.add_argument("--narration-file",default="output/narration.txt")
    a=ap.parse_args(); OUT.mkdir(exist_ok=True)
    narration=Path(a.narration_file).read_text(encoding="utf-8").strip()
    if not narration: raise SystemExit("La narración está vacía.")
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1","output/narration.mp3"],text=True).strip())
    segments=[]
    for i,(heading,char,caption) in enumerate(SCENES):
        if i == 0: heading = a.title
        image=OUT/f"scene_{i+1}.png"; make_scene(heading,char,caption,image)
        segment=OUT/f"segment_{i+1}.mp4"; segdur=duration/len(SCENES); frames=max(1,round(segdur*25))
        vf=f"scale=720:1280,zoompan=z='min(zoom+0.0007,1.07)':d={frames}:s=720x1280:fps=25,format=yuv420p"
        run(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate","1","-i",str(image),"-t",str(segdur),"-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-r","25",str(segment)])
        segments.append(segment)
    concat=OUT/"concat.txt"; concat.write_text("".join(f"file '{p.resolve()}'\n" for p in segments),encoding="utf-8")
    silent=OUT/"silent.mp4"
    run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
    final=OUT/"aliento-del-cielo-reel.mp4"
    ref=a.reference.replace("'","")
    vf=f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{ref}':fontcolor=white:fontsize=24:box=1:boxcolor=black@0.55:boxborderw=12:x=(w-text_w)/2:y=h-55"
    run(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-i","output/narration.mp3","-vf",vf,"-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-crf","23","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(final)])
    print(f"VIDEO_READY={final} duration={duration:.1f}s")

if __name__=="__main__": main()
