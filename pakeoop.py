import os
import mysql.connector
import pandas as pd

class database:

    def __init__(self):
        self.db = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        self.cursor = self.db.cursor()

    #fungsi buat matkul
    #READ mata kulyah (R)
    def tampilin_matkul(self):
        sql = "SELECT * FROM mata_kuliah"
        self.cursor.execute(sql)
        hasil = self.cursor.fetchall()
        return hasil

    #READ materi
    def tampilin_materi(self):
        sql = "SELECT * FROM materi"
        self.cursor.execute(sql)
        hasil = self.cursor.fetchall()
        return hasil   

    #READ soal
    def tampilin_soal(self):
        sql = "SELECT * FROM soal"
        self.cursor.execute(sql)
        hasil = self.cursor.fetchall()
        return hasil     

    #gabungan
    def tampilin_soal_matkul(self):
        sql = """
        SELECT
            soal.id_soal,
            mata_kuliah.nama_mk,
            soal.pertanyaan,
            soal.tingkat_kesulitan
        FROM soal
        JOIN mata_kuliah
        ON soal.id_mk = mata_kuliah.id_mk
        """
        self.cursor.execute(sql)
        hasil = self.cursor.fetchall()
        return hasil

    def tampilin_materi_matkul(self):
        sql = """
        SELECT
            materi.id_materi,
            mata_kuliah.nama_mk,
            materi.judul,
            materi.jenis,
            materi.angkatan
        FROM materi
        JOIN mata_kuliah
        ON materi.id_mk = mata_kuliah.id_mk
        """
        self.cursor.execute(sql)
        hasil = self.cursor.fetchall()
        return hasil
    
    #CREATE (C)
    def tambah_matkul(self, kode, nama, semester):
        sql = """INSERT INTO mata_kuliah(kode_mk, nama_mk, semester) VALUES (%s, %s, %s)"""
        val = (kode, nama, semester)
        self.cursor.execute(sql, val)
        self.db.commit()

    #UPDATE (U)
    def update_matkul(self, id_mk, kode, nama,semester):
        sql = """UPDATE mata_kuliah SET kode_mk = %s, nama_mk = %s, semester = %s WHERE id_mk = %s"""
        val = (kode, nama, semester, id_mk)
        self.cursor.execute(sql, val)
        self.db.commit()

    #DELETE (D)
    def hapus_matkul(self, id_mk):
        sql = """DELETE FROM mata_kuliah WHERE id_mk = %s"""
        val = (id_mk,)
        self.cursor.execute(sql, val)
        self.db.commit()

    #IMPORT data matkul
    def import_matkul(self, dataframe):
        kolom_wajib = ["kode_mk", "nama_mk", "semester"]

        # Memastikan kolom CSV sesuai
        if not all(kolom in dataframe.columns for kolom in kolom_wajib):
            raise ValueError(
                "CSV harus memiliki kolom kode_mk, nama_mk, dan semester"
            )

        if dataframe.empty:
            raise ValueError("file csv tidak punya data")
        
        if dataframe[kolom_wajib].isna().any().any():
            raise ValueError("data csv gaboleh kosong")

        data_import = []

        for _, baris in dataframe.iterrows():
            kode = str(baris["kode_mk"]).strip()
            nama = str(baris["nama_mk"]).strip()

            if not kode or not nama:
                raise ValueError("Kode dan nama mata kuliah gaboleh kosong")

            try:
                semester_float = float(baris["semester"])
                if not semester_float.is_integer() or not 1 <= semester_float <= 8:
                    raise ValueError("Semester harus bilangan bulat positif 1-8")
                semester = int(semester_float)
            except (ValueError, TypeError):
                raise ValueError("Semester harus berupa bilangan bulat positif 1-8")


            data_import.append((kode, nama, semester))

        sql = """
        INSERT INTO mata_kuliah (kode_mk, nama_mk, semester)
        VALUES (%s, %s, %s)
        """

        try:
            self.cursor.executemany(sql, data_import)
            jumlah = self.cursor.rowcount
            self.db.commit()
            return jumlah

        except Exception:
            self.db.rollback()
            raise


    #fungsi buat materi
    def tambah_materi(self, id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file):
        sql = """
        INSERT INTO materi
        (id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        val = (id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file)

        self.cursor.execute(sql, val)
        self.db.commit()

    def update_materi(self, id_materi, id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file):
        sql = """
        UPDATE materi
        SET id_mk = %s, judul =  %s, jenis = %s, deskripsi = %s, angkatan = %s, nama_file = %s, lokasi_file = %s
        WHERE id_materi = %s
        """
        val = (id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file, id_materi)
        self.cursor.execute(sql, val)
        self.db.commit()

    def hapus_materi(self, id_materi):
        sql = """DELETE FROM materi WHERE id_materi = %s"""
        val = (id_materi,)
        self.cursor.execute(sql, val)
        self.db.commit()

    
    def import_materi(self, dataframe):
        kolom_wajib = [
            "id_mk",
            "judul",
            "jenis",
            "deskripsi",
            "angkatan",
            "nama_file",
            "lokasi_file"
        ]

        # Memeriksa kelengkapan kolom
        for kolom in kolom_wajib:
            if kolom not in dataframe.columns:
                raise ValueError(f"Kolom {kolom} tidak ditemukan!")

        if dataframe.empty:
            raise ValueError("Data CSV kosong!")

        # Mengambil data materi yang sudah ada di database
        self.cursor.execute("""
            SELECT id_mk, judul, jenis, angkatan
            FROM materi
        """)

        data_lama = set()

        for baris in self.cursor.fetchall():
            data_lama.add((
                int(baris[0]),
                str(baris[1]).strip(),
                str(baris[2]).strip(),
                str(baris[3]).strip()
            ))

        data_baru = []
        jumlah_duplikat = 0

        for _, baris in dataframe.iterrows():

            # Memeriksa kolom wajib, kecuali deskripsi
            kolom_periksa = [
                "id_mk", "judul", "jenis", "angkatan"
            ]

            if baris[kolom_periksa].isna().any():
                raise ValueError("Terdapat data wajib yang kosong!")

            try:
                id_mk_float = float(baris["id_mk"])
                if not id_mk_float.is_integer() or id_mk_float <= 0:
                    raise ValueError
                id_mk = int(id_mk_float)

            except(ValueError, TypeError):
                raise ValueError("ID matkul harus bilangan bulat positif")



            judul = str(baris["judul"]).strip()
            jenis = str(baris["jenis"]).strip()
            angkatan = str(baris["angkatan"]).strip()

            if id_mk <= 0:
                raise ValueError("ID mata kuliah harus lebih dari 0!")

            if not judul or not jenis or not angkatan:
                raise ValueError("Judul, jenis, dan angkatan tidak boleh kosong!")

            deskripsi = (
                None if pd.isna(baris["deskripsi"])
                else str(baris["deskripsi"])
            )

            nama_file = (
                None if pd.isna(baris["nama_file"])
                else str(baris["nama_file"])
            )

            lokasi_file = (
                None if pd.isna(baris["lokasi_file"])
                else str(baris["lokasi_file"])
            )

            identitas = (id_mk, judul, jenis, angkatan)

            # Melewati data yang sudah ada atau berulang dalam CSV
            if identitas in data_lama:
                jumlah_duplikat += 1
                continue

            data_baru.append((
                id_mk,
                judul,
                jenis,
                deskripsi,
                angkatan,
                nama_file,
                lokasi_file
            ))

            # Agar duplikat dalam satu file CSV juga terdeteksi
            data_lama.add(identitas)

        if not data_baru:
            return 0, jumlah_duplikat

        try:
            query = """
                INSERT INTO materi
                (id_mk, judul, jenis, deskripsi, angkatan,
                nama_file, lokasi_file)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            self.cursor.executemany(query, data_baru)
            self.db.commit()

            return len(data_baru), jumlah_duplikat

        except Exception:
            self.db.rollback()
            raise


    def ambil_materi(self, id_materi):
        sql = """
        SELECT id_materi, id_mk, judul, jenis, deskripsi, angkatan, nama_file, lokasi_file
        FROM materi
        WHERE id_materi = %s
        """
        self.cursor.execute(sql, (id_materi,))
        return self.cursor.fetchone()


    #fungsi buat soal
    #CREATE soal
    def tambah_soal(self, id_mk, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan):
        sql = """
        INSERT INTO soal
        (id_mk, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        val = (id_mk, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan)

        self.cursor.execute(sql, val)
        self.db.commit()

    #UPDATE soal
    def update_soal(self, id_soal, id_mk, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan):
        sql = """
        UPDATE soal
        SET id_mk = %s, pertanyaan = %s, opsi_a = %s, opsi_b = %s,
            opsi_c = %s, opsi_d = %s, jawaban_benar = %s,
            pembahasan = %s, tingkat_kesulitan = %s
        WHERE id_soal = %s
        """
        val = (id_mk, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan, id_soal)

        self.cursor.execute(sql, val)
        self.db.commit()

    #DELETE soal
    def hapus_soal(self, id_soal):
        sql = "DELETE FROM soal WHERE id_soal = %s"
        val = (id_soal,)

        self.cursor.execute(sql, val)
        self.db.commit()

    #READ detail soal
    def ambil_soal(self, id_soal):
        sql = """
        SELECT id_soal, id_mk, pertanyaan, opsi_a, opsi_b,
               opsi_c, opsi_d, jawaban_benar, pembahasan,
               tingkat_kesulitan
        FROM soal
        WHERE id_soal = %s
        """
        self.cursor.execute(sql, (id_soal,))
        return self.cursor.fetchone()
        # IMPORT data soal
    def import_soal(self, dataframe):
        kolom_wajib = [
            "id_mk",
            "pertanyaan",
            "opsi_a",
            "opsi_b",
            "opsi_c",
            "opsi_d",
            "jawaban_benar",
            "pembahasan",
            "tingkat_kesulitan"
        ]

        # Memeriksa kelengkapan kolom
        for kolom in kolom_wajib:
            if kolom not in dataframe.columns:
                raise ValueError(f"Kolom {kolom} tidak ditemukan!")

        if dataframe.empty:
            raise ValueError("Data CSV kosong!")

        data_baru = []
        data_lama = set()
        jumlah_duplikat = 0

        # Mengambil identitas soal yang sudah ada
        self.cursor.execute("""
            SELECT id_mk, pertanyaan
            FROM soal
        """)

        for baris in self.cursor.fetchall():
            data_lama.add((
                int(baris[0]),
                str(baris[1]).strip()
            ))

        for _, baris in dataframe.iterrows():

            kolom_periksa = [
                "id_mk",
                "pertanyaan",
                "opsi_a",
                "opsi_b",
                "opsi_c",
                "opsi_d",
                "jawaban_benar",
                "tingkat_kesulitan"
            ]

            if baris[kolom_periksa].isna().any():
                raise ValueError("Terdapat data wajib yang kosong!")

            try:
                id_mk_float = float(baris["id_mk"])

                if not id_mk_float.is_integer() or id_mk_float <= 0:
                    raise ValueError

                id_mk = int(id_mk_float)

            except (ValueError, TypeError):
                raise ValueError("ID mata kuliah harus berupa bilangan bulat positif!")

            pertanyaan = str(baris["pertanyaan"]).strip()
            opsi_a = str(baris["opsi_a"]).strip()
            opsi_b = str(baris["opsi_b"]).strip()
            opsi_c = str(baris["opsi_c"]).strip()
            opsi_d = str(baris["opsi_d"]).strip()
            jawaban = str(baris["jawaban_benar"]).strip().upper()
            tingkat = str(baris["tingkat_kesulitan"]).strip().capitalize()

            if not all([pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d]):
                raise ValueError("Pertanyaan dan seluruh opsi tidak boleh kosong!")

            if jawaban not in ["A", "B", "C", "D"]:
                raise ValueError("Jawaban benar harus A, B, C, atau D!")

            if tingkat not in ["Mudah", "Sedang", "Sulit"]:
                raise ValueError("Tingkat kesulitan harus Mudah, Sedang, atau Sulit!")

            pembahasan = (
                None if pd.isna(baris["pembahasan"])
                else str(baris["pembahasan"])
            )

            identitas = (id_mk, pertanyaan)

            if identitas in data_lama:
                jumlah_duplikat += 1
                continue

            data_baru.append((
                id_mk,
                pertanyaan,
                opsi_a,
                opsi_b,
                opsi_c,
                opsi_d,
                jawaban,
                pembahasan,
                tingkat
            ))

            data_lama.add(identitas)

        if not data_baru:
            return 0, jumlah_duplikat

        try:
            sql = """
                INSERT INTO soal
                (id_mk, pertanyaan, opsi_a, opsi_b, opsi_c,
                opsi_d, jawaban_benar, pembahasan, tingkat_kesulitan)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            self.cursor.executemany(sql, data_baru)
            self.db.commit()

            return len(data_baru), jumlah_duplikat

        except Exception:
            self.db.rollback()
            raise

    #tutup koneksi
    def tutup_koneksi(self):
        self.cursor.close()
        self.db.close()

if __name__ == "__main__":
    db = database()

    try:
        #baca
        print("-----data matkul-----")
        for data in db.tampilin_matkul():
            print(data)

        print("\n------data materi------")
        for data in db.tampilin_materi():
            print(data)

        print("\n------data soal------")
        for data in db.tampilin_soal():
            print(data)

        print("\n-----data soal n matkul-----")
        for data in db.tampilin_soal_matkul():
            print(data)

        print("-----data materi n matkul-----")
        for data in db.tampilin_materi_matkul():
            print(data)
            
    finally:
        db.tutup_koneksi()


# db.tambah_matkul("TEP1", "kalkulus 2", 3)


# #ngambil data dari database
# data = db.matkulkuliah()

# #tampilin data
# for matkul in data:
#     print(matkul)

# # print("berhasil nyambung")

# db.tutup_koneksi()
