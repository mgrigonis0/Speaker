"""VocalSet male /a/: harmonic band levels (re strongest harmonic) in each file's loudest vs quietest quarter of frames. S2p."""
import sys, glob, numpy as np, parselmouth, subprocess
BANDS=[(2000,3000),(3000,4000),(4000,5200),(5200,6600),(6600,9000),(9000,11000),(11000,13000),(13000,16000)]
def load(f):
    raw=subprocess.run(['ffmpeg','-v','quiet','-i',f,'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).astype(float),44100
def frames(y,fs):
    p=parselmouth.Sound(y,fs).to_pitch(time_step=0.05,pitch_floor=60,pitch_ceiling=500); f0=p.selected_array['frequency']; t=p.xs()
    rows=[]; N=1<<14
    for tt,ff in zip(t,f0):
        if not (100<ff<250): continue
        i=int(tt*fs); seg=y[i-2048:i+2048]
        if len(seg)<4096: continue
        lev=10*np.log10(np.mean(seg**2)+1e-20)
        Y=20*np.log10(np.abs(np.fft.rfft(seg*np.hanning(4096),N))+1e-12); fr=np.fft.rfftfreq(N,1/fs)
        ks=np.arange(1,int(16000/ff)); pk=np.array([Y[(fr>k*ff-ff*0.15)&(fr<k*ff+ff*0.15)].max() for k in ks]); top=pk.max()
        rows.append([lev]+[pk[(ks*ff>=a)&(ks*ff<b)].max()-top if ((ks*ff>=a)&(ks*ff<b)).any() else np.nan for a,b in BANDS])
    return np.array(rows)
loud=[]; quiet=[]
for f in sorted(glob.glob('refs/vocalset/male*/*/straight/*_a.wav')):
    y,fs=load(f); r=frames(y,fs)
    if len(r)<8: continue
    q1,q3=np.percentile(r[:,0],[25,75]); loud.append(np.nanmedian(r[r[:,0]>=q3,1:],0)); quiet.append(np.nanmedian(r[r[:,0]<=q1,1:],0))
    print(f.split('/')[-1], 'level spread (q75-q25) dB', round(q3-q1,1))
L=np.nanmedian(loud,0); Q=np.nanmedian(quiet,0)
print('band       quietest-quarter  loudest-quarter  difference')
for b,l,q in zip(BANDS,L,Q): print(f'{b[0]:5d}-{b[1]:5d}   {q:7.1f}        {l:7.1f}        {l-q:+5.1f}')
