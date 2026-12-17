import fitz, sys, os, glob
files=sorted(glob.glob(sys.argv[1]+"/*.jpg"))
cols=6; tw=260; th=200
rows=(len(files)+cols-1)//cols
doc=fitz.open(); page=doc.new_page(width=cols*tw, height=rows*(th+18))
for k,f in enumerate(files):
    r,c=divmod(k,cols)
    rect=fitz.Rect(c*tw+4, r*(th+18)+4, c*tw+tw-4, r*(th+18)+th)
    page.insert_image(rect, filename=f, keep_proportion=True)
    page.insert_text((c*tw+4, r*(th+18)+th+12), os.path.basename(f)[:28], fontsize=9)
page.get_pixmap(dpi=72).save(sys.argv[2])
