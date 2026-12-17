import fitz, sys
doc = fitz.open(sys.argv[1])
print("pages", doc.page_count)
out = open(sys.argv[2], "w")
for i, p in enumerate(doc):
    out.write(f"\n===== PAGE {i+1} =====\n")
    out.write(p.get_text())
    imgs = p.get_images(full=True)
    out.write(f"[images: {len(imgs)}]\n")
