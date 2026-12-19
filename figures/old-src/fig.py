import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
H=os.path.expanduser("~/Desktop/מחקרים עם יוסי/3d reasrch example/twist-bench")
P="/private/tmp/claude-501/s/008616542456/scratchpad/paper/figs"
def font(sz,bold=False):
    for f in (["/System/Library/Fonts/Supplemental/Arial Bold.ttf"] if bold else [])+["/System/Library/Fonts/Supplemental/Arial.ttf","/System/Library/Fonts/Helvetica.ttc"]:
        try: return ImageFont.truetype(f,sz)
        except Exception: pass
    return ImageFont.load_default()
def frame(src,t,crop,w):
    out=f"{P}/tmp/f.png"
    vf=(f"crop={crop}," if crop else "")+f"scale={w}:-2"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.3f}","-i",f"{H}/{src}","-vf",vf,"-frames:v","1",out],check=True)
    return Image.open(out).convert("RGB")
def lin(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
def build(name,rows,w=250,labw=250,pad=6):
    # rows: (label, sublabel, colour, src, times, crop)
    imgs=[[frame(r[3],t,r[5],w) for t in r[4]] for r in rows]
    n=max(len(x) for x in imgs); h=imgs[0][0].height
    W=labw+n*(w+pad)+pad; Ht=len(rows)*(h+pad)+pad
    im=Image.new("RGB",(W,Ht),"white"); d=ImageDraw.Draw(im)
    fb=font(19,True); fs=font(15)
    for i,r in enumerate(rows):
        y=pad+i*(h+pad)
        d.rectangle([pad,y,labw-pad,y+h-1],fill=r[2])
        ty=y+10
        for line in r[0].split("\n"):
            d.text((pad+10,ty),line,font=fb,fill="white"); ty+=24
        ty+=4
        for line in r[1].split("\n"):
            d.text((pad+10,ty),line,font=fs,fill="white"); ty+=19
        for j,fr in enumerate(imgs[i]):
            im.paste(fr.resize((w,h)),(labw+j*(w+pad),y))
    im.save(f"{P}/{name}.jpg",quality=86); print(name,im.size,os.path.getsize(f"{P}/{name}.jpg")//1024,"KB")
G="#2e7d32"; R="#c62828"; A="#b26a00"; K="#37474f"
LC="iw*0.42:ih*0.72:iw*0.30:ih*0.14"
which=sys.argv[1:]
if "loop" in which:
    T=lin(1.9,3.3,6)
    build("fig1_loop",[
     ("Simulation","the reference:\nthe ball leaves the rail\nand falls inside the loop",K,"videos/loop-the-loop_low.mp4",T,LC),
     ("Kling 4.0","with reference, round 1\nfollows the reference",G,"generated/loop-the-loop_low/A_1.mp4",T,LC),
     ("Seedance 2.5 Flash","with reference, round 1\nball stays on the rail\nand completes the loop",R,"generated/loop-the-loop_low/A_seedance.mp4",T,LC),
     ("Omni 1.2 Flash","with reference, round 2\nball stays on the rail\nand completes the loop",R,"generated/loop-the-loop_low/A_omni_r2.mp4",T,LC)],w=215,labw=235)
if "drop" in which:
    build("fig2_drop",[
     ("Simulation","both balls stay level\nand land together",K,"videos/drop-vs-shoot.mp4",lin(0.6,2.6,6),None),
     ("Seedance, text only","round 1: the shot ball\nflies level and never falls",R,"generated/drop-vs-shoot/B_seedance.mp4",lin(0.6,4.0,6),None),
     ("Omni, text only","round 1: the dropped\nball lands first",R,"generated/drop-vs-shoot/B_omniflow.mp4",lin(0.6,4.0,6),None),
     ("Kling, text only","round 2: land together,\nbut the shot ball has\nalmost no sideways speed",A,"generated/drop-vs-shoot/B_kling_r2.mp4",lin(1.05,2.3,6),None)],w=215,labw=235)
if "cart" in which:
    build("fig3_cart",[
     ("Simulation","ball swings back while\nspeeding up, forward\nwhile braking",K,"videos/cart-mass.mp4",lin(0.3,4.6,6),None),
     ("Kling, text only","round 2: correct\nand clean",G,"generated/cart-mass/B_kling_r2.mp4",lin(0.3,4.6,6),None),
     ("Seedance, text only","round 3: right swing,\nbut two balls on\none string",A,"generated/cart-mass/B_seedance_r3.mp4",lin(0.3,4.6,6),None),
     ("Omni, text only","round 2: right swing,\nbut the rod stays behind\nand the box rolls back",A,"generated/cart-mass/B_omni_r2.mp4",lin(0.3,4.6,6),None)],w=215,labw=235)
if "setup" in which:
    build("fig4_setup",[
     ("Slinky, text only","Kling r1 | Seedance r1 |\nSeedance r2 | Omni r2\nfirst frame of each clip",R,"generated/slinky-drop/B_1.mp4",[0.2],None)],w=330,labw=10)
