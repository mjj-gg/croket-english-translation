from PIL import Image
def strip(ims,path,scale=2):
    W=Image.new('RGB',(245*len(ims),160))
    for i,im in enumerate(ims): W.paste(im,(i*245,0))
    W.resize((W.width*scale,160*scale),Image.NEAREST).save(path)
