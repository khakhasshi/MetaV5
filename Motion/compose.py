"""Finish the native Blender frames, using the recorded measurements and contact projections."""
from pathlib import Path
import os,sys,json,math,subprocess,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
root=Path(__file__).resolve().parent;work=root/'.work';frames=work/'frames'
telemetry=json.loads((root/'motion.json').read_text())
W,H=1920,1080
Y,X=np.mgrid[:H,:W].astype('f')
falloff=np.clip(((X-937)/1430)**2+((Y-435)/1160)**2,0,1)
glow=np.exp(-((Y-900)/192)**2)
noise=np.random.default_rng(77).normal(0,.43,(H,W)).astype('f')
sky=np.stack([248-40*falloff-4*glow,248-35*falloff-3*glow,247-29*falloff-2*glow],axis=2)
sky=Image.fromarray(np.uint8(np.clip(sky+noise[:,:,None],0,255)))
cuts=[1,73,139,211,313,391]
def smooth(t):
    t=min(1.,max(0.,t));return t*t*(3-2*t)
def shadows(bg,row):
    if row['cut'] not in (0,4):return
    for x,y,x1,y1 in row['contacts']:
        x0=max(0,int(x-600));x2=min(W,int(x+600));y0=max(0,int(y-141));y2=min(H,int(y+141))
        u=X[y0:y2,x0:x2]-x;v=Y[y0:y2,x0:x2]-y-u*(y1-y)/(x1-x)
        ca=math.cos(math.radians(row['yaw']));sa=math.sin(math.radians(row['elev']))
        alpha=0
        for length,r,weight in [(286,30,.15),(138,12,.21),(63,5,.51),(31,3,.42)]:
            alpha+=weight*np.exp(-((u/(length*ca))**2+(v/(r*(.60+3.8*sa)))**2))
        bg.paste((13,19,26),(x0,y0,x2,y2),Image.fromarray(np.uint8(np.clip(alpha*255,0,239))))
@lru_cache(None)
def font(style,size):
    files={'bold':'Supplemental/Arial Bold.ttf','italic':'Supplemental/Arial Bold Italic.ttf','heavy':'Supplemental/Arial Black.ttf','num':'Supplemental/DIN Alternate Bold.ttf','cn':'Hiragino Sans GB.ttc'}
    override=os.environ.get('BIKE_HUD_FONT')
    if override:
        return ImageFont.truetype(override,size*2)
    return ImageFont.truetype('/System/Library/Fonts/'+files[style],size*2,index=1 if style=='cn' else 0)
def label(bg,row):
    cut=row['cut'];f=row['frame'];age=f-cuts[cut];remaining=cuts[cut+1]-f
    if cut==4:return
    opacity=smooth((age+1)/8)*smooth(remaining/8)
    if cut==0:opacity=smooth((age+1)/14)*smooth(remaining/14)
    if opacity==0:return
    width,height,x0,y0=[(432,168,94,88),(384,181,1464,66),(359,141,1489,864),(408,195,68,817)][cut]
    overlay=Image.new('RGBA',(width*2,height*2));d=ImageDraw.Draw(overlay)
    def rect(x,y,w,h,col,r=0):d.rounded_rectangle([x*2,y*2,(x+w)*2,(y+h)*2],radius=r*2,fill=col)
    def text(x,y,s,face,size,col,anchor='lm'):d.text((x*2,y*2),s,font=font(face,size),anchor=anchor,fill=col)
    gold='#ffba59';mint='#69e0d0';white='#f7faf9';grey='#b9c8c9';ink='#16212b'
    if cut==0:
        rect(2,7,45,5,'#ed561a')
        text(1,45,'COMMENCAL','italic',34,ink)
        text(0,98,'META V5','heavy',39,ink)
    else:
        rect(0,0,width,height,(15,25,33,234),16)
        text(25,34,['','前叉行程','链条传动','后悬挂行程'][cut],'cn',25,white)
        text(width-25,35,['','FOX 36','EAGLE','VCS'][cut],'bold',19,grey,'rm')
        if cut==1:
            rect(26,67,332,6,'#50606b',3)
            length=332*row['front']/160
            if length>0:rect(26,67,length,6,gold,3)
            text(25,112,'%03d'%round(row['front']),'num',47,gold)
            text(111,116,'/ 160 mm','num',23,white)
            text(26,151,'转向角','cn',18,grey)
            text(356,151,'%+.1f°'%row['steer'],'num',24,white,'rm')
        if cut==2:
            rect(26,61,width-52,2,'#505964')
            text(25,99,'32T  ×  28T','num',36,mint)
            text(width-25,100,'124 节','cn',22,white,'rm')
        if cut==3:
            for k,(key,full,desc,color) in enumerate([('rear',150,'后轮',mint),('shock',55,'后胆',gold)]):
                y=80+62*k
                text(26,y,desc,'cn',21,white);text(width-26,y,('%5.1f'%row[key])+' mm','num',28,color,'rm')
                rect(26,y+22,width-52,6,'#465966',3)
                length=(width-52)*min(row[key]/full,1.)
                if length>0:rect(26,y+22,length,6,color,3)
    overlay=overlay.resize((width,height),Image.Resampling.LANCZOS)
    if opacity<1:overlay.putalpha(overlay.getchannel('A').point(lambda v:round(v*opacity)))
    bg.paste(overlay,(x0,y0+round(11*(1-opacity))),overlay)
def frame(n):
    row=telemetry[n-1]
    assert row['frame']==n
    with Image.open(frames/('f%04d.png'%n)) as bike:
        assert bike.size==(W,H) and bike.mode=='RGBA'
        bg=sky.copy();shadows(bg,row);bg.paste(bike,(0,0),bike)
    label(bg,row)
    return bg
if __name__=='__main__':
    if 'proof' in sys.argv:
        proof=Image.new('RGB',(1536,1152))
        for i,f in enumerate([22,69,83,100,125,152,186,222,258,303,340,390]):
            if not (frames/('f%04d.png'%f)).is_file():continue
            im=frame(f);im.thumbnail((512,288),Image.Resampling.LANCZOS);proof.paste(im,((i%3)*512,i//3*288))
        proof.save(work/'outline.png')
    else:
        cmd=[os.environ.get('FFMPEG','ffmpeg'),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','fast','-threads','6','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=COMMENCAL META V5 | Suspension in motion',str(root/'MetaV5.mp4')]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(1,391):
            img=frame(i)
            if i==30:img.save(root/'Cover.png')
            p.stdin.write(img.tobytes())
            if i%30==0:print('Encoded',i,flush=True)
        p.stdin.close()
        assert p.wait()==0
