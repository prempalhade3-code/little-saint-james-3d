"""Flags single frames that change far more than their neighbours: pops, flicker, jumps."""
import subprocess,sys,numpy as np
for f in sys.argv[1:]:
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=480:270:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout;x=np.frombuffer(b,np.uint8).reshape(-1,270,480).astype(np.float32);d=np.abs(np.diff(x,axis=0));m=d.mean((1,2));blk=d[:,:270//30*30].reshape(len(d),9,30,16,30).mean((2,4)).max((1,2))
    k=lambda v:np.array([np.median(v[max(0,i-5):i+6]) for i in range(len(v))]);r=m/(k(m)+.05);rb=blk/(k(blk)+.4);i=np.where((r>1.5)|(rb>1.9))[0]
    print(f"{f.split('/')[-1]:10} frames {len(x):4} mean luma {x.mean():5.1f} motion {m.mean():.2f}  spikes {[(int(j)+1,round(float(r[j]),2),round(float(rb[j]),2)) for j in i][:12]}")
