# exceptions.py

class AppError(Exception):
    """Induk semua error di aplikasi ini."""
    pass

class TugasTidakDitemukan(AppError):
    """Dipakai kalau tugas yang dicari tidak ada."""
    pass

class StateError(AppError):
    """Dipakai kalau status tugas tidak bisa dipindah."""
    pass

class ValidasiError(AppError):
    """Dipakai kalau input pengguna tidak valid."""
    pass