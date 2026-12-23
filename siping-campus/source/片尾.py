from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
p=Path('/System/Library/Fonts/Supplemental')
w,h=3840,2160
im=Image.new('RGBA',(w,h),(8,19,26,114))
d=ImageDraw.Draw(im)
def line(text,face,index,size,track,y,alpha=255):
    font=ImageFont.truetype(p/face,size,index=index)
    width=sum(font.getlength(a) for a in text)+track*(len(text)-1)
    x=(w-width)*.5
    for a in text:
        d.text((x,y),a,font=font,anchor='lm',fill=(255,251,238,alpha))
        x+=font.getlength(a)+track
line('同济春信','Songti.ttc',6,212,62,996)
line('SPRING AT TONGJI','Baskerville.ttc',4,50,15,1231,252)
font=ImageFont.truetype(p/'Baskerville.ttc',38)
d.text((98,h-68),'© OpenStreetMap contributors',font=font,fill=(255,251,238,210),anchor='ls')
im.save(Path(__file__).resolve().parents[1]/'.work/title.png')
