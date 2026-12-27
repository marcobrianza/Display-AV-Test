"""Decode the test library, verify streams and compare frame 615 with the RGB reference."""
from pathlib import Path
import subprocess as sp
import json
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]

def ff(*args):
    return sp.check_output(['ffmpeg','-v','error','-xerror',*args])

def verify(path):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    v,a=info['streams']
    w,h=v['width'],v['height']
    size=f'{w}x{h}'
    assert '_'+size+'_' in path.name
    assert (v['codec_name'],v['profile'],v['pix_fmt'])==('hevc','Main','yuv420p')
    assert v.get('sample_aspect_ratio','1:1')=='1:1'
    assert v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==1440
    assert float(v['duration'])==float(a['duration'])==24
    assert (a['codec_name'],int(a['sample_rate']),a['channels'])==('aac',48000,2)
    ref=root/'references'/(size+'.png')
    assert Image.open(ref).size==(w,h)
    # Select only the comparison frame for output, decoding the entire stream.
    frame=ff('-i',path,'-vf','select=eq(n\\,615),format=yuv420p','-an','-fps_mode','passthrough','-f','rawvideo','-')
    expected=ff('-i',ref,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-f','rawvideo','-')
    assert len(frame)==len(expected)==w*h*3//2
    delta=np.abs(np.frombuffer(frame,'u1',w*h).astype(float)-np.frombuffer(expected,'u1',w*h))
    assert delta.mean()<2
    samples=np.frombuffer(ff('-i',path,'-vn','-f','f32le','-'),'<f4').reshape(24,48000,2)
    for i,t in enumerate(samples):
        for ch,on in enumerate(((1,0),(0,1),(1,1),(0,0))[i%4]):
            signal=t[2000:-2000,ch]
            if on:
                assert np.argmax(abs(np.fft.rfft(signal,48000)))==200<<(i//4)
                assert .06<abs(signal).max()<.11
            else:
                assert abs(signal).max()<.0001
    print(size,'OK',v.get('sample_aspect_ratio','implicit square'),round(delta.mean(),3),flush=True)

if __name__=='__main__':
    files=sorted((root/'videos').glob('*.mp4'))
    assert files, 'No clips found'
    for path in files:
        verify(path)
