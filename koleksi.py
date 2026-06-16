# koleksi.py
from __future__ import annotations
from typing import Optional, Iterator
from tugas import Tugas
from state_machine import State
from kategori import Kategori
from exceptions import TugasTidakDitemukan


class DaftarTugas:
    """
    Laci penyimpanan semua tugas.
    Bisa diiterasi, dihitung, dicari, dan digabung.
    """

    def __init__(self, nama: str = "Daftar Tugas"):
        self._nama = nama
        self._tugas: list[Tugas] = []

    @property
    def nama(self) -> str:
        return self._nama

    # ── dunder methods wajib ──

    def __len__(self) -> int:
        """len(daftar) → jumlah tugas."""
        return len(self._tugas)

    def __iter__(self) -> Iterator[Tugas]:
        """for tugas in daftar → bisa diiterasi."""
        return iter(self._tugas)

    def __contains__(self, tugas: Tugas) -> bool:
        """tugas in daftar → cek apakah ada."""
        return tugas in self._tugas

    def __getitem__(self, index: int) -> Tugas:
        """daftar[0] → akses via index."""
        return self._tugas[index]

    def __add__(self, other: DaftarTugas) -> DaftarTugas:
        """daftar1 + daftar2 → gabungkan dua daftar."""
        gabungan = DaftarTugas(f"{self._nama} + {other._nama}")
        gabungan._tugas = self._tugas + other._tugas
        return gabungan

    def __iadd__(self, tugas: Tugas) -> DaftarTugas:
        """daftar += tugas → tambah satu tugas."""
        self.tambah(tugas)
        return self

    def __str__(self) -> str:
        return f"DaftarTugas('{self._nama}', {len(self)} tugas)"

    def __repr__(self) -> str:
        return f"DaftarTugas(nama='{self._nama}')"

    # ── method utama ──

    def tambah(self, tugas: Tugas):
        """Tambah tugas ke daftar."""
        self._tugas.append(tugas)

    def hapus(self, id_tugas: str):
        """Hapus tugas berdasarkan ID."""
        tugas = self.cari_by_id(id_tugas)
        self._tugas.remove(tugas)

    def cari_by_id(self, id_tugas: str) -> Tugas:
        """Cari tugas berdasarkan ID, error kalau tidak ketemu."""
        for t in self._tugas:
            if t.id == id_tugas:
                return t
        raise TugasTidakDitemukan(f"Tugas dengan ID '{id_tugas}' tidak ditemukan!")

    def cari_by_nama(self, kata_kunci: str) -> list[Tugas]:
        """Cari tugas yang namanya mengandung kata kunci."""
        kata = kata_kunci.lower()
        return [t for t in self._tugas if kata in t.nama.lower()]

    # ── filter ──

    def filter_kategori(self, kategori: Kategori) -> list[Tugas]:
        """Ambil tugas berdasarkan kategori."""
        return [t for t in self._tugas if t.kategori == kategori]

    def filter_state(self, state: State) -> list[Tugas]:
        """Ambil tugas berdasarkan status."""
        return [t for t in self._tugas if t.state == state]

    def tugas_mendesak(self, maks_hari: int = 3) -> list[Tugas]:
        """Ambil tugas yang deadlinenya <= maks_hari hari lagi."""
        hasil = []
        for t in self._tugas:
            if t.sisa_hari is not None and 0 <= t.sisa_hari <= maks_hari:
                hasil.append(t)
        return hasil

    def urutkan_by_prioritas(self) -> list[Tugas]:
        """Urutkan tugas dari yang paling mendesak."""
        return sorted(self._tugas, reverse=True)

    def ringkasan(self) -> str:
        """Tampilkan ringkasan jumlah tugas per status."""
        total = len(self)
        selesai = len(self.filter_state(State.SELESAI))
        berjalan = len(self.filter_state(State.SEDANG_DIKERJAKAN))
        baru = len(self.filter_state(State.BARU))
        ditunda = len(self.filter_state(State.DITUNDA))
        return (
            f"📋 {self._nama}\n"
            f"  Total    : {total}\n"
            f"  Baru     : {baru}\n"
            f"  Berjalan : {berjalan}\n"
            f"  Ditunda  : {ditunda}\n"
            f"  Selesai  : {selesai}"
        )