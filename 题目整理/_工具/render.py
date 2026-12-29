import sys, os
import pymupdf

def main():
    # usage: render.py <pdf> <startPdfPage1based> <endPdfPage1based> <outdir> <dpi> <prefix>
    pdf, start, end, outdir, dpi, prefix = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), sys.argv[6]
    doc = pymupdf.open(pdf)
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for pno in range(start, end + 1):
        if pno < 1 or pno > doc.page_count:
            continue
        page = doc[pno - 1]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi / 72.0, dpi / 72.0), alpha=False)
        out = os.path.join(outdir, f"{prefix}_{pno:04d}.png")
        pix.save(out)
        n += 1
    print(f"OK rendered={n} start={start} end={end} dpi={dpi} outdir={outdir}")

main()
