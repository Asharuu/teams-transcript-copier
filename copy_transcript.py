import sys
import time
from datetime import datetime
from pathlib import Path
import pyautogui
import pyperclip

# Keamanan: geser mouse ke pojok kiri atas layar kapan saja untuk menghentikan script
pyautogui.FAILSAFE = True

OUTPUT_DIR = Path(__file__).resolve().parent
SCROLL_AMOUNT = -600      # Negatif = scroll ke bawah (sesuaikan jika terlalu cepat/lambat)
SCROLL_DELAY = 0.7        # Jeda (detik) agar virtual list Teams sempat me-render teks baru
MAX_NO_CHANGE = 4         # Berhenti otomatis jika 4x scroll tidak ada teks baru
START_DELAY = 5           # Hitung mundur sebelum script mulai


def build_output_path() -> Path:
    """Membuat nama file unik dengan timestamp (+ label opsional dari argumen CLI)."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if len(sys.argv) > 1:
        raw_label = "_".join(sys.argv[1:])
        safe_label = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in raw_label).strip("_")
        filename = f"transcript_{safe_label}_{timestamp}.txt" if safe_label else f"transcript_{timestamp}.txt"
    else:
        filename = f"transcript_{timestamp}.txt"
    return OUTPUT_DIR / filename


def normalize_lines(text: str) -> list[str]:
    """Memecah teks clipboard menjadi list baris bersih."""
    return [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]


def merge_chunks(accumulated: list[str], new_lines: list[str]) -> tuple[list[str], int]:
    """
    Menggabungkan potongan transkrip baru ke hasil sebelumnya dengan
    mencocokkan overlap (akhiran accumulated == awalan new_lines)
    agar tidak ada duplikasi tanpa menghapus kalimat pendek yang memang berulang.
    """
    if not new_lines:
        return accumulated, 0

    if not accumulated:
        return list(new_lines), len(new_lines)

    # Cari overlap terpanjang antara akhiran accumulated dan awalan new_lines
    max_k = min(len(accumulated), len(new_lines))
    for k in range(max_k, 0, -1):
        if accumulated[-k:] == new_lines[:k]:
            added = new_lines[k:]
            return accumulated + added, len(added)

    # Fallback: jika ada header statis (mis. "AI generated content...") yang ikut ter-copy
    # di awal setiap chunk, coba cari posisi kemunculan baris terakhir accumulated di new_lines
    tail_window = accumulated[-3:] if len(accumulated) >= 3 else accumulated
    for i in range(len(new_lines) - len(tail_window) + 1):
        if new_lines[i : i + len(tail_window)] == tail_window:
            added = new_lines[i + len(tail_window) :]
            return accumulated + added, len(added)

    # Jika sama sekali tidak ada overlap (scroll terlalu jauh), tetap tambahkan
    return accumulated + [""] + new_lines, len(new_lines)


def main() -> None:
    print("=== Auto Copy Transcript Microsoft Teams ===")
    print("Langkah sebelum mulai:")
    print("1. Buka tab Transcript di Teams dan scroll ke paling ATAS.")
    print("2. Klik sekali di dalam area teks transkrip.")
    print("3. Biarkan kursor mouse tetap berada di atas area transkrip.")
    print("   (Geser mouse ke pojok kiri atas layar kapan saja untuk berhenti darurat)\n")

    for i in range(START_DELAY, 0, -1):
        print(f"Mulai dalam {i} detik...")
        time.sleep(1)

    print("Mulai menyalin transkrip...\n")

    accumulated: list[str] = []
    prev_raw = ""
    no_change_count = 0
    step = 0

    try:
        while True:
            step += 1

            # Bersihkan clipboard lalu lakukan Ctrl+A dan Ctrl+C pada area transkrip
            pyperclip.copy("")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.25)

            current_raw = pyperclip.paste().strip()

            if not current_raw or current_raw == prev_raw:
                no_change_count += 1
                print(f"[Step {step}] Tidak ada perubahan ({no_change_count}/{MAX_NO_CHANGE})")
                if no_change_count >= MAX_NO_CHANGE:
                    print("\nSudah mencapai akhir transkrip.")
                    break
            else:
                new_lines = normalize_lines(current_raw)
                accumulated, added_count = merge_chunks(accumulated, new_lines)
                prev_raw = current_raw

                if added_count == 0:
                    no_change_count += 1
                    print(f"[Step {step}] Teks sudah ada ({no_change_count}/{MAX_NO_CHANGE})")
                    if no_change_count >= MAX_NO_CHANGE:
                        print("\nSudah mencapai akhir transkrip.")
                        break
                else:
                    no_change_count = 0
                    print(f"[Step {step}] +{added_count} baris baru (total: {len(accumulated)} baris)")

            # Scroll ke bawah di posisi kursor saat ini
            pyautogui.scroll(SCROLL_AMOUNT)
            time.sleep(SCROLL_DELAY)

    except KeyboardInterrupt:
        print("\nDihentikan oleh pengguna (Ctrl+C).")
    except pyautogui.FailSafeException:
        print("\nDihentikan oleh failsafe (kursor di pojok kiri atas).")

    full_text = "\n".join(accumulated).strip()

    if full_text:
        output_path = build_output_path()
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(full_text + "\n")
        pyperclip.copy(full_text)
        print(f"\nSelesai! Total {len(accumulated)} baris disimpan ke '{output_path.name}' dan disalin ke clipboard.")
    else:
        print("\nTidak ada teks yang berhasil disalin. Pastikan fokus klik berada di dalam panel transkrip.")


if __name__ == "__main__":
    main()
