// ---------- Menu hamburger ----------
const tombol = document.querySelector("#Hamburger");        // tombol tiga garis
const menu = document.querySelector("#Isihamburger");       // daftar menu
const linkMenu = document.querySelectorAll("#Isihamburger a");  // semua link di menu

// Menyamakan ikon tombol dengan keadaan menu
function perbaruiTombol() {
    const terbuka = menu.classList.contains("buka");        // true atau false
    tombol.textContent = terbuka ? "✕" : "☰";               // cara singkat if-else
    tombol.setAttribute("aria-expanded", terbuka);
    tombol.setAttribute("aria-label", terbuka ? "Tutup menu" : "Buka menu");
}

tombol.addEventListener("click", function () {
    menu.classList.toggle("buka");                          // pasang atau lepas class "buka"
    perbaruiTombol();
});

// Tutup menu setelah salah satu link diklik
linkMenu.forEach(function (link) {
    link.addEventListener("click", function () {
        menu.classList.remove("buka");
        perbaruiTombol();
    });
});

// ---------- Panah geser kartu mata kuliah (BELUM AKTIF) ----------
// Untuk mencoba: hapus baris "/*" dan baris "*/" di bawah ini.

/*
const daftarGeser = document.querySelector("#GeserMatkul");

if (daftarGeser) {                       // hanya jalan di halaman yang punya kartunya
    function geser(arah) {               // arah: -1 ke kiri, 1 ke kanan
        const lebarKartu = daftarGeser.querySelector("li").offsetWidth + 16;  // 16 = jarak antar kartu
        daftarGeser.scrollBy({ left: arah * lebarKartu, behavior: "smooth" });
    }
    document.querySelector(".panah-kiri").addEventListener("click", function () { geser(-1); });
    document.querySelector(".panah-kanan").addEventListener("click", function () { geser(1); });
}
*/
