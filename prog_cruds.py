import mysql.connector as ya
import os

db=ya.connect(
    host="localhost",
    user="root",
    password="",
    database="db_praktikum"
)

cursor = db.cursor()

# sql = """CREATE TABLE jadwal_kuliah(id INT PRIMARY KEY, mata_kuliah VARCHAR(30), hari VARCHAR(8), jam time(6))"""
# cursor.execute(sql)

# print("tabel berhasil dibuat")


#FUNGSI INSERT DATA
def insert_data (db):
    mata_kuliah = input("masukin mk: ")
    hari = input("masukin hari: ")
    jam = input ("masukin jam: ")

    val = (mata_kuliah, hari, jam)

    cursor = db.cursor()
    sql = "INSERT INTO jadwal_kuliah(mata_kuliah, hari, jam) VALUES(%s, %s, %s)"
    cursor.execute(sql, val)

    db.commit()
    print("{} data berhasil disimpen".format(cursor.rowcount))

#FUNGSI SHOW DATA
def show_data (db):
    cursor = db.cursor()
    sql = "SELECT * FROM jadwal_kuliah"
    cursor.execute(sql)
    result = cursor.fetchall()

    if not result:
        print("gada data")
    else:
        for data in result:
            print(data)

def update_data (db):
    cursor = db.cursor()
    show_data(db)
    mata_kuliah = input ("masukin mata kuliah: ")
    hari = input("masukin hari: ")
    jam = input ("jam baru: ")

    sql = "UPDATE jadwal_kuliah SET hari=%s, jam=%s WHERE mata_kuliah=%s"
    val = (hari, jam, mata_kuliah)
    cursor.execute(sql, val)
    db.commit()
    print("{} data berhasil diubah".format(cursor.rowcount))

def delete_data (db):
    cursor = db.cursor()
    show_data (db)
    mata_kuliah = input ("pilih matkul: ")

    sql = "DELETE FROM jadwal_kuliah WHERE mata_kuliah=%s"
    val = (mata_kuliah,)
    cursor.execute(sql, val)
    db.commit()
    print("{} data berhasil dihapus".format(cursor.rowcount))

#POIN 8
def search_data (db):
    cursor = db.cursor()
    keyword = input ("kata kunci: ")

    sql = "SELECT * FROM jadwal_kuliah WHERE mata_kuliah LIKE %s"
    val = ("%{}%".format(keyword),)
    cursor.execute(sql, val)
    results = cursor.fetchall()

    if not results:
        print("gada data")
    else:
        for i in results:
            print(i)

#POIN 9
def search_hari(db):
    cursor = db.cursor()
    keyword = input ("kata kunci: ")
    
    sql = "SELECT * FROM jadwal_kuliah WHERE hari LIKE %s"
    val = ("%{}%".format(keyword),)
    cursor.execute(sql, val)
    results = cursor.fetchall()
    
    if not results:
        print("gada data")
    else:
        for i in results:
            print(i)

#POIN 10
def show_menu (db):
    print("===========database piton=========")
    print("1. Insert Data")
    print("2. Tampilkan Data")
    print("3. Update Data")
    print("4. Hapus Data")
    print("5. Cari Data")
    print("6. Cari Data Berdasarkan Hari")
    print("0. Keluar")
    print("----------")

    menu = input("pilih menu: ")

    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")

    if menu == "1":
        insert_data(db)
    elif menu == "2":
        show_data(db)
    elif menu == "3":
        update_data(db)
    elif menu == "4":
        delete_data(db)
    elif menu == "5":
        search_data(db)
    elif menu == "6":
        search_hari(db)
    elif menu == "0":
        print("program selesai")
        db.close()
        exit()
    else:
        print("menu salah")

if __name__ == "__main__":
    while(True):
        show_menu(db)