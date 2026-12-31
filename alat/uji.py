"""python3 alat/uji.py"""
import copy, json, os, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(__file__))
import batas, catat, jauh, kembali, periksa, pesan, versi
D = json.load(open('kabar.json', encoding='utf-8')); D.update(status='aktif', pesan='', kabar=[]); K = datetime(2026, 12, 30, 9, 0, 0, tzinfo=timezone(timedelta(hours=7)))
def ok(c, m):
    print('ok' if c else 'GAGAL', m)
    if not c: sys.exit(1)
def gagal(*a):
    try: pesan.tulis(copy.deepcopy(D), *a); return False
    except ValueError: return True
o = pesan.tulis(copy.deepcopy(D), 'Penting', ' Halo   ayah bunda ', 'Isi "aneh" $(ls) `x`', '', K)
ok(o['kabar'][0]['judul'] == 'Halo ayah bunda' and o['kabar'][0]['sampai'] == '2027-01-13' and o['kabar'][0]['jenis'] == 'penting', 'pesan penting, berlaku 14 hari')
ok(gagal('Info', 'x' * 41, 'isi', '', K) and gagal('Info', 'j', 'x' * 161, '', K) and gagal('Info', '', 'isi', '', K) and gagal('Info', 'j', 'isi', '2026-12-29', K) and gagal('Info', 'j', 'isi', 'besok', K), 'isian salah ditolak')
o = pesan.tulis(copy.deepcopy(D), 'Darurat: hentikan aplikasi', '', 'Kami perbaiki dulu ya', '', K); ok(o['status'] == 'berhenti' and o['pesan'] == 'Kami perbaiki dulu ya', 'darurat menghentikan'); o = pesan.tulis(o, 'Aktifkan lagi', '', '', '', K); ok(o['status'] == 'aktif' and not o['pesan'], 'aktif lagi')
for i in range(10): o = pesan.tulis(o, 'Info', 'Judul %d' % i, 'isi', '2027-01-0%d' % (i % 9 + 1), K + timedelta(seconds=i))
ok(len(o['kabar']) == 8 and o['kabar'][0]['judul'] == 'Judul 9', 'paling banyak 8, terbaru di depan'); o = pesan.tulis(o, 'Hapus pesan', 'Judul 9', '', '', K); ok(len(o['kabar']) == 7, 'hapus satu')
ok(len(pesan.tulis(o, 'Info', 'Baru', 'isi', '', K + timedelta(days=5))['kabar']) == 7, 'yang lewat tanggal dibersihkan')
ok(periksa.kabar(dict(D, terbaru=dict(kode=32, apk='https://contoh.com/a.apk', sha256='a' * 64))) and periksa.kabar(dict(D, minimal=dict(kode=32, mulai='2027-01-01'))) and not periksa.kabar(dict(D, terbaru=dict(kode=32, apk='https://github.com/triresal/kanalku-app/releases/download/v1.2/KanalKu-1.2.apk', sha256='a' * 64), minimal=dict(kode=32, mulai='2027-01-01'))), 'info versi diperiksa')
j = batas.tulis(D, dict(kanal='90', lain='', jam='48'))['jatah']; ok(j['kanal'] == 90 and j['jam'] == 48 and 'lain' not in dict(j) or j.get('lain') == (D.get('jatah') or {}).get('lain'), 'batas diubah, yang kosong tetap')
def tolak(v):
    try: batas.tulis(D, v); return False
    except ValueError: return True
ok(tolak(dict(kanal='5')) and tolak(dict(kanal='banyak')) and tolak(dict(jam='9999')), 'batas di luar pagar ditolak')
j = batas.tulis(D, dict(luas='5')); ok(j['cari']['batas'] == 5 and j.get('jatah', {}) == (D.get('jatah') or {}) and batas.tulis(D, dict(jam='48')).get('cari') == D.get('cari'), 'jatah pencarian diubah sendiri')
ok(batas.tulis(D, dict(luas='0'))['cari']['batas'] == 0 and tolak(dict(luas='21')) and tolak(dict(luas='-1')), 'jatah pencarian 0 sampai 20')
b = []
for i, h in enumerate((10, 25, 25, 60)): b = catat.tambah(b, '2026-12-%d' % (20 + i), h, 8 + i, 600)
b = catat.tambah(b, '2026-12-23', 61, 12, 601); ok([x['aktif'] for x in b] == [10, 15, 0, 36] and len(b) == 4, 'angka harian, dijalankan ulang tidak dobel'); ok(catat.jumlah({'hadir-1.1.txt': catat.AWAL['hadir-1.1.txt'] + 4, 'hadir-1.2.txt': 4, 'pasang-1.1.txt': 3}, 'hadir-') == 8, 'hitungan uji coba dikurangi'); t = catat.laporan(b, K); ok('**36**' in t and 'Rata-rata 7 hari | 15' in t and 'Rabu, 23 Des 2026 | 36' in t, 'laporan'); print(t)
R = lambda n: (32, 'https://github.com/triresal/kanalku-app/releases/download/v%s/KanalKu-%s.apk' % (n, n), 'a' * 64)
V = versi.tulis(dict(D, terbaru=None), 'v1.2', '10', 'Karakter baru | 110 kanal pilihan', R); t = V['terbaru']
ok(t['kode'] == 32 and t['nama'] == '1.2' and t['persen'] == 10 and t['isi'] == ['Karakter baru', '110 kanal pilihan'], 'versi baru ditawarkan')
t = versi.tulis(V, '', '100%', '', R)['terbaru']; ok(t['persen'] == 100 and t['kode'] == 32 and len(t['isi']) == 2, 'persen diubah sendiri')
def tolakv(*a):
    try: versi.tulis(*a, R); return False
    except ValueError: return True
ok(tolakv(dict(D, terbaru=None), '', '10', '') and tolakv(V, '1.2', '101', '') and tolakv(V, '1.2', '', '') and tolakv(V, 'abc', '10', '') and tolakv(V, '1.2', '10', 'a|b|c|d') and tolakv(V, '1.2', '10', 'x' * 49) and tolakv(dict(V, terbaru=dict(V['terbaru'], kode=40)), '1.2', '10', ''), 'isian versi yang salah ditolak')
ok(kembali.beda(D, dict(D, status='berhenti', pesan='x')) == ['pesan', 'status'], 'perbedaan pengaturan')

DB = [['UC' + c * 22, n, '', 0, 1] for c, n in (('a', 'Bing'), ('b', 'Gogo Dino'))]; API = lambda t: ('UC' + 'z' * 22, 'Lain') if t == '@lain' else None
def jj(o, **e): return jauh.jalankan(e, o, K, lambda: DB, API)[0]
def tolakj(o, **e):
    try: jj(o, **e); return False
    except ValueError: return True
o = jj(D, ALAT='blokir', AKSI='Blokir', ISI='bing, @lain, https://youtu.be/abcdefghijk?si=x, https://www.youtube.com/watch?v=ABCDEFGHIJK&t=3'); ok(o['blokir'] == {'kanal': ['UC' + 'a' * 22, 'UC' + 'z' * 22], 'video': ['abcdefghijk', 'ABCDEFGHIJK']}, 'blokir kanal dan video')
o = jj(o, ALAT='blokir', AKSI='Buka lagi', ISI='Bing, https://youtu.be/abcdefghijk'); ok(o['blokir'] == {'kanal': ['UC' + 'z' * 22], 'video': ['ABCDEFGHIJK']} and tolakj(o, ALAT='blokir', AKSI='Buka lagi', ISI='Bing') and tolakj(o, ALAT='blokir', AKSI='Blokir', ISI='') and tolakj(o, ALAT='blokir', AKSI='Blokir', ISI='tidak ada'), 'blokir dibuka lagi, isian salah ditolak')
P = dict(ALAT='pilihan', AKSI='Pasang atau ubah', AMAN='true'); o = jj(jj(D, ISI='Bing', SAMPAI='2027-02-28', **P), ISI='@lain', URUTAN='1', NAMA='Kanal Lain', PLAYLIST='https://www.youtube.com/playlist?list=PLabcdefghij123', **P); ok([x['nama'] for x in o['pilihan']] == ['Kanal Lain', 'Bing'] and o['pilihan'][0]['list'] == 'PLabcdefghij123' and o['pilihan'][1]['sampai'] == '2027-02-28', 'kanal pilihan dipasang berurutan')
o2 = jj(o, ISI='Bing', URUTAN='1', **P); ok([x['nama'] for x in o2['pilihan']] == ['Bing', 'Kanal Lain'] and o2['pilihan'][0]['sampai'] == '2027-02-28' and len(jj(o2, ISI='Bing', **dict(P, AKSI='Hapus'))['pilihan']) == 1, 'diubah tanpa dobel, lalu dihapus')
ok(tolakj(D, ISI='Bing', **dict(P, AMAN='false')) and tolakj(D, ISI='Bing', SAMPAI='2026-12-01', **P) and tolakj(D, ISI='Bing', URUTAN='7', **P) and tolakj(dict(D, pilihan=[dict(id='UC%022d' % i, nama='K') for i in range(6)]), ISI='Bing', **P), 'kanal pilihan: belum ditonton, tanggal lewat, dan lebih dari 6 ditolak')
o = jj(D, ALAT='sakelar', BAGIAN='Kontrol dari HP', KEADAAN='Mati'); ok(o['fitur'] == {'hp': False} and jj(o, ALAT='sakelar', BAGIAN='Kontrol dari HP', KEADAAN='Hidup')['fitur'] == {} and tolakj(D, ALAT='sakelar', BAGIAN='Lain', KEADAAN='Mati'), 'sakelar per bagian')
