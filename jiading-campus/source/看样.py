from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,subprocess,os,sys
os.chdir(Path(__file__).resolve().parents[1]/'.work')
w=int(sys.argv[1]);h=w*9//16
frames=list(map(int,sys.argv[2:])) or list(np.loadtxt('keys.txt',dtype=int))
Path('list').write_text(' '.join(map(str,frames)))
p=subprocess.Popen(['./render',str(w),'4','1','0','1920','1','list'],stdout=subprocess.PIPE)
tiles=Image.new('RGB',(3*496,6*279))
for i,j in enumerate(frames):
    im=Image.frombytes('RGBA',(w,h),p.stdout.read(4*w*h)).convert('RGB')
    im.save('f%04d.png'%j)
    im=im.resize((496,279),Image.Resampling.LANCZOS)
    ImageDraw.Draw(im).text((4,4),str(j),'white',stroke_width=1,stroke_fill='black')
    tiles.paste(im,(496*(i%3),279*(i//3%6)))
    if i%18==17 or i==len(frames)-1:
        tiles.save('sample%d.jpg'%(i//18),quality=93)
        tiles=Image.new('RGB',(3*496,6*279))
assert p.wait()==0
