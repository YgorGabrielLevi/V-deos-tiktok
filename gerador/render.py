import sys, subprocess, os
from scenes import *
i = int(sys.argv[1])
t0 = SC[i]; t1 = SC[i+1] if i+1 < len(SC) else DUR + 0.6
n = round(t1*FPS) - round(t0*FPS)
tmp = f'parts/tmp_{i:02d}.mp4'; out = f'parts/s{i:02d}.mp4'
p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',tmp], stdin=subprocess.PIPE)
f0 = round(t0*FPS)
for k in range(n):
    p.stdin.write(frame(i, (f0+k)/FPS).tobytes())
p.stdin.close()
if p.wait() == 0: os.rename(tmp, out)
