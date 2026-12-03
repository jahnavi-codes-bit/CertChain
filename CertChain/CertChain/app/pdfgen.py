"""Minimal PDF certificate generator (standard library only, no installs)."""

# Helvetica character widths for ASCII 32..126 (per 1000 units)
W = ([278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278] + [556]*10 +
     [278,278,584,584,584,556,1015] +
     [667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611] +
     [278,278,278,469,556,333] +
     [556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500] +
     [334,260,334,584])


def _clean(s):
    return str(s).encode("latin-1", "replace").decode("latin-1")


def _esc(s):
    return _clean(s).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _width(s, size, bold=False):
    total = sum(W[ord(c) - 32] if 32 <= ord(c) <= 126 else 556 for c in _clean(s))
    return total * size / 1000 * (1.07 if bold else 1)


def certificate_pdf(block):
    c = block["certificate"]
    PW, PH = 842, 595
    ops = []

    def text(s, y, size, bold=False, color=(0, 0, 0), x=None):
        s = _clean(s)
        if x is None:
            x = (PW - _width(s, size, bold)) / 2
        ops.append(f"BT /{'F2' if bold else 'F1'} {size} Tf {color[0]} {color[1]} {color[2]} rg "
                   f"{x:.1f} {y} Td ({_esc(s)}) Tj ET")

    def rect(x, y, w, h, lw, color):
        ops.append(f"{color[0]} {color[1]} {color[2]} RG {lw} w {x} {y} {w} {h} re S")

    def line(x1, y, x2, lw=0.8, color=(0.5, 0.5, 0.5)):
        ops.append(f"{color[0]} {color[1]} {color[2]} RG {lw} w {x1} {y} m {x2} {y} l S")

    navy, green, grey = (0.08, 0.16, 0.29), (0.09, 0.5, 0.24), (0.4, 0.43, 0.5)
    ops.append("1 0.99 0.96 rg 0 0 842 595 re f")                      # paper colour
    rect(24, 24, PW - 48, PH - 48, 7, navy)
    rect(38, 38, PW - 76, PH - 76, 1.2, navy)

    text(c["issuer"].upper(), 505, 15, True, navy)
    text("CERTIFICATE OF ACHIEVEMENT", 462, 32, True, navy)
    line(250, 448, 592, 1.5, navy)
    text("This is to certify that", 415, 14, False, grey)
    name = c["name"]
    text(name, 372, 34, True)
    nw = _width(name, 34, True)
    line((PW - nw) / 2 - 20, 362, (PW + nw) / 2 + 20)
    text(f"(Roll No: {c['roll_no']})  has successfully completed", 332, 15)
    text(c["course"], 298, 23, True, navy)
    text(f"Grade: {c['grade']}      Year: {c['year']}      Issued on: {c['issued_on']}", 262, 14)
    text(f"VERIFIED ON BLOCKCHAIN  -  BLOCK #{block['index']}", 222, 14, True, green)
    line(80, 196, PW - 80, 0.6, (0.8, 0.8, 0.8))
    text(f"Certificate ID: {c['certificate_id']}", 175, 10, True, (0.2, 0.2, 0.2))
    text(f"Block Hash: {block['hash']}", 158, 8.5, False, grey)
    text(f"Issuer Signature: {c['signature']}", 144, 8.5, False, grey)
    text("Verify this certificate using its ID in the CertChain system. Any alteration breaks the hash and signature.",
         118, 9, False, grey)

    stream = "\n".join(ops).encode("latin-1")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    return bytes(out)
