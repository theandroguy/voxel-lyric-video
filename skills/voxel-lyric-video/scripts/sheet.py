import sys; from PIL import Image
fs=sys.argv[2:]; ims=[Image.open(f).convert('RGB') for f in fs]; h=620; ims=[i.resize((i.width*h//i.height,h)) for i in ims]
n=6; w=ims[0].width; s=Image.new('RGB',(w*min(n,len(ims)),h*((len(ims)+n-1)//n)))
for k,i in enumerate(ims): s.paste(i,(k%n*w,k//n*h))
s.save(sys.argv[1])
