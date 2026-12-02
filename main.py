import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import os
import shutil
from pakeoop import database #ngambil class database di file pakeoop.py

class lernen:

    def __init__(self, root):
        self.root = root
        self.root.title("Lernen")
        self.root.geometry("1000x600")

        # Judul aplikasi
        judul = tk.Label(
            self.root,
            text="Lernen",
            font=("Times New Roman", 20, "bold")
        )
        judul.pack(pady=20)

        # Teks halaman
        subjudul = tk.Label(
            self.root,
            text="Bismillah Antarmuka Pengelola Data",
            font=("Times New Roman", 12)
        )
        subjudul.pack()

        try:
            self.db = database()
        except Exception as e:
            messagebox.showerror(
                "Koneksi Database Gagal",
                f"tidak bisa terhubung ke database lernen.\n"
                f"pastiin MySQL XAMPP aktif.\ndetail kesalahan:\n{e}"
            )
            self.root.destroy()
            raise SystemExit
        
        self.folder_aplot = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "aplot"
        )
        os.makedirs(self.folder_aplot, exist_ok=True)
        self.nama_file = None
        self.lokasi_file = None
        self.lokasi_asli_pdf = None
        self.id_mk_dipilih = None
        self.id_materi_dipilih = None
        self.pilihan_matkul = {}
        self.id_soal_dipilih = None
        self.detail_materi = None

        self.tab = ttk.Notebook(self.root)
        self.tab.pack(fill="both", expand = True, padx=20, pady=20)
        self.halaman_matkul = ttk.Frame(self.tab)
        self.halaman_materi = ttk.Frame(self.tab)
        self.halaman_soal = ttk.Frame(self.tab)

        self.tab.add(self.halaman_matkul, text = "Mata Kuliah")
        self.tab.add(self.halaman_materi, text = "Materi")
        self.tab.add(self.halaman_soal, text = "Soal")

        self.form_matkul()
        self.buat_tabel_matkul()
        self.form_materi()
        self.buat_tabel_materi()
        self.form_soal()
        self.buat_tabel_soal()

        # jalanin event loop tkinter

        #buat Tabel matkul anajy
    
    #----------------------------------------------------------matkul---
    def form_matkul(self):
            #label n input kode matkul
            tk.Label(self.halaman_matkul, text = "Kode MK").pack()
            self.input_kode = tk.Entry(self.halaman_matkul)
            self.input_kode.pack()
    
            #label n input nama matkul
            tk.Label(self.halaman_matkul, text = "Nama Matkul").pack()
            self.input_nama = tk.Entry(self.halaman_matkul)
            self.input_nama.pack()
    
            #label n input semester
            tk.Label(self.halaman_matkul, text = "Semester").pack()
            self.input_semester = tk.Entry(self.halaman_matkul)
            self.input_semester.pack()
    
            self.frame_tombol_matkul = ttk.Frame(self.halaman_matkul)
            self.frame_tombol_matkul.pack(side=tk.TOP, pady=10)
    
            tombol_tambah = ttk.Button(
                self.frame_tombol_matkul,
                text = "Tambah Matkul",
                command = self.tambah_matkul
            )
            tombol_tambah.pack(side=tk.LEFT, padx=5)
    
            tombol_edit = ttk.Button(
                self.frame_tombol_matkul,
                text = "Edit Matkul",
                command = self.edit_matkul
            )
            tombol_edit.pack(side=tk.LEFT, padx=5)
    
            tombol_hapus = ttk.Button(
                self.frame_tombol_matkul,
                text = "Hapus Matkul",
                command = self.hapus_matkul
            )
            tombol_hapus.pack(side=tk.LEFT, padx=5)

            tombol_import = ttk.Button(
                self.frame_tombol_matkul,
                text = "import",
                command = self.import_matkul
            )
            tombol_import.pack(side=tk.LEFT, padx=5)

            tombol_export = ttk.Button(
                self.frame_tombol_matkul,
                text = "export",
                command = self.export_matkul
            )
            tombol_export.pack(side=tk.LEFT, padx=5)

    def buat_tabel_matkul(self):
        kolom = ("id_mk", "kode_mk", "nama_mk", "semester")

        self.tabel_matkul = ttk.Treeview(
            self.halaman_matkul,
            columns = kolom,
            show = "headings"
        ) #treeview nampilin data secara hirarkis (pohon)
        self.tabel_matkul.heading("id_mk", text = "ID")
        self.tabel_matkul.heading("kode_mk", text="Kode MK")
        self.tabel_matkul.heading("nama_mk", text = "Nama Matkul")
        self.tabel_matkul.heading("semester", text = "Semester")

        self.tabel_matkul.pack(side=tk.TOP, fill = "both", expand=True, padx=10,pady=10)

        #tampilin datanya
        data_matkul = self.db.tampilin_matkul()

        for data in data_matkul:
            self.tabel_matkul.insert("", "end", values=data)
        self.tabel_matkul.bind("<<TreeviewSelect>>", self.pilih_matkul)
    #def pilih matkul anjay
    def pilih_matkul(self, event):
        pilih = self.tabel_matkul.selection()

        if not pilih:
            return

        data = self.tabel_matkul.item(pilih[0], "values")
        self.id_mk_dipilih = data[0]

        self.input_kode.delete(0, tk.END)
        self.input_nama.delete(0, tk.END)
        self.input_semester.delete(0, tk.END)

        self.input_kode.insert(0, data[1])
        self.input_nama.insert(0, data[2])
        self.input_semester.insert(0, data[3])
    #buat tambah matkul anjay
    def tambah_matkul(self):
        kode = self.input_kode.get().strip()
        nama = self.input_nama.get().strip()
        semester = self.input_semester.get().strip()

        if kode == "" or nama == "" or semester == "":
            messagebox.showwarning("Warning", "Semua kolom harus diisi")
            return

        try:
            semester = int(semester)
            if semester < 1 or semester > 8:
                messagebox.showerror("Error", "Semester harus antara 1 sampai 8")
                return
            
        except ValueError:
            messagebox.showerror("Error", "Semester harus berupa angka")
            return
        try:
            self.db.tambah_matkul(kode, nama, semester)
            messagebox.showinfo("Berhasil", "Data Matkul Berhasil ditambah")

            self.id_mk_dipilih = None
            self.input_kode.delete(0, tk.END)
            self.input_nama.delete(0, tk.END)
            self.input_semester.delete(0, tk.END)

            #mencegah tersimpannya ID pilihan lama saat admin menambah matkul setelah sebelumnya memiih baris
            self.tampilkan_matkul()
            self.perbarui_pilihan_matkul()

        except Exception as e:
            messagebox.showerror("error", f"Gagal nambahin data:\n{e}")
    #form matkul njay pertombolan
    def edit_matkul(self):
            if self.id_mk_dipilih is None:
                messagebox.showwarning("Warning", "pilih data yang pengen diedit")
                return
    
            kode = self.input_kode.get().strip()
            nama = self.input_nama.get().strip()
            semester = self.input_semester.get().strip()
    
            if kode == "" or nama =="" or semester =="":
                messagebox.showwarning("Warning", "Semua kolom harus diisi")
                return
    
            try:
                semester = int(semester)
    
                if semester < 1 or semester > 8:
                    messagebox.showerror("Error", "semester harus antara 1 sampai 8")
                    return
                
            except ValueError:
                messagebox.showerror("Error", "Semester harus berupa angka")
                return
    
            try:
                self.db.update_matkul(
                    self.id_mk_dipilih,
                    kode,
                    nama,
                    semester
                )
    
                messagebox.showinfo("Berhasil", "Data berhasil diupdate")
    
                self.id_mk_dipilih = None
                self.input_kode.delete(0, tk.END)
                self.input_nama.delete(0, tk.END)
                self.input_semester.delete(0, tk.END)
    
                self.tampilkan_matkul()
                self.perbarui_pilihan_matkul()
    
            except Exception as e:
                messagebox.showerror("Error", f"Gagal update data:\n{e}")
    def hapus_matkul(self):
        if self.id_mk_dipilih is None:
            messagebox.showwarning("Warning", "Pilih data yang pengen dihapus")
            return
        konfir = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"apakah kamu yakin ingin menghapus matkul {self.input_nama.get()}?"
        )

        if not konfir:
            return

        try:
            self.db.hapus_matkul(self.id_mk_dipilih)
            messagebox.showinfo("Berhasil", "Data matkul berhasil dihapus")
            self.id_mk_dipilih = None

            self.input_kode.delete(0, tk.END)
            self.input_nama.delete(0, tk.END)
            self.input_semester.delete(0, tk.END)

            self.tampilkan_matkul()
            self.perbarui_pilihan_matkul()

        except Exception as e:
            messagebox.showerror("Error", f"Gagal hapus data:\n{e}")
    def tampilkan_matkul(self):
            #hapus data lama dari tabelll
            for data in self.tabel_matkul.get_children():
                self.tabel_matkul.delete(data)
    
            #ngambil data baru dari db
            data_matkul = self.db.tampilin_matkul()
    
            #masukin data ke tabel
            for data in data_matkul:
                self.tabel_matkul.insert("", "end", values=data) 
    def perbarui_pilihan_matkul(self):
        data_matkul = self.db.tampilin_matkul()

        self.pilihan_matkul = {}
        self.pilihan_matkul_soal = {}

        for data in data_matkul:
            nama_pilihan = f"{data[1]} - {data[2]}"

            self.pilihan_matkul[nama_pilihan] = data[0]
            self.pilihan_matkul_soal[nama_pilihan] = data[0]

        self.combo_matkul["values"] = list(
            self.pilihan_matkul.keys()
        )

        self.combo_matkul_soal["values"] = list(
            self.pilihan_matkul_soal.keys()
        )
    def import_matkul(self):
            lokasi_file = filedialog.askopenfilename(
                title="Pilih File CSV",
                filetypes=[("CSV Files", "*.csv")]
            )
    
            # Jika pengguna membatalkan pemilihan file
            if not lokasi_file:
                return
    
            try:
                # Membaca file CSV menggunakan Pandas
                dataframe = pd.read_csv(lokasi_file, sep=";")
    
                # Memasukkan data ke database
                jumlah = self.db.import_matkul(dataframe)
    
                # Memperbarui tabel mata kuliah
                self.tampilkan_matkul()
                self.perbarui_pilihan_matkul()
    
                messagebox.showinfo(
                    "Berhasil",
                    f"Import berhasil!\n{jumlah} data mata kuliah ditambahkan."
                )
    
            except Exception as e:
                messagebox.showerror(
                    "Gagal Import",
                    f"Terjadi kesalahan saat import data:\n{e}"
                )
    def export_matkul(self):
        lokasi_file = filedialog.asksaveasfilename(
            title = "Simpan Data Mata Kuliah",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not lokasi_file:
            return
        try:
            data_matkul = self.db.tampilin_matkul()

            kolom = ["id_mk", "kode_mk", "nama_mk", "semester"]
            dataframe = pd.DataFrame(
                data_matkul,
                columns = kolom
            )

            dataframe.to_csv(
                lokasi_file,
                sep=";",
                index=False,
                encoding="utf-8-sig"
            )

            messagebox.showinfo("Berhasil", "Data matkul berhasil di ekspor")

        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan saat ekspor:\n{e}")

    #-----------------------------------------------------------materi---
    #def form materi pakai combobox
    def form_materi(self):
        self.frame_form_materi = ttk.LabelFrame(
            self.halaman_materi,
            text = "Form Data Materi"
        )
        self.frame_form_materi.pack(
            fill="x", padx = 10, pady = 10
        )

        tk.Label(
            self.frame_form_materi,
            text = "Mata Kuliah"
        ).pack()
        self.combo_matkul = ttk.Combobox(
            self.frame_form_materi,
            state = "readonly"
        )
        self.combo_matkul.pack(pady=5)

        data_matkul = self.db.tampilin_matkul()
        self.pilihan_matkul = {}

        for data in data_matkul:
            nama_pilihan = f"{data[1]} - {data[2]}"
            self.pilihan_matkul[nama_pilihan] = data[0]

        self.combo_matkul["values"] = list(
            self.pilihan_matkul.keys()
        )

        #input Judul
        tk.Label(
            self.frame_form_materi,
            text = "Judul Materi"
        ).pack()
        self.input_judul = tk.Entry(self.frame_form_materi)
        self.input_judul.pack(pady=5)

        #input Jenis
        tk.Label(
            self.frame_form_materi,
            text = "Jenis Materi"
        ).pack()
        self.input_jenis = tk.Entry(self.frame_form_materi)
        self.input_jenis.pack(pady=5)

        #input Deskripsi
        tk.Label(
            self.frame_form_materi,
            text = "Deskripsi"
        ).pack()
        self.input_deskripsi = tk.Text(self.frame_form_materi, height = 4, width = 40)
        self.input_deskripsi.pack(pady=5)

        #input angkatan
        tk.Label(
            self.frame_form_materi,
            text = "Angkatan"
        ).pack()
        self.input_angkatan = tk.Entry(self.frame_form_materi)
        self.input_angkatan.pack(pady=5)

        self.label_file = tk.Label(
            self.frame_form_materi,
            text = "belum ada file dipilih"
        )
        self.label_file.pack(pady=5)

        tombol_pilih_file = tk.Button(
            self.frame_form_materi,
            text = "Pilih File PDF",
            command = self.pilih_file_pdf
        )
        tombol_pilih_file.pack(pady=5)

        self.frame_tombol_materi = ttk.Frame(self.frame_form_materi)
        self.frame_tombol_materi.pack(pady=10)

        tombol_tambah_materi = ttk.Button(
            self.frame_tombol_materi,
            text = "Tambah Materi",
            command = self.tambah_materi
        )
        tombol_tambah_materi.pack(side = tk.LEFT, padx=5)

        tombol_edit_materi = ttk.Button(
            self.frame_tombol_materi,
            text = "Edit Materi",
            command = self.edit_materi
        )
        tombol_edit_materi.pack(side = tk.LEFT, padx=5)

        tombol_hapus_materi = ttk.Button(
            self.frame_tombol_materi,
            text = "Hapus Materi",
            command = self.hapus_materi
        )
        tombol_hapus_materi.pack(side=tk.LEFT, padx = 5)

        tombol_import = ttk.Button(
            self.frame_tombol_materi,
            text = "Import",
            command = self.import_materi
        )
        tombol_import.pack(side=tk.LEFT, padx=5)

        tombol_export = ttk.Button(
            self.frame_tombol_materi,
            text = "Export",
            command = self.export_materi
        )
        tombol_export.pack(side=tk.LEFT, padx=5)
        
    def buat_tabel_materi(self):
            kolom = ("id_materi", "nama_mk", "judul", "jenis", "angkatan")
            self.tabel_materi = ttk.Treeview(
                self.halaman_materi,
                columns = kolom,
                show = "headings"
            )
    
            self.tabel_materi.heading("id_materi", text = "ID")
            self.tabel_materi.heading("nama_mk", text = "Mata Kuliah")
            self.tabel_materi.heading("judul", text = "Judul Materi")
            self.tabel_materi.heading("jenis", text = "Jenis")
            self.tabel_materi.heading("angkatan", text = "Angkatan")
    
            self.tabel_materi.pack(
                fill = "both",
                expand = True,
                padx = 10,
                pady = 10
            )
    
            data_materi = self.db.tampilin_materi_matkul()
            for data in data_materi:
                self.tabel_materi.insert("", "end", values=data)
    
            self.tabel_materi.bind("<<TreeviewSelect>>", self.pilih_materi)
    def pilih_materi(self, event):
            pilih = self.tabel_materi.selection()
    
            if not pilih:
                return
            data = self.tabel_materi.item(pilih[0], "values")
            detail = self.db.ambil_materi(data[0])
    
            if detail is None:
                self.detail_materi = None
                self.id_materi_dipilih = None
                messagebox.showerror("Error", "Data materi tidak ditemukan")
                return
            self.detail_materi = detail
            self.id_materi_dipilih = detail[0]
    
            for nama_pilihan, id_mk in self.pilihan_matkul.items():
                if id_mk == detail[1]:
                    self.combo_matkul.set(nama_pilihan)
                    break
    
            #Milih matkul di combobox
            self.input_judul.delete(0, tk.END)
            self.input_jenis.delete(0, tk.END)
            self.input_angkatan.delete(0, tk.END)
    
            self.input_judul.insert(0, data[2])
            self.input_jenis.insert(0, data[3])
            self.input_angkatan.insert(0, data[4])
    
            self.input_deskripsi.delete("1.0", tk.END)
            self.input_deskripsi.insert("1.0", detail[4] or "")

            self.nama_file = None
            self.lokasi_file = None
            self.lokasi_asli_pdf = None

            if detail[6]:
                self.label_file.config(
                    text = f"file tersimpan: {detail[6]}"
                )
            else:
                self.label_file.config(text = "Belum ada file dipilih")
    
    def tambah_materi(self):
        matkul = self.combo_matkul.get()
        judul = self.input_judul.get().strip()
        jenis = self.input_jenis.get().strip()
        deskripsi = self.input_deskripsi.get("1.0", tk.END).strip()
        angkatan = self.input_angkatan.get().strip()

        if matkul == "" or judul == "" or jenis == "" or angkatan == "":
            messagebox.showwarning("Warning", "Kolom wajib diisi")
            return

        id_mk = self.pilihan_matkul[matkul]
        lokasi_tujuan = None

        # Menyiapkan dan menyalin PDF jika dipilih
        try:
            if self.lokasi_asli_pdf is not None:
                data_matkul = self.db.tampilin_matkul()
                semester = None
                nama_matkul = None

                for data in data_matkul:
                    if data[0] == id_mk:
                        nama_matkul = data[2]
                        semester = data[3]
                        break

                if semester is None:
                    messagebox.showerror(
                        "Error",
                        "Data mata kuliah tidak ditemukan"
                    )
                    return

                folder_tujuan = self.buat_folder_materi(
                    angkatan,
                    semester,
                    nama_matkul
                )
                os.makedirs(folder_tujuan, exist_ok=True)

                nama_file = self.nama_file
                lokasi_tujuan = os.path.join(folder_tujuan, nama_file)

                nama_dasar, ekstensi = os.path.splitext(nama_file)
                nomor = 1

                while os.path.exists(lokasi_tujuan):
                    nama_file = f"{nama_dasar}_{nomor}{ekstensi}"
                    lokasi_tujuan = os.path.join(folder_tujuan, nama_file)
                    nomor += 1

                shutil.copy2(self.lokasi_asli_pdf, lokasi_tujuan)

                self.nama_file = nama_file
                self.lokasi_file = os.path.relpath(
                    lokasi_tujuan,
                    os.path.dirname(os.path.abspath(__file__))
                )

        except Exception as e:
            if lokasi_tujuan is not None and os.path.isfile(lokasi_tujuan):
                os.remove(lokasi_tujuan)

            messagebox.showerror(
                "Error",
                f"Gagal menyiapkan file PDF:\n{e}"
            )
            return

        # Menyimpan data ke database
        try:
            self.db.tambah_materi(
                id_mk,
                judul,
                jenis,
                deskripsi,
                angkatan,
                self.nama_file,
                self.lokasi_file
            )

        except Exception as e:
            # Hapus PDF hanya jika penyimpanan database gagal
            if lokasi_tujuan is not None and os.path.isfile(lokasi_tujuan):
                os.remove(lokasi_tujuan)

            messagebox.showerror(
                "Error",
                f"Gagal menyimpan materi:\n{e}"
            )
            return

        messagebox.showinfo("Berhasil", "Materi berhasil ditambahkan")

        # Mengosongkan form setelah penyimpanan berhasil
        self.id_materi_dipilih = None
        self.detail_materi = None
        self.combo_matkul.set("")
        self.input_judul.delete(0, tk.END)
        self.input_jenis.delete(0, tk.END)
        self.input_deskripsi.delete("1.0", tk.END)
        self.input_angkatan.delete(0, tk.END)

        self.nama_file = None
        self.lokasi_file = None
        self.lokasi_asli_pdf = None
        self.label_file.config(text="Belum ada file dipilih")

        # Kegagalan refresh tidak boleh menghapus PDF yang sudah tersimpan
        try:
            self.tampilkan_materi()
        except Exception as e:
            messagebox.showwarning(
                "Peringatan",
                f"Materi tersimpan, tetapi tabel gagal diperbarui:\n{e}"
            )

    def buat_folder_materi(self, angkatan, semester, nama_matkul):
        folder_aplot = os.path.abspath(self.folder_aplot)

        bagian_folder = [
            str(angkatan).strip(),
            f"Semester {semester}",
            str(nama_matkul).strip()
        ]

        # Memastikan setiap bagian merupakan nama folder yang aman
        for bagian in bagian_folder:
            if (
                not bagian
                or bagian in (".", "..")
                or os.path.basename(bagian) != bagian
                or os.path.isabs(bagian)
            ):
                raise ValueError("Nama folder tidak valid")

        folder_tujuan = os.path.abspath(
            os.path.join(folder_aplot, *bagian_folder)
        )

        # Memastikan folder tujuan tetap berada di dalam aplot
        if os.path.commonpath(
            [folder_aplot, folder_tujuan]
        ) != folder_aplot:
            raise ValueError("Lokasi penyimpanan berada di luar folder aplot")

        os.makedirs(folder_tujuan, exist_ok=True)

        return folder_tujuan
    def hapus_materi(self):
        if self.id_materi_dipilih is None:
            messagebox.showwarning(
                "Warning",
                "Pilih materi yang ingin dihapus"
            )
            return

        konfir = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus materi {self.input_judul.get()}?"
        )

        if not konfir:
            return

        lokasi_file = self.detail_materi[7]
        status_pdf = "tidak_ada"

        # Menghapus data dari database terlebih dahulu
        try:
            self.db.hapus_materi(self.id_materi_dipilih)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Gagal menghapus data materi:\n{e}"
            )
            return

        # Menghapus PDF jika lokasi file tercatat
        if lokasi_file:
            try:
                folder_aplikasi = os.path.dirname(
                    os.path.abspath(__file__)
                )

                lokasi_pdf = os.path.abspath(
                    os.path.join(folder_aplikasi, lokasi_file)
                )

                folder_aplot = os.path.abspath(self.folder_aplot)

                if os.path.commonpath(
                    [folder_aplot, lokasi_pdf]
                ) != folder_aplot:
                    status_pdf = "di_luar_aplot"

                elif os.path.isfile(lokasi_pdf):
                    os.remove(lokasi_pdf)
                    status_pdf = "terhapus"

                else:
                    status_pdf = "tidak_ditemukan"

            except Exception as e:
                status_pdf = "gagal"
                error_pdf = str(e)

        # Reset form karena data database sudah terhapus
        self.id_materi_dipilih = None
        self.detail_materi = None
        self.nama_file = None
        self.lokasi_file = None
        self.lokasi_asli_pdf = None

        self.label_file.config(text="Belum ada file dipilih")
        self.combo_matkul.set("")
        self.input_judul.delete(0, tk.END)
        self.input_jenis.delete(0, tk.END)
        self.input_deskripsi.delete("1.0", tk.END)
        self.input_angkatan.delete(0, tk.END)

        if status_pdf == "terhapus":
            messagebox.showinfo(
                "Berhasil",
                "Materi dan file PDF berhasil dihapus"
            )

        elif status_pdf == "tidak_ada":
            messagebox.showinfo(
                "Berhasil",
                "Data materi berhasil dihapus"
            )

        elif status_pdf == "tidak_ditemukan":
            messagebox.showwarning(
                "Peringatan",
                "Data materi berhasil dihapus, tetapi file PDF "
                "tidak ditemukan di lokasi penyimpanan."
            )

        elif status_pdf == "di_luar_aplot":
            messagebox.showwarning(
                "Peringatan",
                "Data materi berhasil dihapus, tetapi PDF berada "
                "di luar folder aplot sehingga tidak dihapus."
            )

        else:
            messagebox.showwarning(
                "Peringatan",
                f"Data materi berhasil dihapus, tetapi PDF gagal dihapus:\n"
                f"{error_pdf}"
            )

        try:
            self.tampilkan_materi()

        except Exception as e:
            messagebox.showwarning(
                "Peringatan",
                f"Data sudah dihapus, tetapi tabel gagal diperbarui:\n{e}"
            )
    
    def edit_materi(self):
        if self.id_materi_dipilih is None:
            messagebox.showwarning("Warning", "Pilih materi yang ingin diedit")
            return

        matkul = self.combo_matkul.get()
        judul = self.input_judul.get().strip()
        jenis = self.input_jenis.get().strip()
        deskripsi = self.input_deskripsi.get("1.0", tk.END).strip()
        angkatan = self.input_angkatan.get().strip()

        if matkul == "" or judul == "" or jenis == "" or angkatan == "":
            messagebox.showwarning("Warning", "Kolom wajib harus diisi")
            return

        id_mk = self.pilihan_matkul[matkul]

        lokasi_file_lama = self.detail_materi[7]
        nama_file = self.detail_materi[6]
        lokasi_file = lokasi_file_lama
        lokasi_tujuan_baru = None

        # Menyiapkan PDF pengganti jika pengguna memilih file baru
        try:
            if self.lokasi_asli_pdf is not None:
                data_matkul = self.db.tampilin_matkul()
                semester = None
                nama_matkul = None

                for data in data_matkul:
                    if data[0] == id_mk:
                        nama_matkul = data[2]
                        semester = data[3]
                        break

                if semester is None:
                    raise Exception("Data mata kuliah tidak ditemukan")

                folder_tujuan = self.buat_folder_materi(
                    angkatan,
                    semester,
                    nama_matkul
                )
                os.makedirs(folder_tujuan, exist_ok=True)

                nama_file = self.nama_file
                lokasi_tujuan_baru = os.path.join(folder_tujuan, nama_file)

                nama_dasar, ekstensi = os.path.splitext(nama_file)
                nomor = 1

                while os.path.exists(lokasi_tujuan_baru):
                    nama_file = f"{nama_dasar}_{nomor}{ekstensi}"
                    lokasi_tujuan_baru = os.path.join(
                        folder_tujuan,
                        nama_file
                    )
                    nomor += 1

                shutil.copy2(self.lokasi_asli_pdf, lokasi_tujuan_baru)

                lokasi_file = os.path.relpath(
                    lokasi_tujuan_baru,
                    os.path.dirname(os.path.abspath(__file__))
                )

        except Exception as e:
            if (
                lokasi_tujuan_baru is not None
                and os.path.isfile(lokasi_tujuan_baru)
            ):
                os.remove(lokasi_tujuan_baru)

            messagebox.showerror(
                "Error",
                f"Gagal menyiapkan PDF baru:\n{e}"
            )
            return

        # Memperbarui database
        try:
            self.db.update_materi(
                self.id_materi_dipilih,
                id_mk,
                judul,
                jenis,
                deskripsi,
                angkatan,
                nama_file,
                lokasi_file
            )

        except Exception as e:
            # PDF baru dihapus hanya jika update database gagal
            if (
                lokasi_tujuan_baru is not None
                and os.path.isfile(lokasi_tujuan_baru)
            ):
                os.remove(lokasi_tujuan_baru)

            messagebox.showerror(
                "Error",
                f"Gagal memperbarui materi:\n{e}"
            )
            return

        # Database sudah berhasil diperbarui.
        # Sekarang PDF lama boleh dibersihkan.
        gagal_hapus_file_lama = False

        if lokasi_tujuan_baru is not None and lokasi_file_lama:
            try:
                folder_aplikasi = os.path.dirname(
                    os.path.abspath(__file__)
                )

                lokasi_pdf_lama = os.path.abspath(
                    os.path.join(folder_aplikasi, lokasi_file_lama)
                )
                folder_aplot = os.path.abspath(self.folder_aplot)

                if os.path.commonpath(
                    [folder_aplot, lokasi_pdf_lama]
                ) != folder_aplot:
                    gagal_hapus_file_lama = True

                elif os.path.isfile(lokasi_pdf_lama):
                    os.remove(lokasi_pdf_lama)

                else:
                    gagal_hapus_file_lama = True

            except Exception:
                gagal_hapus_file_lama = True

        messagebox.showinfo("Berhasil", "Materi berhasil diperbarui")

        # Mengosongkan form
        self.id_materi_dipilih = None
        self.detail_materi = None
        self.combo_matkul.set("")
        self.input_judul.delete(0, tk.END)
        self.input_jenis.delete(0, tk.END)
        self.input_deskripsi.delete("1.0", tk.END)
        self.input_angkatan.delete(0, tk.END)

        self.nama_file = None
        self.lokasi_file = None
        self.lokasi_asli_pdf = None
        self.label_file.config(text="Belum ada file dipilih")

        if gagal_hapus_file_lama:
            messagebox.showwarning(
                "Peringatan",
                "Data berhasil diperbarui, tetapi PDF lama gagal dihapus. "
                "Silakan periksa folder aplot."
            )

        try:
            self.tampilkan_materi()
        except Exception as e:
            messagebox.showwarning(
                "Peringatan",
                f"Data berhasil diperbarui, tetapi tabel gagal diperbarui:\n{e}"
            )


    def pilih_file_pdf(self):
        lokasi_asli = filedialog.askopenfilename(
            title="Pilih File PDF",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not lokasi_asli:
            return

        self.lokasi_asli_pdf = lokasi_asli
        self.nama_file = os.path.basename(lokasi_asli)

        self.label_file.config(
            text=f"PDF dipilih: {self.nama_file}"
        )
        
    
    def tampilkan_materi(self):
            for data in self.tabel_materi.get_children():
                self.tabel_materi.delete(data)
    
            data_materi = self.db.tampilin_materi_matkul()
    
            for data in data_materi:
                self.tabel_materi.insert("", "end", values=data)
        # IMPORT CSV MATA KULIAH
    def import_materi(self):
        lokasi_file = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv")]
        )

        if not lokasi_file:
            return

        try:
            dataframe = pd.read_csv(lokasi_file, sep=";")

            jumlah, duplikat = self.db.import_materi(dataframe)

            self.tampilkan_materi()

            messagebox.showinfo(
                "Berhasil",
                f"Data ditambahkan: {jumlah}\n"
                f"Data duplikat dilewati: {duplikat}"
            )

        except Exception as e:
            messagebox.showerror("Gagal Import", str(e))
    def export_materi(self):
        lokasi_file = filedialog.asksaveasfilename(
            title = "Simpan Data Materi",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not lokasi_file:
            return

        try:
            data_materi = self.db.tampilin_materi()

            dataframe = pd.DataFrame(
                data_materi,
                columns=[
                    "id_materi",
                    "id_mk",
                    "judul",
                    "jenis",
                    "deskripsi",
                    "angkatan",
                    "nama_file",
                    "lokasi_file"
                ]
            )

            dataframe = dataframe.drop(columns=["id_materi"])

            dataframe.to_csv(
                lokasi_file,
                sep=";",
                index=False,
                encoding="utf-8-sig"
            )

            messagebox.showinfo(
                "Berhasil",
                "Data materi berhasil diekspor!"
            )

        except Exception as e:
            messagebox.showerror("Gagal Export", str(e))

    #-----------------------soal anjay---
    #def form soal 
    def form_soal(self):
        self.frame_form_soal = ttk.LabelFrame(
            self.halaman_soal,
            text="Form Data Soal"
        )
        self.frame_form_soal.pack(fill="x", padx=10, pady=10)

        # Pilihan matkul
        tk.Label(
            self.frame_form_soal,
            text="Mata Kuliah"
        ).pack()

        self.combo_matkul_soal = ttk.Combobox(
            self.frame_form_soal,
            state="readonly"
        )
        self.combo_matkul_soal.pack(pady=5)

        # ngambil data matkul
        data_matkul = self.db.tampilin_matkul()
        self.pilihan_matkul_soal = {}

        for data in data_matkul:
            nama_pilihan = f"{data[1]} - {data[2]}"
            self.pilihan_matkul_soal[nama_pilihan] = data[0]

        self.combo_matkul_soal["values"] = list(
            self.pilihan_matkul_soal.keys()
        )

        # Pertanyaan
        tk.Label(
            self.frame_form_soal,
            text="Pertanyaan"
        ).pack()

        self.input_pertanyaan = tk.Text(
            self.frame_form_soal,
            height=3,
            width=60
        )
        self.input_pertanyaan.pack(pady=5)

        # Pilihan jawaban
        self.input_opsi = {}

        for huruf in ["a", "b", "c", "d"]:
            tk.Label(
                self.frame_form_soal,
                text=f"Opsi {huruf.upper()}"
            ).pack()

            self.input_opsi[huruf] = tk.Entry(
                self.frame_form_soal,
                width=60
            )
            self.input_opsi[huruf].pack(pady=3)

        # Jawaban benar
        tk.Label(
            self.frame_form_soal,
            text="Jawaban Benar"
        ).pack()

        self.combo_jawaban = ttk.Combobox(
            self.frame_form_soal,
            values=["A", "B", "C", "D"],
            state="readonly"
        )
        self.combo_jawaban.pack(pady=5)

        # Pembahasan
        tk.Label(
            self.frame_form_soal,
            text="Pembahasan"
        ).pack()

        self.input_pembahasan = tk.Text(
            self.frame_form_soal,
            height=3,
            width=60
        )
        self.input_pembahasan.pack(pady=5)

        # Tingkat kesulitan
        tk.Label(
            self.frame_form_soal,
            text="Tingkat Kesulitan"
        ).pack()

        self.combo_kesulitan = ttk.Combobox(
            self.frame_form_soal,
            values=["Mudah", "Sedang", "Sulit"],
            state="readonly"
        )
        self.combo_kesulitan.pack(pady=5)

        # Tombol
        self.frame_tombol_soal = ttk.Frame(
            self.frame_form_soal
        )
        self.frame_tombol_soal.pack(pady=10)

        ttk.Button(
            self.frame_tombol_soal,
            text="Tambah Soal",
            command=self.tambah_soal
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            self.frame_tombol_soal,
            text="Edit Soal",
            command=self.edit_soal
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            self.frame_tombol_soal,
            text="Hapus Soal",
            command=self.hapus_soal
        ).pack(side=tk.LEFT, padx=5)


        ttk.Button(
            self.frame_tombol_soal,
            text="Import",
            command=self.import_soal
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            self.frame_tombol_soal,
            text="Export",
            command=self.export_soal
        ).pack(side=tk.LEFT, padx=5)

    def buat_tabel_soal(self):
        kolom = ("id_soal", "nama_mk", "pertanyaan", "tingkat_kesulitan")

        self.tabel_soal = ttk.Treeview(
            self.halaman_soal,
            columns=kolom,
            show="headings"
        )

        self.tabel_soal.heading("id_soal", text="ID")
        self.tabel_soal.heading("nama_mk", text="Mata Kuliah")
        self.tabel_soal.heading("pertanyaan", text="Pertanyaan")
        self.tabel_soal.heading("tingkat_kesulitan", text="Kesulitan")

        self.tabel_soal.column("id_soal", width=50)
        self.tabel_soal.column("nama_mk", width=150)
        self.tabel_soal.column("pertanyaan", width=400)
        self.tabel_soal.column("tingkat_kesulitan", width=100)

        self.tabel_soal.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        for data in self.db.tampilin_soal_matkul():
            self.tabel_soal.insert("", "end", values=data)

        self.tabel_soal.bind("<<TreeviewSelect>>", self.pilih_soal)
    def pilih_soal(self, event):
        pilih = self.tabel_soal.selection()

        if not pilih:
            return
        data = self.tabel_soal.item(pilih[0], "values")
        detail = self.db.ambil_soal(data[0])

        if detail is None:
            self.id_soal_dipilih = None
            messagebox.showerror("Error", "Data soal tidak ditemukan")
            return
        self.id_soal_dipilih = detail[0]

        for nama_pilihan, id_mk in self.pilihan_matkul_soal.items():
            if id_mk == detail[1]:
                self.combo_matkul_soal.set(nama_pilihan)
                break
        self.input_pertanyaan.delete("1.0", tk.END)
        self.input_pertanyaan.insert("1.0", detail[2] or "")

        for huruf, indeks in {"a": 3, "b": 4, "c": 5, "d": 6}.items():
            self.input_opsi[huruf].delete(0, tk.END)
            self.input_opsi[huruf].insert(0, detail[indeks] or "")

        self.combo_jawaban.set(detail[7] or "")

        self.input_pembahasan.delete("1.0", tk.END)
        self.input_pembahasan.insert("1.0", detail[8] or "")
        self.combo_kesulitan.set(detail[9] or "")  
    def tambah_soal(self):
        matkul = self.combo_matkul_soal.get()
        pertanyaan = self.input_pertanyaan.get("1.0", tk.END).strip()

        opsi_a = self.input_opsi["a"].get().strip()
        opsi_b = self.input_opsi["b"].get().strip()
        opsi_c = self.input_opsi["c"].get().strip()
        opsi_d = self.input_opsi["d"].get().strip()

        jawaban_benar = self.combo_jawaban.get()
        pembahasan = self.input_pembahasan.get("1.0", tk.END).strip()
        tingkat_kesulitan = self.combo_kesulitan.get()

        # Validasi kolom wajib
        if (
            matkul == "" or pertanyaan == "" or
            opsi_a == "" or opsi_b == "" or
            opsi_c == "" or opsi_d == "" or
            jawaban_benar == "" or tingkat_kesulitan == ""
        ):
            messagebox.showwarning("Warning", "Kolom wajib harus diisi")
            return

        id_mk = self.pilihan_matkul_soal[matkul]

        try:
            self.db.tambah_soal(
                id_mk,
                pertanyaan,
                opsi_a,
                opsi_b,
                opsi_c,
                opsi_d,
                jawaban_benar,
                pembahasan,
                tingkat_kesulitan
            )

            messagebox.showinfo("Berhasil", "Soal berhasil ditambahkan")

            # Reset pilihan dan input
            self.id_soal_dipilih = None
            self.combo_matkul_soal.set("")
            self.input_pertanyaan.delete("1.0", tk.END)

            for huruf in ["a", "b", "c", "d"]:
                self.input_opsi[huruf].delete(0, tk.END)

            self.combo_jawaban.set("")
            self.input_pembahasan.delete("1.0", tk.END)
            self.combo_kesulitan.set("")

            self.tampilkan_soal()

        except Exception as e:
            messagebox.showerror("Error", f"Gagal menambahkan soal:\n{e}")
    def edit_soal(self):
        if self.id_soal_dipilih is None:
            messagebox.showwarning("Warning", "Pilih soal yang ingin diedit")
            return

        matkul = self.combo_matkul_soal.get()
        pertanyaan = self.input_pertanyaan.get("1.0", tk.END).strip()
        opsi_a = self.input_opsi["a"].get().strip()
        opsi_b = self.input_opsi["b"].get().strip()
        opsi_c = self.input_opsi["c"].get().strip()
        opsi_d = self.input_opsi["d"].get().strip()
        jawaban_benar = self.combo_jawaban.get()
        pembahasan = self.input_pembahasan.get("1.0", tk.END).strip()
        tingkat_kesulitan = self.combo_kesulitan.get()

        if (
            matkul == "" or pertanyaan == "" or
            opsi_a == "" or opsi_b == "" or
            opsi_c == "" or opsi_d == "" or
            jawaban_benar == "" or tingkat_kesulitan == ""
        ):
            messagebox.showwarning("Warning", "Kolom wajib harus diisi")
            return

        id_mk = self.pilihan_matkul_soal[matkul]

        try:
            self.db.update_soal(
                self.id_soal_dipilih,
                id_mk,
                pertanyaan,
                opsi_a,
                opsi_b,
                opsi_c,
                opsi_d,
                jawaban_benar,
                pembahasan,
                tingkat_kesulitan
            )

            messagebox.showinfo("Berhasil", "Soal berhasil diperbarui")

            self.id_soal_dipilih = None
            self.combo_matkul_soal.set("")
            self.input_pertanyaan.delete("1.0", tk.END)

            for huruf in ["a", "b", "c", "d"]:
                self.input_opsi[huruf].delete(0, tk.END)

            self.combo_jawaban.set("")
            self.input_pembahasan.delete("1.0", tk.END)
            self.combo_kesulitan.set("")

            self.tampilkan_soal()

        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengedit soal:\n{e}")
    def hapus_soal(self):
        if self.id_soal_dipilih is None:
            messagebox.showwarning("Warning", "Pilih soal yang ingin dihapus")
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Apakah kamu yakin ingin menghapus soal ini?"
        )

        if not konfirmasi:
            return

        try:
            self.db.hapus_soal(self.id_soal_dipilih)

            messagebox.showinfo("Berhasil", "Soal berhasil dihapus")

            self.id_soal_dipilih = None
            self.combo_matkul_soal.set("")
            self.input_pertanyaan.delete("1.0", tk.END)

            for huruf in ["a", "b", "c", "d"]:
                self.input_opsi[huruf].delete(0, tk.END)

            self.combo_jawaban.set("")
            self.input_pembahasan.delete("1.0", tk.END)
            self.combo_kesulitan.set("")

            self.tampilkan_soal()

        except Exception as e:
            messagebox.showerror("Error", f"Gagal menghapus soal:\n{e}")
    def tampilkan_soal(self):
        # Menghapus data lama dari tabel
        for data in self.tabel_soal.get_children():
            self.tabel_soal.delete(data)

        # Mengambil data terbaru dari database
        data_soal = self.db.tampilin_soal_matkul()

        # Menampilkan data terbaru ke Treeview
        for data in data_soal:
            self.tabel_soal.insert("", "end", values=data)
    def import_soal(self):
        lokasi_file = filedialog.askopenfilename(
            title="Pilih File CSV Soal",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not lokasi_file:
            return

        try:
            dataframe = pd.read_csv(lokasi_file, sep=";")

            jumlah, duplikat = self.db.import_soal(dataframe)

            self.tampilkan_soal()

            messagebox.showinfo(
                "Import Berhasil",
                f"Data soal ditambahkan: {jumlah}\n"
                f"Data duplikat dilewati: {duplikat}"
            )

        except Exception as e:
            messagebox.showerror(
                "Gagal Import",
                f"Terjadi kesalahan saat import:\n{e}"
            )
    def export_soal(self):
        lokasi_file = filedialog.asksaveasfilename(
            title="Simpan Data Soal",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not lokasi_file:
            return

        try:
            data_soal = self.db.tampilin_soal()

            kolom = [
                "id_soal",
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

            dataframe = pd.DataFrame(
                data_soal,
                columns=kolom
            )

            # ID dibuat otomatis oleh database saat import
            dataframe = dataframe.drop(columns=["id_soal"])

            dataframe.to_csv(
                lokasi_file,
                sep=";",
                index=False,
                encoding="utf-8-sig"
            )

            messagebox.showinfo(
                "Export Berhasil",
                "Data soal berhasil diekspor!"
            )

        except Exception as e:
            messagebox.showerror(
                "Gagal Export",
                f"Terjadi kesalahan saat export:\n{e}"
            )

    def tutup_aplikasi(self):
        try:
            self.db.tutup_koneksi()
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Gagal menutup koneksi database:\n{e}"
            )
        finally:
            self.root.destroy()
    

        

if __name__ == "__main__":
    root = tk.Tk()
    app = lernen(root)

    root.protocol(
        "WM_DELETE_WINDOW",
        app.tutup_aplikasi
    )
    root.mainloop()