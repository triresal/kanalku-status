# Status KanalKu

Berkas di sini dibaca oleh aplikasi [KanalKu](https://github.com/triresal/kanalku-app) saat dibuka dan setiap 5 menit. **Jangan hapus atau ganti nama berkas dan repositori ini.**

| Berkas | Dibaca oleh | Isi |
| --- | --- | --- |
| `status.txt` | Versi 1.0 | Aktif atau berhenti |
| `kabar.json` | Versi 1.1 ke atas | Aktif atau berhenti, pesan, dan versi terbaru |

Jumlah perangkat aktif ada di [LAPORAN.md](LAPORAN.md). Daftar kanal untuk pencarian ada di [kanalku-app](https://github.com/triresal/kanalku-app/actions/workflows/daftar-kanal.yml).

## Mengirim pesan ke versi 1.1

Buka tab **Actions → Kirim pesan → Run workflow**, isi formulirnya, lalu jalankan. Pesan sampai dalam 5-10 menit.

- **Info:** titik kuning di tombol Orang tua, lalu dibaca di **Orang tua → Pesan**.
- **Penting:** sama seperti Info, dan langsung terbuka setelah PIN dimasukkan.
- **Hapus pesan:** tulis judul pesan yang ingin dihapus.
- **Darurat:** semua perangkat versi 1.1 berhenti dan menampilkan isi pesannya. Pilih **Aktifkan lagi** untuk menjalankannya kembali.

## Mengatur batas harian versi 1.1

Buka **Actions → Atur batas → Run workflow**. Isi yang ingin diubah saja, sisanya dikosongkan. Batas baru sampai dalam 5-10 menit, tanpa update aplikasi.

| Isian | Bawaan | Arti |
| --- | --- | --- |
| kanal | 60 | Kanal yang bisa dibuka satu perangkat dalam sehari |
| lain | 60 | Permintaan untuk video lama dan pencarian |
| jam | 24 | Berapa jam daftar video disimpan. Makin lama makin hemat, tetapi video baru lebih lambat muncul |
| luas | 3 | Berapa kali Cari lebih luas boleh dipakai satu perangkat sehari, 0 sampai 20. YouTube memberi 100 kali sehari untuk semua pengguna |

## Menghentikan versi 1.0

Ganti isi `status.txt`. Baris kedua adalah pesan yang tampil di layar, boleh dikosongkan:

```
berhenti
KanalKu sedang istirahat dulu. Sampai jumpa lagi, ya!
```

Untuk menjalankannya lagi, isi dengan `aktif`.

## Membatalkan perubahan terakhir

Buka **Actions → Kembalikan pengaturan → Run workflow**. Isi `kabar.json` kembali ke sebelum perubahan terakhir: pesan, batas, versi yang ditawarkan, atau darurat. Dijalankan dua kali berarti kembali lagi.

## Memberi tahu versi baru

Setelah rilisnya terbit, buka **Actions → Tawarkan versi baru → Run workflow**. Isi nomor versi dan persennya. Alamat, kode, dan sidik APK dibaca sendiri dari rilis itu, dan berkas penghitungnya ikut dibuat. Untuk menaikkan persen, kosongkan nomor versinya.

Isinya di `kabar.json`:

Isi `terbaru` di `kabar.json` setelah rilisnya terbit. `kode` adalah VERSI_KODE, `sha256` ada di catatan rilis, dan `persen` membatasi berapa bagian perangkat yang ditawari dulu. Orang tua yang membuka menu **Update** langsung ditawari berapa pun persennya, kecuali `0` yang menghentikan penawaran.

```json
"terbaru": {
  "kode": 32,
  "nama": "1.2",
  "apk": "https://github.com/triresal/kanalku-app/releases/download/v1.2/KanalKu-1.2.apk",
  "sha256": "64 huruf dari catatan rilis",
  "persen": 100,
  "isi": ["Yang baru, paling banyak 3 baris"]
}
```

Bila versi lama harus diperbarui, isi juga `minimal`. Sebelum tanggalnya, aplikasi hanya mengingatkan. Sesudahnya, layar **KanalKu perlu diperbarui** muncul, tetapi tidak pernah memotong video yang sedang diputar.

```json
"minimal": {"kode": 32, "mulai": "2027-03-01"}
```

Setelah mengubah berkas, lihat tab **Actions**: tanda centang hijau berarti isinya benar. Bila merah, segera perbaiki, karena berkas yang rusak membuat aplikasi berhenti setelah 3 hari (versi 1.0 setelah 24 jam).

Rilis bernama **Penghitung** berisi berkas untuk menghitung perangkat aktif. Setiap versi baru butuh dua berkas di sana, misalnya `hadir-1.2.txt` dan `pasang-1.2.txt`.
