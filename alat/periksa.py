"""Memeriksa kabar.json dan status.txt. Berkas yang rusak membuat KanalKu 1.1 berhenti setelah 24 jam, jadi harus selalu utuh."""
import json, re, sys
from datetime import date

APK = re.compile(r'https://github\.com/triresal/kanalku-app/releases/download/v[\w.]{1,12}/KanalKu-[\w.]{1,12}\.apk')

# Batas harian per perangkat: terendah dan tertinggi. Sama dengan Status.java.
BATAS = {'kanal': (10, 300), 'lain': (10, 300), 'jam': (6, 168)}

# Bagian yang bisa dimatikan sendiri-sendiri mulai versi 1.2.
FITUR = {'hp': 'Kontrol dari HP', 'anim': 'Animasi', 'pilihan': 'Kanal pilihan'}
UC = re.compile(r'UC[\w-]{22}')


def tanggal(t):
    try: return bool(date.fromisoformat(t))
    except (TypeError, ValueError): return False


def kabar(o):
    """Daftar kesalahan; kosong berarti benar."""
    s = []
    if o.get('status') not in ('aktif', 'berhenti'): s.append('status harus aktif atau berhenti')
    if len(o.get('pesan') or '') > 140: s.append('pesan paling panjang 140 huruf')
    t, m = o.get('terbaru'), o.get('minimal')
    if t:
        if not isinstance(t.get('kode'), int): s.append('terbaru.kode harus angka')
        if not APK.fullmatch(t.get('apk') or ''): s.append('terbaru.apk bukan alamat rilis KanalKu')
        if not re.fullmatch(r'[0-9a-f]{64}', t.get('sha256') or ''): s.append('terbaru.sha256 harus 64 huruf')
        if not 0 <= t.get('persen', 100) <= 100: s.append('terbaru.persen 0 sampai 100')
        if any(len(x) > 48 for x in t.get('isi', [])): s.append('terbaru.isi paling panjang 48 huruf per baris')
    if m:
        if not t or not isinstance(m.get('kode'), int) or m['kode'] > t.get('kode', 0): s.append('minimal.kode tidak boleh lebih baru dari terbaru.kode')
        if not tanggal(m.get('mulai')): s.append('minimal.mulai harus tanggal')
    c = o.get('cari') or {}
    if not isinstance(c.get('luas', True), bool) or not 0 <= c.get('batas', 3) <= 20: s.append('Cari lebih luas harus 0 sampai 20')
    for k, v in (o.get('jatah') or {}).items():
        if k not in BATAS or type(v) is not int or not BATAS[k][0] <= v <= BATAS[k][1]: s.append('jatah.%s harus %s' % (k, '%d sampai %d' % BATAS[k] if k in BATAS else 'kanal, lain, atau jam'))
    b = o.get('blokir') or {}
    if set(b) - {'kanal', 'video'} or not all(isinstance(x, str) and UC.fullmatch(x) for x in b.get('kanal', [])) or not all(isinstance(x, str) and re.fullmatch(r'[\w-]{11}', x) for x in b.get('video', [])): s.append('blokir tidak dikenal')
    if len(b.get('kanal', [])) > 100 or len(b.get('video', [])) > 500: s.append('blokir paling banyak 100 kanal dan 500 video')
    if any(k not in FITUR or not isinstance(v, bool) for k, v in (o.get('fitur') or {}).items()): s.append('fitur tidak dikenal')
    p = o.get('pilihan') or []
    if len(p) > 6: s.append('kanal pilihan paling banyak 6')
    for x in p:
        if not UC.fullmatch(x.get('id') or '') or not 1 <= len((x.get('nama') or '').strip()) <= 40: s.append('kanal pilihan butuh id dan nama 1 sampai 40 huruf')
        if x.get('sampai') and not tanggal(x['sampai']): s.append('tanggal kanal pilihan tidak dikenal')
        if x.get('list') and not re.fullmatch(r'PL[\w-]{10,60}', x['list']): s.append('playlist kanal pilihan tidak dikenal')
    if len(json.dumps(o, ensure_ascii=False, indent=2)) > 30000: s.append('kabar.json terlalu panjang')
    if o.get('threads') and not re.fullmatch(r'https://www\.threads\.(com|net)/@[\w.]{1,16}', o['threads']): s.append('threads bukan alamat akun')
    ids = []
    for x in o.get('kabar', []):
        ids.append(x.get('id'))
        if not re.fullmatch(r'[\w-]{1,24}', x.get('id') or ''): s.append('id pesan tidak dikenal')
        if not 1 <= len((x.get('judul') or '').strip()) <= 40: s.append('judul 1 sampai 40 huruf: %s' % x.get('judul'))
        if not 1 <= len((x.get('isi') or '').strip()) <= 160: s.append('isi 1 sampai 160 huruf: %s' % x.get('judul'))
        if x.get('jenis') not in ('info', 'penting'): s.append('jenis harus info atau penting')
        if not tanggal(x.get('tgl')) or not tanggal(x.get('sampai')): s.append('tgl dan sampai harus tanggal')
    if len(set(ids)) != len(ids): s.append('id pesan ada yang sama')
    return s


if __name__ == '__main__':
    salah = []
    try: salah += ['kabar.json: ' + x for x in kabar(json.load(open('kabar.json', encoding='utf-8')))]
    except (OSError, ValueError, AttributeError, TypeError) as e: salah.append('kabar.json rusak: %s' % e)
    if open('status.txt', encoding='utf-8-sig').read().split('\n')[0].strip().lower() not in ('aktif', 'berhenti'): salah.append('status.txt: baris pertama harus aktif atau berhenti')
    for x in salah: print('::error::' + x)
    print('Semua berkas benar.' if not salah else '%d kesalahan' % len(salah))
    sys.exit(bool(salah))
