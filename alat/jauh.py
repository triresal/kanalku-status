"""Blokir darurat, kanal pilihan, dan sakelar untuk versi 1.2, ditulis ke kabar.json dari formulir di tab Actions."""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from periksa import FITUR, kabar, tanggal

WIB = timezone(timedelta(hours=7))
DAFTAR = 'https://raw.githubusercontent.com/triresal/kanalku-app/main/app/src/main/assets/kanal.json'
TAJUK = {'X-Android-Package': 'com.layaranak.tv', 'X-Android-Cert': '7745ACA5B8AEE0A5EDEAC42007D515237DEFE8E2'}
VIDEO = re.compile(r'(?:[?&]v=|youtu\.be/|/embed/|/live/|/shorts/)([\w-]{11})(?![\w-])')


def daftar(): return json.load(urllib.request.urlopen(DAFTAR, timeout=30))['kanal']


def lewat_api(t):
    """ID dari nama @, hanya kalau secret KUNCI_API sudah dipasang di repo ini."""
    k = os.environ.get('KUNCI_API', '').strip()
    m = re.search(r'@([^/?\s]+)', urllib.parse.unquote(t))
    if not k or not m: return None
    q = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&forHandle=%s&key=%s' % (urllib.parse.quote('@' + m.group(1)), k), headers=TAJUK)
    try: a = json.load(urllib.request.urlopen(q, timeout=20)).get('items', [])
    except urllib.error.HTTPError as e: raise ValueError('YouTube menolak permintaan (%d). Coba lagi setelah pukul 15.00 WIB.' % e.code)
    return (a[0]['id'], a[0]['snippet']['title'][:40]) if a else None


def kanal(t, db, api):
    """(ID, nama) dari nama di daftar KanalKu, tautan /channel/, atau nama @."""
    t = t.strip()
    for x in db:
        if x[1].lower() == t.lower() or x[0] in t: return x[0], x[1]
    m = re.search(r'(UC[\w-]{22})', t)
    if m: return m.group(1), ''
    r = api(t)
    if not r: raise ValueError('Kanal tidak ditemukan: %s. Tulis nama persis seperti di KanalKu, atau nama @ kanalnya' % t)
    return next(((x[0], x[1]) for x in db if x[0] == r[0]), r)


def blokir(o, aksi, isi, db, api):
    b = o.get('blokir') or {}; k, v, n = list(b.get('kanal', [])), list(b.get('video', [])), []
    for t in [x.strip() for x in re.split(r'[,\n]+', isi) if x.strip()]:
        m = VIDEO.search(t)
        l, i, nama = (v, m.group(1), 'video ' + m.group(1)) if m else (k,) + kanal(t, db, api)
        n.append(nama or i)
        if aksi == 'Blokir':
            if i not in l: l.append(i)
        elif i not in l: raise ValueError('%s tidak sedang diblokir' % (nama or i))
        else: l.remove(i)
    if not n: raise ValueError('Tulis nama kanal atau tautan videonya')
    return dict(o, blokir={'kanal': k, 'video': v}), n


def pilihan(o, aksi, isi, nama, urutan, sampai, playlist, aman, db, api, hari):
    a = [x for x in o.get('pilihan', []) if not x.get('sampai') or x['sampai'] >= hari]
    if not isi.strip(): raise ValueError('Kolom kanal belum diisi')
    i, asli = kanal(isi, db, api)
    lama = next((x for x in a if x['id'] == i), None); sisa = [x for x in a if x['id'] != i]
    if aksi == 'Hapus':
        if not lama: raise ValueError('Kanal ini tidak sedang dipasang')
        return dict(o, pilihan=sisa), lama['nama']
    if not aman: raise ValueError('Centang dulu "Sudah saya tonton dan aman untuk anak"')
    nama, sampai, urutan, playlist = ' '.join(nama.split()) or (lama or {}).get('nama') or asli, sampai.strip(), urutan.strip(), playlist.strip()
    if not nama: raise ValueError('Nama yang tampil belum diisi')
    if sampai and (not tanggal(sampai) or sampai < hari): raise ValueError('Tampil sampai harus tanggal yang belum lewat, contoh 2027-02-28')
    if urutan and urutan not in list('123456'): raise ValueError('Urutan harus 1 sampai 6')
    x = dict(id=i, nama=nama)
    if sampai or (lama or {}).get('sampai'): x['sampai'] = sampai or lama['sampai']
    if playlist:
        m = re.search(r'(?:list=)?(PL[\w-]{10,60})', playlist)
        if not m: raise ValueError('Playlist harus tautan playlist YouTube')
        x['list'] = m.group(1)
    elif lama and lama.get('list'): x['list'] = lama['list']
    letak = int(urutan) - 1 if urutan else a.index(lama) if lama else len(sisa)
    sisa.insert(min(letak, len(sisa)), x)
    return dict(o, pilihan=sisa), nama


def sakelar(o, bagian, hidup):
    k = {v: k for k, v in FITUR.items()}.get(bagian)
    if not k: raise ValueError('Bagian tidak dikenal: ' + bagian)
    f = dict(o.get('fitur') or {}); f.pop(k, None)
    if not hidup: f[k] = False
    return dict(o, fitur=f)


def jalankan(e, o, kini, db=daftar, api=lewat_api):
    """(isi baru, keterangan)"""
    a, hari = e.get('ALAT'), kini.date().isoformat(); g = lambda k: e.get(k) or ''
    if a == 'blokir':
        o, n = blokir(o, g('AKSI'), g('ISI'), db(), api); s = '%s: %s' % ('Diblokir' if g('AKSI') == 'Blokir' else 'Dibuka lagi', ', '.join(n))
    elif a == 'pilihan':
        o, n = pilihan(o, g('AKSI'), g('ISI'), g('NAMA'), g('URUTAN'), g('SAMPAI'), g('PLAYLIST'), g('AMAN') == 'true', db(), api, hari); s = '%s %s, sekarang %d kanal pilihan' % (n, 'dihapus' if g('AKSI') == 'Hapus' else 'dipasang', len(o['pilihan']))
    elif a == 'sakelar':
        o = sakelar(o, g('BAGIAN'), g('KEADAAN') == 'Hidup'); s = '%s: %s' % (g('BAGIAN'), g('KEADAAN'))
    else: raise ValueError('Alat tidak dikenal')
    salah = kabar(o)
    if salah: raise ValueError('; '.join(salah))
    return o, s


if __name__ == '__main__':
    o = json.load(open('kabar.json', encoding='utf-8'))
    try: o, s = jalankan(os.environ, o, datetime.now(WIB))
    except (ValueError, OSError) as x: print('::error title=Belum diubah::%s' % x); sys.exit(1)
    with open('kabar.json', 'w', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False, indent=2) + '\n')
    print('::notice title=Tersimpan::%s. Sampai ke versi 1.2 dalam 5-10 menit.' % s)
