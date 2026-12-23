const tombol = document.querySelector("#Hamburger");
const menu = document.querySelector("#Isihamburger");
const linkMenu = document.querySelectorAll("#Isihamburger a");

function perbaruiTombol() {
    if (menu.classList.contains("buka")) {
        tombol.textContent = "✕";
        tombol.setAttribute("aria-expanded", "true");
        tombol.setAttribute("aria-label", "Tutup menu");
    } else {
        tombol.textContent = "☰";
        tombol.setAttribute("aria-expanded", "false");
        tombol.setAttribute("aria-label", "Buka menu");
    }
}

tombol.addEventListener("click", function () {
    menu.classList.toggle("buka");
    perbaruiTombol();
});

linkMenu.forEach(function (link) {
    link.addEventListener("click", function () {
        menu.classList.remove("buka");
        perbaruiTombol();
    });
});