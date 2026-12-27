"""Measure a private --TF_AUDIOWAV recording against the supplied music and sound bank."""
import json,subprocess,sys,wave
from pathlib import Path
import numpy as np

RATE=4000
def mono(file,sec=None):
    opt=['-t',str(sec)] if sec else []
    return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(file),*opt,'-ac','1','-ar',str(RATE),'-f','f32le','pipe:1']),'<f4')
def measure(run):
    path=Path(run)
    wav=path/'mix.wav'
    source=path/'base/zelda3_database'
    with wave.open(str(wav)) as w:
        duration=w.getnframes()/w.getframerate()
        pcm=np.frombuffer(w.readframes(w.getnframes()),'<i2')
        peak=max(int(pcm.max()),-int(pcm.min()))
        clipped=np.count_nonzero((pcm>=32767)|(pcm<=-32768))
    data=mono(wav)
    size=1<<(len(data)+RATE*4).bit_length()
    fft=np.fft.rfft(data,n=size)
    energy=np.insert(np.cumsum(data*data,dtype=np.float64),0,0)
    def find(file):
        pattern=mono(file,2.8)
        n=len(pattern)
        xx=np.dot(pattern,pattern)
        if xx<1e-6:raise ValueError(file)
        score=np.fft.irfft(fft*np.conj(np.fft.rfft(pattern,n=size)))[:len(data)-n+1]
        scores=score/np.sqrt(xx*np.maximum(.001,energy[n:]-energy[:-n]))
        peak=int(scores.argmax())
        return dict(at_s=round(peak/RATE,3),score=round(float(scores[peak]),4),gain=round(float(score[peak]/xx),4))
    report=dict(duration_s=round(duration,2),peak=peak,clipped=int(clipped),music={},sounds={})
    for file in sorted((source/'music').glob('*.mp3')):report['music'][file.stem]=find(file)
    for key in ['lantern','cristal','miaou','lueur','tap','blade','hit','gem','lever','coffer','cloth']:
        report['sounds'][key]=find(source/'sounds'/f'{key}.wav')
    print(json.dumps(report))
    (path/'mix-metrics.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':measure(sys.argv[1])
