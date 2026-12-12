const tombol = document.querySelector("#Hamburger");
const menu = document.querySelector("#Isihamburger");

tombol.addEventListener("click", function () {
    menu.classList.toggle("buka");
});