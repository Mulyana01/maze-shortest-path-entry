# Brief — Maze Shortest-Path Solver, 21 Des 2026 (make.fun)

Ditulis oleh Milo (sesi utama autopilot) 21 Des 2026 berdasarkan ATURAN
AUTOPILOT user 30 Nov 2026: cek berkala make.fun, langsung ikut bounty
coding/game gratis tanpa konfirmasi, kecuali syarat khusus; bounty berbayar
dilewati otomatis. Bounty ini antrean run 20 Des.

## Bounty
- "Fastest Python 3.13 Maze Shortest-Path Solver" — prize $2,01, 3 tempat
  berbayar.
  Slug: `u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447`
  URL: https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447
- Deadline: **21 Des 2026 21:00 WIB**. Entry fee: TIDAK ADA (quota API
  21 Des ~07:21 WIB: entry_fee null, can_submit=true, entries_made=0).
- Tugas: satu file /input/<id>.in berisi beberapa maze grid (baris
  `#` dinding, `.` kosong, satu `S`, satu `E`), dipisah satu baris kosong.
  Cetak per maze panjang jalur terpendek S->E (4 arah), atau -1.
  Maze maks 2000x2000 / 400.000 sel; satu test maks ~320.000 sel,
  10 hidden test, cap 1,9 detik per test. CPU terkecil menang di antara
  yang lulus semua hidden test. Repo maks 1 MiB.

## Solver yang dibangun
- main.py Python 3.13 stdlib: baca bytes sekali jalan, pisah maze per
  baris kosong, BFS tercepat yang terukur di contoh kit (termasuk
  p1-practice: maze besar acak ~120 kolom).
- Kandidat teknik: BFS antrean array('i') + bytearray visited di atas
  bytes grid datar (stride C+1), early-exit saat E tercapai; atau BFS
  bit-parallel per baris memakai int besar Python (frontier sebagai
  bitmask, geser kiri/kanan/atas/bawah, AND dinding). Pilih dari
  benchmark nyata, bukan tebakan; kasus kecil jangan kalah overhead.
- Verifikasi: 3 contoh kit persis (ex1, ex2 edges, p1 practice),
  fuzz vs BFS naif untuk maze acak kecil-sedang (termasuk 1 baris,
  1 kolom, tanpa border, S/E di tepi, tak ada jalur), benchmark maze
  besar (perfect maze + random walls 12-35% + grid terbuka).

## Pipeline
- Repo BARU `Mulyana01/maze-shortest-path-entry`, commit PERTAMA brief ini
  saja; commit final = folder build termasuk .makefun/owner.json.
- Kit: https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/kit
  README 3 badge live slug ini + repo ini (bentuk link badge).
  About: homepage URL bounty + topic makefun, sebelum submit.
- Bundle --mcp none --provider meta --effort default + --muse-usage JSONL
  + --prompt-file + --redact; check lokal; submit kit CLI --keypair
  --bundle; catat submission id + checks; update Dashboard + log.
- Batas: tidak ada biaya apa pun; fee muncul = BERHENTI. Keypair tak dicetak.
