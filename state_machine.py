# state_machine.py
from enum import Enum
from datetime import datetime
from exceptions import StateError


class State(Enum):
    """Semua kemungkinan status sebuah tugas."""
    BARU = "Baru"
    SEDANG_DIKERJAKAN = "Sedang Dikerjakan"
    DITUNDA = "Ditunda"
    SELESAI = "Selesai"
    DIBATALKAN = "Dibatalkan"


# Aturan: dari state A, boleh pindah ke state mana saja?
TRANSISI_VALID = {
    State.BARU: {State.SEDANG_DIKERJAKAN, State.DIBATALKAN},
    State.SEDANG_DIKERJAKAN: {State.SELESAI, State.DITUNDA, State.DIBATALKAN},
    State.DITUNDA: {State.SEDANG_DIKERJAKAN, State.DIBATALKAN},
    State.SELESAI: set(),       # sudah selesai, tidak bisa kemana-mana
    State.DIBATALKAN: set(),    # sudah dibatalkan, tidak bisa kemana-mana
}


class StateMachine:
    """
    Mesin status untuk tugas.
    Tugasnya: melacak status sekarang dan mencatat riwayat perubahan.
    """

    def __init__(self):
        self._state = State.BARU
        self._riwayat = []
        self._catat_perubahan(None, State.BARU)

    def _catat_perubahan(self, dari: State, ke: State):
        """Simpan catatan kapan status berubah."""
        self._riwayat.append({
            "dari": dari.value if dari else "-",
            "ke": ke.value,
            "waktu": datetime.now().strftime("%Y-%m-%d %H:%M")
        })

    def transisi(self, state_baru: State):
        """
        Pindah ke status baru.
        Kalau tidak boleh, lempar StateError.
        """
        boleh_pindah = TRANSISI_VALID[self._state]

        if state_baru not in boleh_pindah:
            raise StateError(
                f"Tidak bisa pindah dari '{self._state.value}' "
                f"ke '{state_baru.value}'!"
            )

        self._catat_perubahan(self._state, state_baru)
        self._state = state_baru

    @property
    def state(self) -> State:
        """Status sekarang."""
        return self._state

    @property
    def riwayat(self) -> list:
        """Semua riwayat perubahan status."""
        return self._riwayat.copy()

    def __str__(self) -> str:
        return self._state.value