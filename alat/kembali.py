"""Mengembalikan kabar.json ke isi sebelum perubahan terakhir, dijalankan lewat Actions > Kembalikan pengaturan."""
import json, subprocess, sys
from periksa import kabar


def git(*a): return subprocess.run(('git',) + a, capture_output=True, text=True, encoding='utf-8', check=True).stdout


def sebelumnya():
    """Isi berbeda yang paling baru sebelum isi sekarang."""
    kini = json.loads(open('kabar.json', encoding='utf-8').read())
    for c in git('log', '--format=%H', '--', 'kabar.json').split()[1:]:
        o = json.loads(git('show', c + ':kabar.json'))
        if o != kini: return kini, o
    raise ValueError('Tidak ada pengaturan sebelumnya')


def beda(a, b): return sorted(k for k in {*a, *b} if a.get(k) != b.get(k))


if __name__ == '__main__':
    try:
        a, b = sebelumnya()
        salah = kabar(b)
        if salah: raise ValueError('Pengaturan sebelumnya tidak dikenal: ' + '; '.join(salah))
    except ValueError as x: print('::error title=Belum dikembalikan::%s' % x); sys.exit(1)
    with open('kabar.json', 'w', encoding='utf-8') as f: f.write(json.dumps(b, ensure_ascii=False, indent=2) + '\n')
    print('::notice title=Dikembalikan::Yang berubah: %s. Sampai ke perangkat dalam 5-10 menit.' % ', '.join(beda(a, b)))
