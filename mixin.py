# mixin.py
from datetime import datetime
from exceptions import ValidasiError

class LogMixin:
    """Kemampuan mencatat aktivitas."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._log = []  # tempat simpan catatan

    def catat(self, pesan: str):
        """Tulis satu baris catatan."""
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._log.append(f"[{waktu}] {pesan}")

    @property
    def riwayat(self) -> list:
        """Lihat semua catatan."""
        return self._log.copy()


class ValidasiMixin:
    """Kemampuan memeriksa input."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def cek_tidak_kosong(self, nilai: str, nama: str):
        """Pastikan teks tidak kosong."""
        if not nilai or not nilai.strip():
            raise ValidasiError(f"{nama} tidak boleh kosong!")

    def cek_tanggal(self, nilai):
        """Pastikan tanggal ada isinya."""
        if nilai is None:
            raise ValidasiError("Tanggal tidak boleh kosong!")