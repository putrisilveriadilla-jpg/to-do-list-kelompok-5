# tugas.py
from __future__ import annotations
from datetime import datetime, timedelta
from functools import total_ordering
from typing import Optional
import uuid

from base import ItemDasar
from kategori import Kategori, PRIBADI
from state_machine import StateMachine, State
from exceptions import ValidasiError


# ───────────────────────────────
# LEVEL 1
# ───────────────────────────────
@total_ordering
class Tugas(ItemDasar):
    """
    Tugas dasar dalam aplikasi to-do list.
    Punya judul, kategori, prioritas, deadline, dan state machine.

    Contoh:
        t = Tugas("Beli susu", prioritas=2, deadline=datetime(2025,6,1))
    """

    def __init__(
        self,
        nama: str,
        deskripsi: str = "",
        prioritas: int = 1,
        deadline: Optional[datetime] = None,
        kategori: Kategori = PRIBADI,
        **kwargs
    ):
        super().__init__(nama=nama, **kwargs)

        self.cek_tidak_kosong(nama, "Judul tugas")
        if prioritas not in (1, 2, 3):
            raise ValidasiError("Prioritas harus 1 (rendah), 2 (sedang), atau 3 (tinggi)!")

        self._deskripsi = deskripsi
        self._prioritas = prioritas
        self._deadline = deadline
        self._kategori = kategori
        self._state_machine = StateMachine()   # KOMPOSISI: lahir & mati bersama Tugas

        self.catat(f"Tugas '{nama}' dibuat")

    # ── properties ──
    @property
    def deskripsi(self) -> str:
        return self._deskripsi

    @property
    def prioritas(self) -> int:
        return self._prioritas

    @property
    def deadline(self) -> Optional[datetime]:
        return self._deadline

    @property
    def kategori(self) -> Kategori:
        return self._kategori

    @property
    def state(self) -> State:
        return self._state_machine.state

    @property
    def label_prioritas(self) -> str:
        label = {1: "🟢 Rendah", 2: "🟡 Sedang", 3: "🔴 Tinggi"}
        return label[self._prioritas]

    @property
    def sisa_hari(self) -> Optional[int]:
        if self._deadline is None:
            return None
        delta = self._deadline - datetime.now()
        return delta.days

    # ── method aksi (menggerakkan state machine) ──
    def mulai(self):
        self._state_machine.transisi(State.SEDANG_DIKERJAKAN)
        self.catat("Tugas dimulai")

    def tunda(self):
        self._state_machine.transisi(State.DITUNDA)
        self.catat("Tugas ditunda")

    def selesaikan(self):
        self._state_machine.transisi(State.SELESAI)
        self.catat("Tugas diselesaikan")

    def batalkan(self):
        self._state_machine.transisi(State.DIBATALKAN)
        self.catat("Tugas dibatalkan")

    def lanjutkan(self):
        self._state_machine.transisi(State.SEDANG_DIKERJAKAN)
        self.catat("Tugas dilanjutkan")

    # ── wajib diisi (dari ABC) ──
    def tampilkan_info(self) -> str:
        deadline_str = self._deadline.strftime("%d/%m/%Y") if self._deadline else "Tanpa deadline"
        return (
            f"[{self.id}] {self.nama}\n"
            f"  Status   : {self.state.value}\n"
            f"  Prioritas: {self.label_prioritas}\n"
            f"  Kategori : {self._kategori}\n"
            f"  Deadline : {deadline_str}\n"
            f"  Deskripsi: {self._deskripsi or '-'}"
        )

    def hitung_skor(self) -> int:
        """Skor untuk pengurutan — makin tinggi makin mendesak."""
        skor = self._prioritas * 10
        if self._deadline:
            sisa = self.sisa_hari
            if sisa is not None and sisa <= 3:
                skor += 20
            elif sisa is not None and sisa <= 7:
                skor += 10
        return skor

    # ── operator overloading ──
    def __eq__(self, other) -> bool:
        if not isinstance(other, Tugas):
            return False
        return self._id == other._id

    def __lt__(self, other) -> bool:
        if not isinstance(other, Tugas):
            return NotImplemented
        return self.hitung_skor() < other.hitung_skor()

    def __hash__(self) -> int:
        return hash(self._id)

    def __str__(self) -> str:
        return f"Tugas('{self.nama}', {self.state.value})"

    def __repr__(self) -> str:
        return f"Tugas(nama='{self.nama}', prioritas={self._prioritas})"

    def __format__(self, format_spec: str) -> str:
        if format_spec == "singkat":
            return f"[{self.state.value}] {self.nama}"
        elif format_spec == "lengkap":
            return self.tampilkan_info()
        elif format_spec == "skor":
            return f"{self.nama} (skor: {self.hitung_skor()})"
        return str(self)


# ───────────────────────────────
# LEVEL 2
# ───────────────────────────────
class TugasBerulang(Tugas):
    """
    Tugas yang terjadi berulang (misal: olahraga tiap 2 hari).
    Turunan dari Tugas — level 2 hierarki.
    """

    def __init__(self, interval_hari: int = 1, **kwargs):
        super().__init__(**kwargs)

        if interval_hari < 1:
            raise ValidasiError("Interval hari minimal 1!")

        self._interval_hari = interval_hari
        self._pengulangan_ke = 1

    @property
    def interval_hari(self) -> int:
        return self._interval_hari

    def hitung_skor(self) -> int:
        """Tugas berulang dapat bonus skor +5."""
        return super().hitung_skor() + 5

    def buat_pengulangan_berikutnya(self) -> "TugasBerulang":
        """Buat salinan tugas ini untuk pengulangan berikutnya."""
        deadline_baru = None
        if self._deadline:
            deadline_baru = self._deadline + timedelta(days=self._interval_hari)

        tugas_baru = TugasBerulang(
            nama=self.nama,
            deskripsi=self._deskripsi,
            prioritas=self._prioritas,
            deadline=deadline_baru,
            kategori=self._kategori,
            interval_hari=self._interval_hari,
        )
        tugas_baru._pengulangan_ke = self._pengulangan_ke + 1
        return tugas_baru

    def tampilkan_info(self) -> str:
        info_dasar = super().tampilkan_info()
        return (
            f"{info_dasar}\n"
            f"  Berulang : setiap {self._interval_hari} hari "
            f"(ke-{self._pengulangan_ke})"
        )


# ───────────────────────────────
# LEVEL 3
# ───────────────────────────────
class TugasProyek(TugasBerulang):
    """
    Tugas besar yang punya sub-tugas di dalamnya.
    Turunan dari TugasBerulang — level 3 hierarki.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._sub_tugas: list[Tugas] = []   # KOMPOSISI ke-2

    def tambah_sub_tugas(self, tugas: Tugas):
        """Tambahkan sub-tugas ke proyek ini."""
        self._sub_tugas.append(tugas)
        self.catat(f"Sub-tugas '{tugas.nama}' ditambahkan")

    @property
    def progress_persen(self) -> float:
        """Berapa persen sub-tugas yang sudah selesai."""
        if not self._sub_tugas:
            return 0.0
        selesai = sum(1 for t in self._sub_tugas if t.state == State.SELESAI)
        return (selesai / len(self._sub_tugas)) * 100

    def hitung_skor(self) -> int:
        """Proyek dapat bonus skor +10."""
        return super().hitung_skor() + 10

    def tampilkan_info(self) -> str:
        info_dasar = super().tampilkan_info()
        sub_list = "\n".join(
            f"    - {format(t, 'singkat')}" for t in self._sub_tugas
        ) or "    (belum ada sub-tugas)"
        return (
            f"{info_dasar}\n"
            f"  Progress : {self.progress_persen:.0f}%\n"
            f"  Sub-tugas:\n{sub_list}"
        )