# facade.py
from datetime import datetime
from typing import Optional

from tugas import Tugas, TugasBerulang, TugasProyek
from koleksi import DaftarTugas
from kategori import Kategori, KERJA, PRIBADI, BELAJAR, KESEHATAN
from state_machine import State
from notifikasi import ManajerNotifikasi, NotifikasiKonsol, NotifikasiFile
from exceptions import TugasTidakDitemukan, ValidasiError


class AppFacade:
    """
    Remote control utama aplikasi To-Do List.
    Sembunyikan semua kerumitan di balik method yang simpel.
    """

    def __init__(self):
        self._daftar = DaftarTugas("Tugas Saya")
        self._notif = ManajerNotifikasi()
        self._notif.tambah_kanal(NotifikasiKonsol())
        self._notif.tambah_kanal(NotifikasiFile())
        self._kategori = {
            "kerja": KERJA,
            "pribadi": PRIBADI,
            "belajar": BELAJAR,
            "kesehatan": KESEHATAN,
        }

    # ── CRUD ──

    def tambah_tugas(
        self,
        nama: str,
        prioritas: int = 1,
        kategori: str = "pribadi",
        deadline: Optional[datetime] = None,
        deskripsi: str = "",
    ) -> Tugas:
        kat = self._kategori.get(kategori.lower(), PRIBADI)
        t = Tugas(
            nama=nama,
            prioritas=prioritas,
            kategori=kat,
            deadline=deadline,
            deskripsi=deskripsi,
        )
        self._daftar.tambah(t)
        self._notif.broadcast("Tugas baru ditambahkan", t)
        return t

    def hapus_tugas(self, id_tugas: str):
        tugas = self._daftar.cari_by_id(id_tugas)
        self._daftar.hapus(id_tugas)
        print(f"✅ Tugas '{tugas.nama}' dihapus.")

    def tandai_mulai(self, id_tugas: str):
        tugas = self._daftar.cari_by_id(id_tugas)
        tugas.mulai()
        self._notif.broadcast("Tugas dimulai", tugas)

    def tandai_selesai(self, id_tugas: str):
        tugas = self._daftar.cari_by_id(id_tugas)
        tugas.selesaikan()
        self._notif.broadcast("Tugas selesai! 🎉", tugas)

    def tandai_tunda(self, id_tugas: str):
        tugas = self._daftar.cari_by_id(id_tugas)
        tugas.tunda()
        self._notif.broadcast("Tugas ditunda", tugas)

    # ── TAMPILAN ──

    def tampilkan_semua(self):
        if len(self._daftar) == 0:
            print("📭 Belum ada tugas.")
            return
        print(self._daftar.ringkasan())
        print()
        for t in self._daftar.urutkan_by_prioritas():
            print(f"[{t.id}] {format(t, 'singkat')}")

    def tampilkan_detail(self, id_tugas: str):
        tugas = self._daftar.cari_by_id(id_tugas)
        print(tugas.tampilkan_info())

    def tampilkan_mendesak(self):
        mendesak = self._daftar.tugas_mendesak(3)
        if not mendesak:
            print("✅ Tidak ada tugas mendesak!")
            return
        print(f"⚠️  {len(mendesak)} tugas mendesak:")
        for t in mendesak:
            print(f"  {format(t, 'singkat')} — sisa {t.sisa_hari} hari")

    def cari(self, kata_kunci: str):
        hasil = self._daftar.cari_by_nama(kata_kunci)
        if not hasil:
            print(f"Tidak ada tugas dengan kata '{kata_kunci}'")
            return
        for t in hasil:
            print(format(t, "singkat"))