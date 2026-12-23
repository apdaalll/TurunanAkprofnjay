
import os
import shutil
import mysql.connector

# Lokasi folder aplikasi dan aplot
folder_aplikasi = os.path.dirname(os.path.abspath(__file__))
folder_aplot = os.path.join(folder_aplikasi, "aplot")

# Koneksi database
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor()

# Materi yang akan dimigrasikan
id_materi_migrasi = [3, 4, 5]

# Menyimpan daftar file yang berhasil disalin
file_disalin = []

try:
    for id_materi in id_materi_migrasi:

        # Mengambil data materi dan mata kuliah
        sql = """
        SELECT
            m.id_materi,
            m.angkatan,
            m.nama_file,
            mk.nama_mk,
            mk.semester
        FROM materi m
        JOIN mata_kuliah mk ON m.id_mk = mk.id_mk
        WHERE m.id_materi = %s
        """

        cursor.execute(sql, (id_materi,))
        data = cursor.fetchone()

        if data is None:
            raise Exception(f"Materi ID {id_materi} tidak ditemukan")

        id_materi, angkatan, nama_file, nama_mk, semester = data

        # Mencari file lama berdasarkan nama_file di database
        nama_dasar = os.path.splitext(nama_file)[0]

        file_lama = None

        for file in os.listdir(folder_aplot):
            lokasi = os.path.join(folder_aplot, file)

            if os.path.isfile(lokasi):
                nama_file_lama = os.path.splitext(file)[0]

                if nama_file_lama == nama_dasar:
                    file_lama = lokasi
                    break

        if file_lama is None:
            raise FileNotFoundError(
                f"PDF untuk materi ID {id_materi} tidak ditemukan: {nama_file}"
            )

        # Membuat folder tujuan
        folder_tujuan = os.path.join(
            folder_aplot,
            str(angkatan),
            f"Semester {semester}",
            nama_mk
        )

        os.makedirs(folder_tujuan, exist_ok=True)

        # Menentukan lokasi file baru
        nama_file_baru = os.path.basename(file_lama)
        lokasi_baru = os.path.join(folder_tujuan, nama_file_baru)

        if os.path.exists(lokasi_baru):
            raise FileExistsError(
                f"File tujuan sudah ada: {lokasi_baru}"
            )

        # Menyalin file, belum menghapus file lama
        shutil.copy2(file_lama, lokasi_baru)

        file_disalin.append((file_lama, lokasi_baru))

        # Mengubah informasi file di database
        lokasi_rel = os.path.relpath(
            lokasi_baru,
            folder_aplikasi
        ).replace("\\", "/")

        sql_update = """
        UPDATE materi
        SET nama_file = %s, lokasi_file = %s
        WHERE id_materi = %s
        """

        cursor.execute(
            sql_update,
            (nama_file_baru, lokasi_rel, id_materi)
        )

        print(f"Materi ID {id_materi} berhasil diproses")

    # Menyimpan seluruh perubahan database
    db.commit()

    print("\nMigrasi berhasil!")
    print("File lama masih dipertahankan untuk sementara.")

except Exception as e:

    db.rollback()

    # Menghapus salinan baru jika migrasi gagal
    for file_lama, lokasi_baru in file_disalin:
        if os.path.exists(lokasi_baru):
            os.remove(lokasi_baru)

    print(f"\nMigrasi gagal: {e}")
    print("Perubahan database dibatalkan.")

finally:
    cursor.close()
    db.close()
