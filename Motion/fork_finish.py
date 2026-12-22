from compose import work, root, Image, sky, label
import os,json,subprocess
out=work/'slow'
rows=json.loads((out/'rows.json').read_text())
command=[os.environ['FFMPEG'],'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','fast','-threads','6','-colorspace','bt709','-movflags','+faststart',str(root/'Fork_Slow.mp4')]
p=subprocess.Popen(command,stdin=subprocess.PIPE)
for i,row in enumerate(rows,146):
    image=sky.copy()
    with Image.open(out/f'f{i:04}.png') as cut:
        image.paste(cut,(0,0),cut)
    label(image,row)
    p.stdin.write(image.tobytes())
p.stdin.close()
assert p.wait()==0
