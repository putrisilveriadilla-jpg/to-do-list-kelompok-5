# notifikasi.py
from abc import ABC, abstractmethod
from datetime import datetime
from tugas import Tugas


# ── KONTRAK (ABC) ──
class NotifikasiABC(ABC):
    """Kontrak dasar semua jenis notifikasi."""

    @abstractmethod
    def kirim(self, pesan: str, tugas: Tugas) -> None:
        pass


# ── JENIS 1: Tampil di layar ──
class NotifikasiKonsol(NotifikasiABC):
    """Tampilkan notifikasi di terminal."""

    def kirim(self, pesan: str, tugas: Tugas) -> None:
        waktu = datetime.now().strftime("%H:%M")
        print(f"[{waktu}] 🔔 {pesan} → {tugas.nama}")


# ── JENIS 2: Simpan ke file ──
class NotifikasiFile(NotifikasiABC):
    """Simpan notifikasi ke file log."""

    def __init__(self, nama_file: str = "notifikasi.log"):
        self._nama_file = nama_file

    def kirim(self, pesan: str, tugas: Tugas) -> None:
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(self._nama_file, "a", encoding="utf-8") as f:
            f.write(f"[{waktu}] {pesan} → {tugas.nama}\n")


# ── JENIS 3: Ringkasan ──
class NotifikasiRingkasan(NotifikasiABC):
    """Kumpulkan notifikasi, tampilkan sebagai ringkasan."""

    def __init__(self):
        self._log = []

    def kirim(self, pesan: str, tugas: Tugas) -> None:
        self._log.append(f"• {tugas.nama}: {pesan}")

    def tampilkan_ringkasan(self) -> str:
        if not self._log:
            return "Tidak ada notifikasi."
        return "📋 Ringkasan Notifikasi:\n" + "\n".join(self._log)


# ── MANAJER: kirim ke semua sekaligus ──
class ManajerNotifikasi:
    """
    Kirim notifikasi ke semua kanal sekaligus.
    Mau tambah kanal baru? Tinggal tambah ke list, beres!
    """

    def __init__(self):
        self._kanal: list[NotifikasiABC] = []

    def tambah_kanal(self, kanal: NotifikasiABC):
        self._kanal.append(kanal)

    def broadcast(self, pesan: str, tugas: Tugas):
        for kanal in self._kanal:
            kanal.kirim(pesan, tugas)
        