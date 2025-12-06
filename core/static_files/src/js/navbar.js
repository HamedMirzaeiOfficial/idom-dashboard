// پیدا کردن آیکون و باکس
const basketIcon = document.getElementById("bassket_icon");
const basketBox = document.getElementById("box_bassket");

// باز و بسته کردن باکس با کلیک روی آیکون
basketIcon.addEventListener("click", () => {
    basketBox.classList.toggle("tw-hidden");
});

// بستن باکس با کلیک خارج از آن
document.addEventListener("click", (event) => {
    const isClickInside = basketBox.contains(event.target) || basketIcon.contains(event.target);
    if (!isClickInside) {
        basketBox.classList.add("tw-hidden");
    }
});




// المان‌ها را انتخاب کن
const userIcon = document.getElementById("user_authenticated");
const dropdownBox = document.getElementById("dropdown_user_authenticated");

// باز و بسته کردن منو با کلیک روی آیکون
userIcon.addEventListener("click", (event) => {
    event.stopPropagation(); // جلوگیری از بسته شدن فوری
    dropdownBox.classList.toggle("tw-hidden");
});

// بستن منو با کلیک در خارج از آن
document.addEventListener("click", (event) => {
    const isClickInside = dropdownBox.contains(event.target) || userIcon.contains(event.target);
    if (!isClickInside) {
        dropdownBox.classList.add("tw-hidden");
    }
});