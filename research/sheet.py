import sys,os
from PIL import Image,ImageDraw
def sheet(ids,out,cols=8,cw=240,ch=180):
    rows=-(-len(ids)//cols); S=Image.new("RGB",(cols*cw,rows*ch)); D=ImageDraw.Draw(S)
    for i,k in enumerate(ids):
        p=f"research/img/{k}.jpg"; x,y=i%cols*cw,i//cols*ch
        if os.path.exists(p):
            im=Image.open(p).convert("RGB"); im.thumbnail((cw-2,ch-2)); S.paste(im,(x,y))
        D.rectangle((x,y,x+32,y+12),fill=0); D.text((x+2,y),k,fill=(255,255,0))
    S.save(out,quality=80)
if __name__=="__main__":
    a=sys.argv; have=[l[:4] for l in open("research/titles.txt")]
    ids=[k for k in have if a[1]<=k<=a[2]]; n=int(a[4]) if len(a)>4 else 48
    for j in range(0,len(ids),n): sheet(ids[j:j+n],f"{a[3]}_{ids[j]}.jpg"); print(f"{a[3]}_{ids[j]}.jpg")
