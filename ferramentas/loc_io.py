# Leitura/gravação dos .loc do Faery (UTF-16LE com BOM, CRLF)
# Formato: "#FILE_VERSION 3\r\n\r\n" + blocos "#FIELD_ID #ID\r\n<texto, pode ter várias linhas>\r\n\r\n"
import re

def read(path):
    t = open(path, 'rb').read().decode('utf-16')
    parts = re.split(r'(?m)^#FIELD_ID ', t)
    head = parts[0]
    entries = []
    for p in parts[1:]:
        i = p.index('\r\n')
        fid = p[:i]
        body = p[i + 2:]
        entries.append([fid, body])  # body inclui o final "\r\n\r\n"
    return head, entries

def split_body(body):
    """separa texto e o final (\r\n\r\n ou o que houver)"""
    m = re.search(r'(\r?\n)*\s*$', body)
    return body[:m.start()], body[m.start():]

def entries_text(path):
    head, ents = read(path)
    out = []
    for fid, body in ents:
        txt, tail = split_body(body)
        out.append((fid.lstrip('#'), txt))
    return out

def build(head, ents):
    return head + ''.join('#FIELD_ID ' + fid + '\r\n' + body for fid, body in ents)

def write(path, head, ents):
    open(path, 'wb').write(('\ufeff' + build(head, ents)).encode('utf-16-le'))

def apply(path_in, path_out, trans, extra=None):
    """trans: {id_sem_#: texto_pt}; extra: lista [(id, texto)] de entradas novas (ex.: _f)
    insere cada extra logo depois da entrada base, se houver."""
    head, ents = read(path_in)
    new = []
    have = {fid.lstrip('#') for fid, _ in ents}
    extra = [(i, t) for i, t in (extra or []) if i not in have]
    after = {}
    for i, t in extra:
        base = i[:-2] if i.endswith(('_f', '_F')) else i
        after.setdefault(base, []).append((i, t))
    used = set()
    for fid, body in ents:
        k = fid.lstrip('#')
        txt, tail = split_body(body)
        if k in trans:
            txt = trans[k].replace('\r\n', '\n').replace('\n', '\r\n')
        new.append([fid, txt + tail])
        for i, t in after.get(k, []):
            new.append(['#' + i, t.replace('\r\n', '\n').replace('\n', '\r\n') + '\r\n\r\n'])
            used.add(i)
    for i, t in extra:
        if i not in used:
            new.append(['#' + i, t.replace('\r\n', '\n').replace('\n', '\r\n') + '\r\n\r\n'])
    write(path_out, head, new)

if __name__ == '__main__':
    import sys, glob, os
    ok = True
    for fn in sorted(glob.glob(os.path.join(sys.argv[1], '*.loc'))):
        raw = open(fn, 'rb').read()
        head, ents = read(fn)
        same = (b'\xff\xfe' + build(head, ents).encode('utf-16-le')) == raw
        ok &= same
        print(os.path.basename(fn), len(ents), 'idêntico' if same else 'DIFERENTE')
    print('TUDO OK' if ok else 'FALHOU')
