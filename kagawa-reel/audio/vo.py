import numpy as np, soundfile as sf, json, sys
from kokoro_onnx import Kokoro
k=Kokoro('kokoro.onnx','voices.bin')
tk=k.tokenizer
def ph(s): return tk.phonemize(s,'en-us')
# Japanese names given explicitly so they are not read with English guesses
N={'TAKAMATSU':'tˌɑkɑmˈɑtsu','SETO':'sˈɛtoʊ','NAOSHIMA':'nˌɑoʊʃˈimə','TESHIMA':'tˈɛʃimə','SHODOSHIMA':'ʃˌoʊdoʊʃˈimə','RITSURIN':'ɹˈitsuɹin','KAGAWA':'kɑɡˈɑwə'}
L=[('sea',"In Japan, there is a sea as still as a lake.",.88),
('seto',"The {SETO} Inland Sea.",.84),
('ferry',"Take the ferry from {TAKAMATSU},",.9),
('isl',"and seven hundred islands open up around you.",.9),
('names',"{NAOSHIMA}. {TESHIMA}. {SHODOSHIMA}.",.84),
('shore',"Here, art stands on the shore,",.86),
('house',"and waits inside old houses.",.86),
('grow',"Back in {TAKAMATSU}, one masterpiece is still growing.",.9),
('rits',"{RITSURIN} Garden.",.84),
('pine',"Its pines, shaped by hand for over three hundred years.",.88),
('tea',"Stay for tea.",.84),
('kag',"{KAGAWA}, Japan.",.82),
('tag',"Where art comes ashore.",.82)]
import re
voice=sys.argv[1] if len(sys.argv)>1 else 'af_heart'
out={}
for key,txt,sp in L:
    p=''
    for part in re.split(r'(\{[A-Z]+\})',txt):
        if not part: continue
        if part[0]=='{': p+=N[part[1:-1]]
        else:
            lead=' ' if part[0]==' ' else ''
            trail=' ' if part[-1]==' ' else ''
            p+= lead+(ph(part.strip()) if re.search('[A-Za-z]',part) else part.strip())+trail
    a,sr=k.create(p,voice=voice,speed=sp,is_phonemes=True)
    e=np.abs(a); idx=np.where(e>0.008)[0]; a=a[max(0,idx[0]-600):idx[-1]+2400]
    sf.write(f'vo/vo_{key}.wav',a,sr); out[key]=round(len(a)/sr,2); print(key,out[key],p)
json.dump(out,open('vo.json','w')); print(sum(out.values()))
