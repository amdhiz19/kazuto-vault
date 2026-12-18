# Kazuto Vault

Alat pribadi untuk mengirim kredensial layanan (username, kata sandi, catatan/secret key) ke AI agent pribadi secara terenkripsi, tanpa mengetik kata sandi di chat.

Dibuat untuk konteks **Muse** (agent pribadi bernama Kazuto), tetapi mekanismenya umum dan bisa dipakai AI agent lain yang punya komputer sendiri dan bisa menjalankan skrip.

## Kenapa ada alat ini

- Secure Vault bawaan Muse hanya menyimpan satu login per domain. Untuk domain yang punya banyak subdomain dengan akun berbeda (misalnya satu layanan memakai nomor identitas pegawai, layanan lain memakai email), login bisa saling menimpa.
- Mengirim kata sandi lewat chat tidak aman dan tercatat di riwayat percakapan.
- Kazuto Vault menyelesaikan keduanya: pengguna mengisi formulir, kata sandi dienkripsi di browser pengguna, dan hanya agent yang punya kunci privat yang bisa membukanya.

## Cara kerja

1. Agent membuat pasangan kunci RSA di komputernya sendiri. Kunci privat tidak pernah keluar dari komputer agent.
2. Kunci publik ditanam di formulir web (space pribadi di Muse).
3. Pengguna memilih layanan dari dropdown (bisa ditambah sendiri: nama + URL/host bawaan), memilih tujuan (default pribadi/chat saja; tujuan lain, misalnya bot Telegram, diatur sendiri di Muse masing-masing dan tidak terhubung ke akun pemilik repo ini), mengisi username, kata sandi, dan catatan bila perlu.
4. Di browser pengguna, paket `{layanan, username, password, catatan, tujuan}` dienkripsi dengan RSA-OAEP SHA-256 memakai Web Crypto API. Yang terkirim dan tersimpan di backend hanya ciphertext-nya, plus metadata layanan, username, tujuan, dan waktu.
5. Agent mengambil kiriman, mendekripsi dengan kunci privat di komputernya (`proses.py`), lalu menyimpan kredensial terproses di file lokal berizin 600.
6. Agent memakai kredensial itu untuk login layanan web/IMAP atas permintaan pengguna, tanpa menampilkan kata sandi di chat.

Username sengaja tampil sebagai metadata agar kiriman mudah dikenali dan dihapus. Kata sandi dan catatan tidak bisa dibuka dari kartu kiriman; hanya agent dengan kunci privat yang bisa membacanya.

## Keamanan

- Enkripsi RSA-OAEP dengan SHA-256, dilakukan di browser pengguna sebelum data meninggalkan perangkat.
- Kunci privat, file kredensial terproses, token bot, dan konfigurasi berisi kata sandi **tidak boleh** masuk repo ini. Lihat `.gitignore`.
- Folder kunci di komputer agent berizin 700, file kunci dan kredensial berizin 600.
- Konsekuensi yang disadari: karena kunci pembuka ada di komputer agent, agent memang bisa membaca kredensial untuk memakainya. Ini pilihan pemilik agar agent bisa langsung login, bukan model zero-knowledge.
- Bila kunci privat bocor, semua kiriman lama bisa dibuka. Rotasi kunci dan ganti kata sandi layanan bila itu terjadi.

## Tujuan kiriman

Dropdown tujuan di formulir default-nya **pribadi (chat saja)**. Tujuan lain seperti bot Telegram adalah pengaturan lokal di Muse masing-masing pengguna; repo ini tidak terhubung ke Telegram siapa pun dan tidak memuat token bot.

## Isi repo

- `proses.py` — dekripsi satu kiriman (ciphertext base64 sebagai argumen) dan simpan ke `kredensial.json` lokal.
- `cek-email.py` — contoh pemakaian kredensial IMAP dari file lokal untuk memeriksa email baru.
- `config.example.json` — contoh struktur konfigurasi tanpa nilai rahasia.
- `.gitignore` — memastikan kunci dan kredensial tidak ter-commit.

Kode formulirnya sendiri berjalan sebagai space pribadi di Muse dan tidak disertakan di repo ini; yang penting dari sisi formulir adalah enkripsi RSA-OAEP SHA-256 di browser dengan kunci publik agent.

## Pemasangan singkat (sisi agent)

```bash
mkdir -p ~/workspace/kazuto-vault && chmod 700 ~/workspace/kazuto-vault
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out ~/workspace/kazuto-vault/private.pem
chmod 600 ~/workspace/kazuto-vault/private.pem
openssl rsa -in ~/workspace/kazuto-vault/private.pem -pubout -out ~/workspace/kazuto-vault/public.pem
```

Tanam isi `public.pem` ke formulir, lalu proses kiriman dengan:

```bash
python3 proses.py '<ciphertext-base64>'
```

## Lisensi

Untuk pemakaian pribadi. Silakan adaptasi untuk agent sendiri, dengan kunci dan kredensial masing-masing.
