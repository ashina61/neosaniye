from daily.lib.kokoro_tts import _engine
import numpy as np,wave
wav=wave.open('audio/en.wav','wb')
wav.setparams((1,2,24000,0,'NONE','NONE'))
for line in open('audio/lines.txt'):
 a,r=_engine().create(line.strip(),voice="am_michael",speed=1.06,lang="en-us")
 print(round(wav.tell()/r,3),round(len(a)/r,3),flush=True)
 wav.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
 wav.writeframes(bytes(4800))
wav.close()
