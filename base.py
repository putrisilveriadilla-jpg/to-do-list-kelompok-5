# base.py
from abc import ABC, abstractmethod
from datetime import datetime
import uuid
from mixin import LogMixin, ValidasiMixin

class ItemDasar(ABC, LogMixin, ValidasiMixin):
    """
    Kontrak dasar untuk semua item di aplikasi.
    Siapapun yang turunan kelas ini WAJIB bikin:
    - tampilkan_info()
    - hitung_skor()
    """

    def __init__(self, nama: str, **kwargs):
        super().__init__(**kwargs)
        self._id = str(uuid.uuid4())[:8]  # id unik otomatis
        self._nama = nama
        self._dibuat_pada = datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def dibuat_pada(self) -> datetime:
        return self._dibuat_pada

    @abstractmethod
    def tampilkan_info(self) -> str:
        """Wajib diisi oleh kelas turunan."""
        pass

    @abstractmethod
    def hitung_skor(self) -> int:
        """Wajib diisi oleh kelas turunan."""
        pass