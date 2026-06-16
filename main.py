# main.py
import os
from datetime import datetime, timedelta
from facade import AppFacade

app = AppFacade()


def bersihkan_layar():
    os.system('cls' if os.name == 'nt' else 'clear')


def tampilkan_menu():
    print("\n" + "=" * 40)
    print("      📝 APLIKASI TO-DO LIST")
    print("=" * 40)
    print("1. Tambah tugas")
    print("2. Lihat semua tugas")
    print("3. Lihat detail tugas")
    print("4. Mulai tugas")
    print("5. Selesaikan tugas")
    print("6. Tunda tugas")
    print("7. Hapus tugas")
    print("8. Cari tugas")
    print("9. Lihat tugas mendesak")
    print("0. Keluar")
    print("=" * 40)


def input_deadline():
    """Minta input deadline dari pengguna."""
    pilih = input("Punya deadline? (y/n): ").strip().lower()
    if pilih != 'y':
        return None
    try:
        tgl = input("Masukkan deadline (DD/MM/YYYY): ").strip()
        return datetime.strptime(tgl, "%d/%m/%Y")
    except ValueError:
        print("⚠️  Format tanggal salah, deadline tidak diset.")
        return None


def menu_tambah():
    print("\n── Tambah Tugas Baru ──")
    nama = input("Judul tugas: ").strip()
    if not nama:
        print("❌ Judul tidak boleh kosong!")
        return

    print("Prioritas: 1=Rendah  2=Sedang  3=Tinggi")
    try:
        prioritas = int(input("Pilih prioritas (1-3): ").strip())
    except ValueError:
        prioritas = 1

    print("Kategori: kerja / pribadi / belajar / kesehatan")
    kategori = input("Pilih kategori: ").strip().lower() or "pribadi"

    deadline = input_deadline()
    deskripsi = input("Deskripsi (opsional): ").strip()

    try:
        t = app.tambah_tugas(
            nama=nama,
            prioritas=prioritas,
            kategori=kategori,
            deadline=deadline,
            deskripsi=deskripsi,
        )
        print(f"\n✅ Tugas '{t.nama}' berhasil ditambahkan! (ID: {t.id})")
    except Exception as e:
        print(f"❌ Error: {e}")


def menu_lihat_semua():
    print("\n── Semua Tugas ──")
    app.tampilkan_semua()


def menu_detail():
    print("\n── Detail Tugas ──")
    id_tugas = input("Masukkan ID tugas: ").strip()
    try:
        app.tampilkan_detail(id_tugas)
    except Exception as e:
        print(f"❌ {e}")


def menu_mulai():
    print("\n── Mulai Tugas ──")
    app.tampilkan_semua()
    id_tugas = input("Masukkan ID tugas: ").strip()
    try:
        app.tandai_mulai(id_tugas)
        print("✅ Tugas dimulai!")
    except Exception as e:
        print(f"❌ {e}")


def menu_selesaikan():
    print("\n── Selesaikan Tugas ──")
    app.tampilkan_semua()
    id_tugas = input("Masukkan ID tugas: ").strip()
    try:
        app.tandai_selesai(id_tugas)
        print("✅ Tugas diselesaikan!")
    except Exception as e:
        print(f"❌ {e}")


def menu_tunda():
    print("\n── Tunda Tugas ──")
    app.tampilkan_semua()
    id_tugas = input("Masukkan ID tugas: ").strip()
    try:
        app.tandai_tunda(id_tugas)
        print("✅ Tugas ditunda!")
    except Exception as e:
        print(f"❌ {e}")


def menu_hapus():
    print("\n── Hapus Tugas ──")
    app.tampilkan_semua()
    id_tugas = input("Masukkan ID tugas: ").strip()
    konfirmasi = input("Yakin hapus? (y/n): ").strip().lower()
    if konfirmasi == 'y':
        try:
            app.hapus_tugas(id_tugas)
        except Exception as e:
            print(f"❌ {e}")
    else:
        print("Dibatalkan.")


def menu_cari():
    print("\n── Cari Tugas ──")
    kata = input("Masukkan kata kunci: ").strip()
    app.cari(kata)


def menu_mendesak():
    print("\n── Tugas Mendesak (≤ 3 hari) ──")
    app.tampilkan_mendesak()


def main():
    print("Selamat datang di To-Do List! 👋")

    # Tambah contoh tugas supaya tidak kosong di awal
    app.tambah_tugas("Kerjakan laporan OOP", prioritas=3,
                     kategori="belajar",
                     deadline=datetime.now() + timedelta(days=2))
    app.tambah_tugas("Olahraga pagi", prioritas=2,
                     kategori="kesehatan",
                     deadline=datetime.now() + timedelta(days=1))
    app.tambah_tugas("Belanja mingguan", prioritas=1,
                     kategori="pribadi")

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (0-9): ").strip()

        if pilihan == "1":
            menu_tambah()
        elif pilihan == "2":
            menu_lihat_semua()
        elif pilihan == "3":
            menu_detail()
        elif pilihan == "4":
            menu_mulai()
        elif pilihan == "5":
            menu_selesaikan()
        elif pilihan == "6":
            menu_tunda()
        elif pilihan == "7":
            menu_hapus()
        elif pilihan == "8":
            menu_cari()
        elif pilihan == "9":
            menu_mendesak()
        elif pilihan == "0":
            print("\nSampai jumpa! 👋")
            break
        else:
            print("⚠️  Pilihan tidak valid, coba lagi!")

        input("\nTekan Enter untuk lanjut...")


if __name__ == "__main__":
    main()