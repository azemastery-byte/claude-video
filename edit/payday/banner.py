"""banner.py out.png "TAG" "LINE 1" "LINE 2" [PH]  -> 1080x1920 RGBA overlay, navy headline panel (design 1)"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sys
out, TAG, L1, L2 = sys.argv[1:5]; PH = int(sys.argv[5]) if len(sys.argv) > 5 else 615
F='/home/user/media/fonts/'; XB=lambda s: ImageFont.truetype(F+'Poppins-ExtraBold.ttf', s); B=lambda s: ImageFont.truetype(F+'Poppins-Bold.ttf', s)
W,H=1080,1920; NAVY=(18,30,110); NAVY2=(33,62,168); YEL=(255,225,0); WHITE=(255,255,255)
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(PH):
    t=y/PH; d.line([(0,y),(W,y)],fill=tuple(int(NAVY[i]*(1-t)+NAVY2[i]*t) for i in range(3))+(255,))
d.rectangle((0,PH-10,W,PH),fill=YEL+(255,))
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rectangle((0,PH,W,PH+40),fill=(0,0,0,110)); sh=sh.filter(ImageFilter.GaussianBlur(14))
img=Image.alpha_composite(sh,ov); d=ImageDraw.Draw(img)
lines=[l for l in (L1,L2) if l]
def fs(t):
    s=150
    while d.textlength(t,font=XB(s))>960: s-=2
    return s
s=min(fs(l) for l in lines)
tagh=88 if TAG else 0
s=min(s,int((PH-50-tagh)/len(lines))-8); f=XB(s)
th=tagh+len(lines)*(s+8)
y=max(56,(PH-th)/2+10) if PH>=480 else max(18,(PH-10-th)/2)
if TAG:
    ft=B(34); w=d.textlength(TAG,font=ft); pw=w+56
    d.rounded_rectangle(((W-pw)/2,y,(W+pw)/2,y+62),radius=31,fill=YEL); d.text(((W-w)/2,y+9),TAG,font=ft,fill=NAVY); y+=88
for l,c in zip(lines,[WHITE,YEL] if len(lines)==2 else [YEL]):
    w=d.textlength(l,font=f); d.text(((W-w)/2,y),l,font=f,fill=c); y+=s+8
img.save(out)
