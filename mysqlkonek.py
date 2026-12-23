import os
import mysql.connector as anjay

# Membuat koneksi ke database
try:
    db = anjay.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    print("sudah nyambung")

#buat cursor
    cursor = db.cursor()

#ngambil data dari tabel mata_kuliah
    sql = "SELECT * FROM mata_kuliah"
    cursor.execute(sql)

    hasil = cursor.fetchall()

    print("\nData Matkul:")
    for data in hasil:
        print(data)

#biar saat error python jalanin kode penanganan
except anjay.Error as e:
    print("Terjadi kesalahan:", e)

#tetap dijalankan bahkan jika try-except nya selesai, error ataupun engga
finally:
    if 'cursor' in locals():
        cursor.close()

    if 'db' in locals() and db.is_connected():
        db.close()
        print("\nKoneksi database ditutup.")
