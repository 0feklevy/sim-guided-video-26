import sys; sys.argv=['x']; exec(open('/private/tmp/claude-501/s/008616542456/scratchpad/paper/fig.py').read().split('G="#2e7d32"')[0])
panels=[("Slinky, Kling r1: the bottom coil rests on the floor","generated/slinky-drop/B_1.mp4",0.3),
("Slinky, Seedance r1: the spring is threaded on a rod","generated/slinky-drop/B_seedance.mp4",0.3),
("Cradle, Kling r2: seven balls, none lifted","generated/newtons-cradle_two/B_kling_r2.mp4",0.3),
("Cradle, Omni r1: one ball lifted, not two","generated/newtons-cradle_two/B_omniflow.mp4",0.3),
("Loop, Seedance r2: the start is below the loop top","generated/loop-the-loop_low/B_seedance_r2.mp4",0.3),
("Drop vs shoot, Kling r3: the 'dropped' ball starts below the table top","generated/drop-vs-shoot/B_kling_r3.mp4",0.3)]
w=515; pad=8; cap=30
fr=[frame(s,t,None,w) for _,s,t in panels]; h=fr[0].height
im=Image.new("RGB",(3*(w+pad)+pad,2*(h+cap+pad)+pad),"white"); d=ImageDraw.Draw(im); f=font(15,True)
for i,(c,_,_) in enumerate(panels):
    x=pad+(i%3)*(w+pad); y=pad+(i//3)*(h+cap+pad)
    im.paste(fr[i].resize((w,h)),(x,y)); d.text((x+2,y+h+6),c,font=f,fill="#222")
im.save(f"{P}/fig4_setup.jpg",quality=86); print(im.size)
