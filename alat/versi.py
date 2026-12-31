"""Menawarkan versi baru lewat kabar.json, dijalankan lewat Actions > Tawarkan versi baru. Alamat, kode, dan sidik APK dibaca dari rilisnya."""
import base64, json, os, re, sys
from periksa import kabar


def persentase(v):
    v = (v or '').strip().rstrip('%').strip()
    if not v.isdigit() or int(v) > 100: raise ValueError('Persen harus 0 sampai 100')
    return int(v)


def tulis(o, nama, persen, isi, ambil):
    """nama kosong: hanya persennya yang diubah."""
    nama, p, t = (nama or '').strip().lstrip('vV'), persentase(persen), o.get('terbaru')
    baris = [' '.join(x.split()) for x in (isi or '').split('|') if x.strip()]
    if len(baris) > 3: raise ValueError('Yang baru paling banyak 3 baris')
    if not nama:
        if not t: raise ValueError('Belum ada versi yang ditawarkan, jadi nomor versinya harus diisi')
        t = dict(t, persen=p, **({'isi': baris} if baris else {}))
    else:
        if not re.fullmatch(r'\d+(\.\d+){1,2}', nama): raise ValueError('Nomor versi contohnya 1.2')
        kode, apk, sidik = ambil(nama)
        if t and kode < t['kode']: raise ValueError('Versi %s lebih lama dari yang sedang ditawarkan' % nama)
        lama = t.get('isi', []) if t and t['kode'] == kode else []
        t = dict(kode=kode, nama=nama, apk=apk, sha256=sidik, persen=p, isi=baris or lama)
    o = dict(o, terbaru=t)
    salah = kabar(o)
    if salah: raise ValueError('; '.join(salah))
    return o


def rilis(nama):
    from catat import api
    from urllib.error import HTTPError
    try: r = api('triresal/kanalku-app/releases/tags/v' + nama)
    except HTTPError: raise ValueError('Rilis v%s belum terbit' % nama)
    if r.get('draft') or r.get('prerelease'): raise ValueError('Rilis v%s belum diterbitkan penuh' % nama)
    a = [x for x in r['assets'] if x['name'] == 'KanalKu-%s.apk' % nama]
    if not a or not (a[0].get('digest') or '').startswith('sha256:'): raise ValueError('KanalKu-%s.apk tidak ada di rilisnya' % nama)
    g = base64.b64decode(api('triresal/kanalku-app/contents/gradle.properties?ref=v' + nama)['content']).decode()
    m, n = re.search(r'^VERSI_KODE=(\d+)', g, re.M), re.search(r'^VERSI_NAMA=(.+)', g, re.M)
    if not m or not n or n.group(1).strip() != nama: raise ValueError('Nomor versi di rilis v%s tidak cocok' % nama)
    return int(m.group(1)), a[0]['browser_download_url'], a[0]['digest'][7:]


if __name__ == '__main__':
    e = os.environ
    o = json.load(open('kabar.json', encoding='utf-8'))
    try: o = tulis(o, e.get('VERSI'), e.get('PERSEN'), e.get('ISI'), rilis)
    except ValueError as x: print('::error title=Versi belum ditawarkan::%s' % x); sys.exit(1)
    with open('kabar.json', 'w', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False, indent=2) + '\n')
    t = o['terbaru']
    if e.get('GITHUB_OUTPUT'): open(e['GITHUB_OUTPUT'], 'a').write('nama=%s\n' % t['nama'])
    print('::notice title=Tersimpan::Versi %s ditawarkan ke %d%% perangkat. Sampai dalam 5-10 menit.' % (t['nama'], t['persen']))
