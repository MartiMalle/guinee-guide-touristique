import fitz, sys, os
doc = fitz.open(sys.argv[1])
out = sys.argv[2]
seen=set()
for i,p in enumerate(doc):
    for img in p.get_images(full=True):
        x=img[0]
        if x in seen: continue
        seen.add(x)
        try:
            pix=fitz.Pixmap(doc,x)
            if pix.width<500 or pix.height<350: continue
            if pix.n-pix.alpha>=4: pix=fitz.Pixmap(fitz.csRGB,pix)
            if pix.alpha: pix=fitz.Pixmap(pix,0)
            fn=f"{out}/p{i+1:02d}_x{x}_{pix.width}x{pix.height}.jpg"
            pix.save(fn, jpg_quality=85) if hasattr(pix,'save') else None
        except Exception as e:
            print("err",i+1,x,e)
# page renders
for i,p in enumerate(doc):
    p.get_pixmap(dpi=40).save(f"{sys.argv[3]}/page{i+1:02d}.png")
