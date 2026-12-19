<div align="center">

# Teams Transcript Copier

### Python automation script that scrolls and copies virtualized Microsoft Teams meeting transcripts into a single deduplicated `.txt` file and clipboard.

**Single-file utility using `pyautogui` + `pyperclip` with suffix-prefix overlap merging, automatic end-of-transcript detection, and top-left corner failsafe abort.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](copy_transcript.py)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-0078D6?style=flat-square)](copy_transcript.py)
[![Dependencies](https://img.shields.io/badge/Deps-pyautogui%20%2B%20pyperclip-22C55E?style=flat-square)](requirements.txt)

**[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)**

<code>pip install -r requirements.txt &amp;&amp; python copy_transcript.py</code>

</div>

---

<a id="english"></a>
## English

**[Features](#en-features) · [Tutorial](#en-tutorial) · [Configuration & Failsafe](#en-config) · [Architecture](#en-architecture) · [FAQ](#en-faq)**

<a id="en-features"></a>
### Features

| Category | Technical Details |
| :--- | :--- |
| **Virtualized List Capture** | Works around Microsoft Teams' virtualized transcript DOM (where plain `Ctrl+A` only copies currently rendered lines) by alternating `Ctrl+A` → `Ctrl+C` and downward scrolling (`pyautogui.scroll(-600)`). |
| **Overlap-Aware Deduplication** | `merge_chunks()` computes the longest suffix-prefix overlap between previously accumulated lines and the newest clipboard chunk, plus a 3-line tail-window fallback when Teams includes a static header line, avoiding duplicates without dropping naturally repeated short utterances. |
| **Automatic Stop Detection** | Stops scrolling once `MAX_NO_CHANGE` (`4`) consecutive steps produce either an unchanged clipboard or `0` newly added lines. |
| **Timestamped Output + Clipboard** | Writes UTF-8 output to `transcript_<label>_YYYYMMDD_HHMMSS.txt` (or `transcript_YYYYMMDD_HHMMSS.txt`) in the script directory and copies the merged transcript to the system clipboard. |
| **Zero API / Auth Credentials** | Operates purely through local keyboard/mouse automation on an already-open Teams window — no Microsoft Graph tokens or browser cookies required. |

<a id="en-tutorial"></a>
### Tutorial & Usage

#### 1. Installation
```powershell
git clone https://github.com/Asharuu/teams-transcript-copier.git
cd teams-transcript-copier
pip install -r requirements.txt
```
*(Or install directly: `pip install pyautogui pyperclip`.)*

#### 2. Basic Usage
1. Open the meeting **Transcript** panel in Microsoft Teams (desktop app or browser) and scroll to the **very top**.
2. Run the script from your terminal (optionally pass a label for the filename):
   ```powershell
   # Default output: transcript_YYYYMMDD_HHMMSS.txt
   python copy_transcript.py

   # Labeled output: transcript_kuliah_jarkom_YYYYMMDD_HHMMSS.txt
   python copy_transcript.py kuliah jarkom
   ```
3. During the **5-second countdown** (`START_DELAY = 5`):
   - Click **once** inside the Teams transcript text area so it receives keyboard focus.
   - Keep your mouse cursor hovering over the transcript panel so scroll events target the transcript list.
4. Wait while the script copies, merges, and scrolls until it prints `Sudah mencapai akhir transkrip.` and saves the `.txt` file.

#### 3. Emergency Stop (Failsafe)
- **Mouse failsafe**: Move the cursor sharply to the **top-left corner (`0, 0`)** of the screen (`pyautogui.FAILSAFE = True`).
- **Keyboard interrupt**: Press `Ctrl+C` in the terminal.
- Partial transcripts already collected before aborting are still saved to disk and copied to the clipboard.

<a id="en-config"></a>
### Configuration & Failsafe

All tuning constants live at the top of [copy_transcript.py](copy_transcript.py):

| Constant | Default | Purpose |
| :--- | :--- | :--- |
| `SCROLL_AMOUNT` | `-600` | Scroll wheel units per step (negative scrolls down; decrease magnitude if lines are skipped). |
| `SCROLL_DELAY` | `0.7` | Pause in seconds after scrolling so Teams' virtualized list finishes rendering new lines. |
| `MAX_NO_CHANGE` | `4` | Consecutive steps with no new lines before automatically stopping. |
| `START_DELAY` | `5` | Countdown seconds before automation starts so you can focus the Teams window. |
| `pyautogui.FAILSAFE` | `True` | Aborts immediately when the pointer hits the top-left screen corner. |

<a id="en-architecture"></a>
### Architecture & Chunk Merging

```text
teams-transcript-copier/
├── copy_transcript.py    # Complete CLI script: countdown, hotkey capture, merge_chunks(), scroll loop, export
├── requirements.txt      # pyautogui, pyperclip
└── .gitignore            # Excludes transcript*.txt outputs, __pycache__/, and virtual environments
```

How `merge_chunks(accumulated, new_lines)` prevents duplicate or lost lines:
1. **Exact suffix-prefix match**: Checks `k` from `min(len(accumulated), len(new_lines))` down to `1` for `accumulated[-k:] == new_lines[:k]` and appends only `new_lines[k:]`.
2. **Static header fallback**: If Teams injects a fixed header banner at the top of each copy, searches `new_lines` for the last 3 lines of `accumulated` (`tail_window`) and appends everything after that match.
3. **Gap fallback**: If scroll distance exceeded the viewport height (zero overlap), appends `new_lines` separated by a blank line instead of discarding text.

<a id="en-faq"></a>
### FAQ

- **Why are some lines missing between scrolls?**
  `SCROLL_AMOUNT = -600` may jump more than one viewport height on smaller windows, or `SCROLL_DELAY = 0.7` may be too fast for slow rendering. Try `SCROLL_AMOUNT = -350` and `SCROLL_DELAY = 1.0`.
- **Does this work on macOS?**
  `copy_transcript.py` sends `pyautogui.hotkey("ctrl", "a")` and `("ctrl", "c")`, which are Windows/Linux shortcuts. On macOS, change `"ctrl"` to `"command"` in [copy_transcript.py](copy_transcript.py).
- **Will my saved transcripts be committed to Git accidentally?**
  No — `transcript*.txt` is listed in [.gitignore](.gitignore), so output files stay strictly local.

---

<a id="bahasa-indonesia"></a>
## Bahasa Indonesia

**[Fitur Utama](#id-fitur) · [Tutorial](#id-tutorial) · [Konfigurasi & Failsafe](#id-konfigurasi) · [Arsitektur](#id-arsitektur) · [FAQ](#id-faq)**

<a id="id-fitur"></a>
### Fitur Utama

| Kategori | Detail Teknis |
| :--- | :--- |
| **Menangani Virtualized List Teams** | Mengatasi keterbatasan DOM *virtual list* Microsoft Teams (di mana `Ctrl+A` biasa hanya menyalin teks yang terlihat di layar) dengan siklus `Ctrl+A` → `Ctrl+C` dan scroll ke bawah (`pyautogui.scroll(-600)`). |
| **Penggabungan Anti-Duplikat Berbasis Overlap** | `merge_chunks()` mencari irisan terpanjang antara akhiran hasil sebelumnya dan awalan potongan clipboard baru, ditambah fallback jendela 3 baris terakhir bila ada header statis, sehingga kalimat pendek yang memang berulang tidak ikut terhapus. |
| **Deteksi Akhir Otomatis** | Berhenti otomatis setelah `MAX_NO_CHANGE` (`4`) kali scroll berturut-turut tanpa perubahan clipboard atau tanpa baris baru. |
| **File Output Bertimestamp + Clipboard** | Menyimpan hasil UTF-8 ke `transcript_<label>_YYYYMMDD_HHMMSS.txt` (atau `transcript_YYYYMMDD_HHMMSS.txt`) di folder skrip sekaligus menyalin teks lengkap ke clipboard. |
| **Tanpa Token API / Login Tambahan** | Berjalan sepenuhnya lewat otomasi input lokal pada jendela Teams yang sudah terbuka — tanpa kredensial Microsoft Graph maupun cookie browser. |

<a id="id-tutorial"></a>
### Tutorial & Cara Penggunaan

#### 1. Instalasi
```powershell
git clone https://github.com/Asharuu/teams-transcript-copier.git
cd teams-transcript-copier
pip install -r requirements.txt
```
*(Atau pasang langsung: `pip install pyautogui pyperclip`.)*

#### 2. Langkah Penggunaan
1. Buka tab **Transcript** di Microsoft Teams (aplikasi desktop maupun browser) lalu scroll ke bagian **paling atas**.
2. Jalankan skrip di terminal (opsional tambahkan label nama berkas sebagai argumen):
   ```powershell
   # Output default: transcript_YYYYMMDD_HHMMSS.txt
   python copy_transcript.py

   # Output dengan label: transcript_kuliah_jarkom_YYYYMMDD_HHMMSS.txt
   python copy_transcript.py kuliah jarkom
   ```
3. Selama **hitung mundur 5 detik** (`START_DELAY = 5`):
   - Klik **sekali** di dalam area teks transkrip Teams agar fokus keyboard masuk ke panel transkrip.
   - Biarkan kursor mouse tetap berada di atas area transkrip agar perintah scroll mengarah ke daftar transkrip.
4. Tunggu hingga muncul `Sudah mencapai akhir transkrip.` — berkas `.txt` langsung tersimpan dan tersalin ke clipboard.

#### 3. Berhenti Darurat (Failsafe)
- **Failsafe mouse**: Geser kursor mouse ke **pojok kiri atas layar (`0, 0`)** kapan saja (`pyautogui.FAILSAFE = True`).
- **Keyboard interrupt**: Tekan `Ctrl+C` di terminal.
- Teks yang sudah terkumpul sebelum berhenti tetap disimpan ke file `.txt` dan clipboard.

<a id="id-konfigurasi"></a>
### Konfigurasi & Failsafe

Konstanta yang dapat disesuaikan berada di bagian atas [copy_transcript.py](copy_transcript.py):

| Konstanta | Default | Fungsi |
| :--- | :--- | :--- |
| `SCROLL_AMOUNT` | `-600` | Jarak scroll per langkah (negatif = ke bawah; kecilkan nilainya jika ada baris terlewat). |
| `SCROLL_DELAY` | `0.7` | Jeda dalam detik setelah scroll agar *virtual list* Teams selesai merender teks baru. |
| `MAX_NO_CHANGE` | `4` | Jumlah langkah berturut-turut tanpa teks baru sebelum berhenti otomatis. |
| `START_DELAY` | `5` | Hitung mundur (detik) sebelum mulai menyalin agar kamu sempat klik panel Teams. |
| `pyautogui.FAILSAFE` | `True` | Menghentikan skrip seketika jika kursor digeser ke pojok kiri atas layar. |

<a id="id-arsitektur"></a>
### Arsitektur & Penggabungan Potongan

```text
teams-transcript-copier/
├── copy_transcript.py    # Skrip CLI tunggal: countdown, hotkey copy, merge_chunks(), loop scroll, ekspor
├── requirements.txt      # pyautogui, pyperclip
└── .gitignore            # Mengecualikan hasil transcript*.txt, __pycache__/, dan virtualenv
```

Cara kerja `merge_chunks(accumulated, new_lines)`:
1. **Pencocokan overlap akhiran–awalan**: Mengecek nilai `k` dari `min(len(accumulated), len(new_lines))` turun ke `1` untuk mencari `accumulated[-k:] == new_lines[:k]`, lalu hanya menambahkan `new_lines[k:]`.
2. **Fallback header statis**: Jika Teams menyertakan baris header tetap di awal setiap salinan, fungsi mencari posisi 3 baris terakhir `accumulated` (`tail_window`) di dalam `new_lines` dan mengambil sisa baris setelahnya.
3. **Fallback tanpa irisan**: Jika jarak scroll melompati tinggi layar (tidak ada overlap), seluruh `new_lines` tetap ditambahkan dengan pemisah baris kosong agar tidak ada teks yang hilang.

<a id="id-faq"></a>
### FAQ

- **Kenapa ada bagian transkrip yang terlewat saat scroll?**
  Nilai `SCROLL_AMOUNT = -600` mungkin terlalu jauh untuk ukuran jendela Teams kamu, atau `SCROLL_DELAY = 0.7` terlalu cepat. Coba ubah ke `SCROLL_AMOUNT = -350` dan `SCROLL_DELAY = 1.0`.
- **Apakah bisa dijalankan di macOS?**
  `copy_transcript.py` menggunakan shortcut Windows/Linux (`pyautogui.hotkey("ctrl", "a")` dan `("ctrl", "c")`). Untuk macOS, ubah `"ctrl"` menjadi `"command"` di [copy_transcript.py](copy_transcript.py).
- **Apakah file transkrip saya aman agar tidak ikut ter-commit ke Git?**
  Ya — pola `transcript*.txt` sudah dikecualikan di [.gitignore](.gitignore), sehingga seluruh hasil transkrip hanya tersimpan lokal.

---

<p align="center"><em>“Scroll once, merge cleanly, keep the whole meeting transcript.”</em></p>
