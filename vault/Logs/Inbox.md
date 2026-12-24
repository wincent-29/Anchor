# Inbox — Ide, Ambiguitas Desain & Keputusan Terbuka

Tempat menampung ide cepat dan detail yang masih perlu diputuskan sebelum implementasi. Setelah diputuskan, **merge langsung** ke file `Design/` atau `Content_Lists/` terkait (`AGENTS.md`) lalu hapus dari sini. Nomor `#` tetap (tidak diurutkan ulang) karena dirujuk file lain. Kembali ke [[00_Start_Here]].

---

## Detail Kecil Tersisa (Untuk Diputuskan Saat Isi Config / Pra-Coding)
- **#11 Waktu sesi vs jumlah pulau *(AI, 2026-12-24)*:** dengan target lama pulau di [[Island_SOP]] 6.1, satu kru yang selalu bersama butuh kira-kira:

  | Mode | Pulau | Global Timer *(AI)* | Perkiraan |
  | :--- | :---: | :---: | :---: |
  | Easy | 9 | 35 menit | ±37 menit |
  | Medium | 12 | 45 menit | ±46 menit |
  | Hard | 21 | 60 menit | ±78 menit |
  | Extreme | 23 | 70 menit | ±85 menit |

  Hitungan kasar solo, belum diuji: pulau 1,5 / 3 / 5 menit menurut tipe (50/30/20), berlayar 0,6 menit per pulau, Final Island 4, persiapan 2, 2–3,5 wave × 2 menit. **Pilihan:** timer Hard & Extreme diperpanjang, pulaunya dikurangi, atau sengaja mustahil selesai semua. Diputuskan saat Final Siege dibuat; timernya belum ada di kode.

## Ditunda (Pasca-MVP)
- **#10** Fitur **Paid Courier** ([[Systems_and_UX]]) ditunda sampai pasca-MVP (nama tematik & lokasi penyimpanan di Fort akan ditentukan saat fitur ini diaktifkan).

---
