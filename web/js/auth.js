import { apiPost } from "./api.js";

function safeSet(el, fn) {
  if (el) fn();
}

function updateNavbar() {
  const userStr = localStorage.getItem("user");

  const userArea = document.getElementById("user-area");
  const loginArea = document.getElementById("login-area");
  const navUsername = document.getElementById("nav-username");

  if (userStr) {
    const user = JSON.parse(userStr);

    safeSet(userArea, () => userArea.style.display = "block");
    safeSet(loginArea, () => loginArea.style.display = "none");
    safeSet(navUsername, () => navUsername.textContent = user.name || user.email || "Kullanıcı");
  } else {
    safeSet(userArea, () => userArea.style.display = "none");
    safeSet(loginArea, () => loginArea.style.display = "block");
  }
}

// navbar’daki onclick="logout()" için alias
window.logout = function () {
  window.cikisYap();
};

window.rolAyarla = function (rol) {
  const box = document.getElementById("gizli_rol_kutusu");
  const title = document.getElementById("modalBaslik");
  if (box) box.value = rol;
  if (title) title.innerText = rol === "student" ? "Öğrenci Girişi" : "Araştırmacı Girişi";
};

window.kayitOl = async function (e) {
  e.preventDefault();

  const body = {
    name: document.getElementById("reg_name")?.value || "",
    email: document.getElementById("reg_email")?.value || "",
    password: document.getElementById("reg_password")?.value || "",
    role: document.getElementById("gizli_rol_kutusu")?.value || "student",
  };

  try {
    const out = await apiPost("/api/register", body);
    localStorage.setItem("token", out.access_token);
    localStorage.setItem("user", JSON.stringify(out.user));

    updateNavbar();
    alert("Kayıt başarılı!");

    // Modal kapat (varsa)
    const modalEl = document.getElementById("authModal");
    const inst = modalEl ? bootstrap.Modal.getInstance(modalEl) : null;
    if (inst) inst.hide();

    window.location.reload();
  } catch (err) {
    alert("Hata: " + (err?.detail || err?.message || "Bir şeyler ters gitti"));
  }
};

window.girisYap = async function (e) {
  e.preventDefault();

  const body = {
    email: document.getElementById("login_email")?.value || "",
    password: document.getElementById("login_password")?.value || "",
  };

  try {
    const out = await apiPost("/api/login", body);
    localStorage.setItem("token", out.access_token);
    localStorage.setItem("user", JSON.stringify(out.user));

    updateNavbar();
    alert("Giriş başarılı!");

    // Modal kapat (varsa)
    const modalEl = document.getElementById("authModal");
    const inst = modalEl ? bootstrap.Modal.getInstance(modalEl) : null;
    if (inst) inst.hide();

    window.location.reload();
  } catch (err) {
    alert("Hatalı e-posta veya şifre!");
  }
};

window.cikisYap = function () {
  if (confirm("Çıkış yapmak istiyor musunuz?")) {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    updateNavbar();
    window.location.reload();
  }
};

window.addEventListener("load", () => {
  updateNavbar();
});
