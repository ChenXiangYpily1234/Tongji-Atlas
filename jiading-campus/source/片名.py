from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent.parent/'.work'
fonts=Path('/System/Library/Fonts/Supplemental')
w,h=3840,2160
im=Image.new('RGBA',(w,h),(8,27,40,142))
draw=ImageDraw.Draw(im)
cream=(255,251,232,255)
def line(s,y,file,index,size,spacing,colour=cream):
    face=ImageFont.truetype(str(fonts/file),size,index=index)
    x=(w-sum(face.getlength(c) for c in s)-spacing*(len(s)-1))*.5
    for c in s:
        draw.text((x,y),c,font=face,anchor='lm',fill=colour)
        x+=face.getlength(c)+spacing
line('嘉园湖风',986,'Songti.ttc',6,225,50)
line('同济大学嘉定校区',1231,'Songti.ttc',0,66,21)
line('TONGJI UNIVERSITY    /    JIADING CAMPUS',1354,'Baskerville.ttc',0,34,10)
font=ImageFont.truetype(str(fonts/'Baskerville.ttc'),40)
draw.text((91,2078),'© OpenStreetMap contributors',fill=cream,font=font,anchor='ls')
im.save(base/'title.png')
