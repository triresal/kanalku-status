"""Mengubah batas harian per perangkat di kabar.json, dijalankan lewat Actions > Atur batas."""
import json, os, sys
from periksa import BATAS, kabar


def tulis(o, isi):
    """isi: kanal, lain, jam. Yang kosong tidak diubah."""
    j = dict(o.get('jatah') or {})
    for k, v in isi.items():
        v = (v or '').strip()
        if not v: continue
        if not v.isdigit(): raise ValueError('%s harus angka' % k)
        j[k] = int(v)
    o = dict(o, jatah=j)
    salah = kabar(o)
    if salah: raise ValueError('; '.join(salah))
    return o


if __name__ == '__main__':
    e = os.environ
    o = json.load(open('kabar.json', encoding='utf-8'))
    try: o = tulis(o, {k: e.get(k.upper(), '') for k in BATAS})
    except ValueError as x: print('::error title=Batas belum diubah::%s' % x); sys.exit(1)
    with open('kabar.json', 'w', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False, indent=2) + '\n')
    print('::notice title=Tersimpan::%s. Sampai ke perangkat dalam 5-10 menit.' % o['jatah'])
