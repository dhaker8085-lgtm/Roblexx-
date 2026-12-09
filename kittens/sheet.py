import sys,glob
from PIL import Image, ImageDraw
fs=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(f).convert('RGB').resize((324,576)) for f in fs]
cols=min(6,len(ims)); rows=(len(ims)+cols-1)//cols
o=Image.new('RGB',(324*cols,576*rows),'white')
for i,(im,f) in enumerate(zip(ims,fs)):
    d=ImageDraw.Draw(im); n=int(f.split('_')[-1][:4]); d.text((6,6),f"{(n-1)/30:.1f}s",fill=(255,0,0))
    o.paste(im,((i%cols)*324,(i//cols)*576))
o.save(out)
