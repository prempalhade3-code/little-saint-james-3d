import numpy as np,wave,sys
f=wave.open(sys.argv[1]);b=np.frombuffer(f.readframes(f.getnframes()),np.uint8).reshape(-1,3);x=((b[:,0].astype(np.int32)<<8|b[:,1].astype(np.int32)<<16|b[:,2].astype(np.int32)<<24)>>8).reshape(-1,2)/8388608
F=np.fft.rfft(x.mean(1));fr=np.fft.rfftfreq(len(x),1/48000);E=[(0,60),(60,150),(150,400),(400,1200),(1200,4000),(4000,16000)]
S=[(0,5),(5,12.5),(12.5,25),(25,30),(30,47.5),(47.5,55),(55,60),(60,65),(65,67.5)];print('sect      '+''.join(f'{a}-{b}'.rjust(12) for a,b in E)+'   width')
Y=[np.fft.irfft(F*((fr>=a)&(fr<b)),len(x)) for a,b in E]
for s,e in S:i,j=int(s*48000),int(e*48000);print(f'{s:4}-{e:<5}'+''.join(f'{20*np.log10(y[i:j].std()+1e-9):12.1f}' for y in Y)+f'   {(x[i:j,0]-x[i:j,1]).std()/(x[i:j].sum(1).std()+1e-9):.2f}')
