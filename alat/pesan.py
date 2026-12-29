"""Menulis pesan ke kabar.json dari formulir di tab Actions. Isian dibaca dari variabel lingkungan."""
import json, os, sys
from datetime import date, datetime, timedelta, timezone
from periksa import kabar, tanggal

WIB = timezone(timedelta(hours=7))


def tulis(o, jenis, judul, isi, sampai, kini):
    hari = kini.date().isoformat()
    judul, isi, sampai = ' '.join(judul.split()), ' '.join(isi.split()), sampai.strip()
    o['kabar'] = [x for x in o.get('kabar', []) if x['sampai'] >= hari]
    if jenis == 'Aktifkan lagi':
        o['status'], o['pesan'] = 'aktif', ''
    elif jenis.startswith('Darurat'):
        if not isi: raise ValueError('Isi pesan belum ditulis')
        o['status'], o['pesan'] = 'berhenti', isi
    elif jenis == 'Hapus pesan':
        sisa = [x for x in o['kabar'] if x['judul'] != judul]
        if len(sisa) == len(o['kabar']): raise ValueError('Tidak ada pesan berjudul "%s"' % judul)
        o['kabar'] = sisa
    elif jenis in ('Info', 'Penting'):
        if not sampai: sampai = (kini.date() + timedelta(days=14)).isoformat()
        if not tanggal(sampai) or sampai < hari: raise ValueError('Berlaku sampai harus tanggal yang belum lewat, contoh 2027-01-31')
        o['kabar'] = ([dict(id='m' + kini.strftime('%y%m%d%H%M%S'), judul=judul, isi=isi, jenis=jenis.lower(), tgl=hari, sampai=sampai)] + o['kabar'])[:8]
    else: raise ValueError('Jenis tidak dikenal')
    salah = kabar(o)
    if salah: raise ValueError('; '.join(salah))
    return o


if __name__ == '__main__':
    e = os.environ
    o = json.load(open('kabar.json', encoding='utf-8'))
    try: o = tulis(o, e['JENIS'], e.get('JUDUL', ''), e.get('ISI', ''), e.get('SAMPAI', ''), datetime.now(WIB))
    except ValueError as x: print('::error title=Pesan belum dikirim::%s' % x); sys.exit(1)
    with open('kabar.json', 'w', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False, indent=2) + '\n')
    print('::notice title=Tersimpan::%s. Sampai ke perangkat dalam 5-10 menit.' % e['JENIS'])
