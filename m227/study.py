from PIL import Image
import random,io,os,csv,re,subprocess,zlib,statistics
from pathlib import Path
from collections import Counter
font={}
for glyph in Path('spleen-5x8.bdf').read_text().split('STARTCHAR ')[1:]:
 char=chr(int(re.search(r'ENCODING (\d+)',glyph)[1]))
 bits=bytes.fromhex(glyph.split('BITMAP\n')[1].split('ENDCHAR')[0])
 if 32<=ord(char)<127:font[char]=Image.frombytes('1',(5,8),bytes(255-v for v in bits))
def render(lines,gap):
 img=Image.new('1',(5*max(map(len,lines))+16,len(lines)*(8+gap)-gap+16),1)
 for j,line in enumerate(lines):
  for i,c in enumerate(line):img.paste(font[c],(8+i*5,8+j*(8+gap)))
 return img
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def read(im,scale):
 if scale!=1:im=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
 s=subprocess.run(['tesseract','stdin','stdout','-l','eng','--psm','6','--dpi','300'],input=png(im),env=dict(os.environ,OMP_THREAD_LIMIT='1'),capture_output=True,check=True)
 return [x.strip() for x in s.stdout.decode().splitlines() if x.strip()]
def pages():
 words='amber silver green black blue yellow white orange golden quiet paper stone sun star tree house road moon field river train lamp water light turn book carry'.split()
 for seed in range(6):
  rng=random.Random(21500+seed)
  yield seed,'hex',[''.join(rng.choices('0123456789abcdef',k=12)) for _ in range(24)]
  yield seed,'words',[' '.join(rng.sample(words,5)) for _ in range(24)]
if __name__=='__main__':
 with open('raw.csv','w') as f:
  o=csv.writer(f);o.writerow('seed data gap scale n exact detected matched_words bytes png compressed source ocr'.split())
  for seed,kind,lines in pages():
   raw='\n'.join(lines).encode()
   for gap in [0,1,2,3,4]:
    img=render(lines,gap)
    if seed==0 and gap in (0,2):img.save(f'{kind}-{gap}.png')
    for scale in [1,4]:
     decoded=read(img,scale)
     exact=sum((Counter(lines)&Counter(decoded)).values())
     words=sum((Counter(' '.join(lines).split())&Counter(' '.join(decoded).split())).values())
     o.writerow([seed,kind,gap,scale,len(lines),exact,len(decoded),words,len(raw),len(png(img)),len(zlib.compress(raw,9)),'\n'.join(lines),'\n'.join(decoded)])
    f.flush()
