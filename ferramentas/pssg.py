# Leitor/escritor simples de PSSG (big-endian). Lista texturas e exporta PNG.
import struct, sys, os, io
class Node:
    def __init__(s, name, attrs, kids, data):
        s.name, s.attrs, s.kids, s.data = name, attrs, kids, data
def parse(b):
    assert b[:4] == b'PSSG'
    _, na, nn = struct.unpack_from('>III', b, 4); p = 16
    nodes, attrs = {}, {}
    for _ in range(nn):
        nid, l = struct.unpack_from('>II', b, p); p += 8
        name = b[p:p+l].decode(); p += l
        (ac,) = struct.unpack_from('>I', b, p); p += 4
        nodes[nid] = name
        for _ in range(ac):
            aid, l = struct.unpack_from('>II', b, p); p += 8
            attrs[aid] = b[p:p+l].decode(); p += l
    datanodes = {'TEXTUREIMAGEBLOCKDATA','DATABLOCKDATA','INDEXSOURCEDATA','INVERSEBINDMATRIX','TRANSFORM','BOUNDINGBOX','SHADERINPUT','MODIFIERNETWORKINSTANCEUNIQUEMODIFIERINPUT','WEIGHTS','RENDERINTERFACEBOUNDBUFFEREDDATA','SHADERPROGRAMCODEBLOCK','KEYS','FONTDATA'}
    def node(p):
        nid, size = struct.unpack_from('>II', b, p); end = p + 8 + size
        (asz,) = struct.unpack_from('>I', b, p+8); q = p + 12; aend = q + asz
        at = {}
        while q < aend:
            aid, l = struct.unpack_from('>II', b, q); at[attrs[aid]] = b[q+8:q+8+l]; q += 8 + l
        name = nodes[nid]; kids = []; data = None
        if name in datanodes:
            data = b[aend:end]
        else:
            q = aend
            while q < end:
                k, q = node(q); kids.append(k)
        return Node(name, at, kids, data), end
    root, _ = node(p)
    return root, nodes, attrs, b[:p]
def walk(n, f):
    f(n)
    for k in n.kids: walk(k, f)
def sval(v):
    if len(v) >= 4:
        l = struct.unpack_from('>I', v, 0)[0]
        if l == len(v) - 4: return v[4:].decode('latin-1')
    if len(v) == 4: return struct.unpack('>I', v)[0]
    return v
def textures(root):
    out = []
    def f(n):
        if n.name == 'TEXTURE': out.append(n)
    walk(root, f); return out
def info(t):
    return {k: sval(v) for k, v in t.attrs.items()}
def to_image(t):
    from PIL import Image
    a = info(t); w, h, fmt = a['width'], a['height'], a['texelFormat']
    blk = []
    walk(t, lambda n: blk.append(n.data) if n.name == 'TEXTUREIMAGEBLOCKDATA' else None)
    d = blk[0]
    if fmt in ('dxt1', 'dxt3', 'dxt5'):
        four = fmt.upper().encode()
        hdr = b'DDS ' + struct.pack('<7I', 124, 0x1007, h, w, 0, 0, 0) + b'\0'*44 + struct.pack('<2I', 32, 4) + four + b'\0'*20 + struct.pack('<I', 0x1000) + b'\0'*16
        bs = 8 if fmt == 'dxt1' else 16
        need = max(1, (w+3)//4) * max(1, (h+3)//4) * bs
        return Image.open(io.BytesIO(hdr + d[:need])).convert('RGBA')
    if fmt in ('ui8x4', 'u8x4'):
        im = Image.frombytes('RGBA', (w, h), d[:w*h*4])
        b_, g, r, a_ = im.split()  # BGRA, linhas de baixo para cima
        return Image.merge('RGBA', (r, g, b_, a_)).transpose(Image.FLIP_TOP_BOTTOM)
    if fmt in ('l8', 'u8'):
        return Image.frombytes('L', (w, h), d[:w*h]).convert('RGBA')
    raise ValueError(fmt)
if __name__ == '__main__':
    import gzip
    for fn in sys.argv[1:]:
        b = open(fn, 'rb').read()
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        root = parse(b)[0]
        for t in textures(root):
            a = info(t); print(os.path.basename(fn), a.get('id'), a['width'], a['height'], a['texelFormat'], a.get('numberMipMapLevels'))
