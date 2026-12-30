"""Mencatat jumlah perangkat aktif sekali sehari dari hitungan unduhan GitHub, lalu menulis LAPORAN.md.

Hanya angka: tidak ada data perangkat atau pengguna."""
import csv, json, os, urllib.request
from datetime import date, datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))
# Pengambilan saat uji coba, sebelum 1.1 terbit.
AWAL = {'hadir-1.1.txt': 11, 'pasang-1.1.txt': 10}
BERKAS = 'catatan/harian.csv'
KOLOM = ['tanggal', 'aktif', 'baru', 'hadir_total', 'pasang_total', 'unduhan']
HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']


def api(p):
    q = urllib.request.Request('https://api.github.com/repos/' + p, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'KanalKu'})
    if os.environ.get('GH_TOKEN'): q.add_header('Authorization', 'Bearer ' + os.environ['GH_TOKEN'])
    return json.load(urllib.request.urlopen(q, timeout=30))


def jumlah(aset, awalan):
    return sum(max(0, n - AWAL.get(k, 0)) for k, n in aset.items() if k.startswith(awalan))


def tambah(baris, hari, hadir, pasang, unduhan):
    """Satu baris per hari. Dijalankan ulang di hari yang sama: barisnya diganti, bukan ditambah."""
    baris = [x for x in baris if x['tanggal'] < hari]
    akhir = baris[-1] if baris else {'hadir_total': 0, 'pasang_total': 0}
    baris.append(dict(tanggal=hari, aktif=max(0, hadir - int(akhir['hadir_total'])), baru=max(0, pasang - int(akhir['pasang_total'])),
                      hadir_total=hadir, pasang_total=pasang, unduhan=unduhan))
    return baris


def tgl(t):
    d = date.fromisoformat(t)
    return '%s, %d %s %d' % (HARI[d.weekday()], d.day, BULAN[d.month - 1], d.year)


def rata(b): return '%.0f' % (sum(int(x['aktif']) for x in b) / len(b)) if b else '-'


def laporan(b, kini):
    a = b[-1]
    ramai = max(b, key=lambda x: int(x['aktif']))
    r = ['# Laporan KanalKu', '', 'Diperbarui otomatis setiap malam. Terakhir: %s pukul %s WIB.' % (tgl(kini.date().isoformat()), kini.strftime('%H.%M')), '',
         '| | Perangkat |', '| --- | ---: |', '| Aktif %s | **%s** |' % (tgl(a['tanggal']), a['aktif']), '| Rata-rata 7 hari | %s |' % rata(b[-7:]), '| Rata-rata 30 hari | %s |' % rata(b[-30:]),
         '| Hari paling ramai: %s | %s |' % (tgl(ramai['tanggal']), ramai['aktif']), '| Pernah memasang versi 1.1 ke atas | %s |' % a['pasang_total'], '| Unduhan semua versi | %s |' % a['unduhan'], '',
         '## 14 hari terakhir', '', '| Tanggal | Aktif | Baru |', '| --- | ---: | ---: |']
    r += ['| %s | %s | %s |' % (tgl(x['tanggal']), x['aktif'], x['baru']) for x in reversed(b[-14:])]
    r += ['', 'Yang dihitung hanya versi 1.1 ke atas. Satu perangkat dihitung sekali sehari saat aplikasi dibuka, tanpa ID perangkat, jadi angkanya perkiraan. Data lengkapnya ada di `catatan/harian.csv`.', '']
    return '\n'.join(r)


if __name__ == '__main__':
    kini = datetime.now(WIB)
    # Dijalankan sedikit setelah tengah malam, jadi angkanya milik hari kemarin.
    hari = (kini - timedelta(hours=12)).date().isoformat()
    aset = {a['name']: a['download_count'] for a in api('triresal/kanalku-status/releases/tags/hitung')['assets']}
    unduhan = sum(a['download_count'] for r in api('triresal/kanalku-app/releases?per_page=100') for a in r['assets'] if a['name'].endswith('.apk'))
    lama = list(csv.DictReader(open(BERKAS, encoding='utf-8'))) if os.path.exists(BERKAS) else []
    b = tambah(lama, hari, jumlah(aset, 'hadir-'), jumlah(aset, 'pasang-'), unduhan)
    os.makedirs('catatan', exist_ok=True)
    with open(BERKAS, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, KOLOM); w.writeheader(); w.writerows(b)
    with open('LAPORAN.md', 'w', encoding='utf-8') as f: f.write(laporan(b, kini))
    print('%s: %s aktif' % (hari, b[-1]['aktif']))
