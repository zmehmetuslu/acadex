import { apiPost, apiGet } from "./api.js";

const token = localStorage.getItem("token");
const userStr = localStorage.getItem("user");
const warn = document.getElementById("warn");

function showWarn(msg) {
  warn.classList.remove("d-none");
  warn.innerText = msg;
}

async function guard() {
  if (!token || !userStr) {
    showWarn("Giriş yapmalısın.");
    return false;
  }
  const user = JSON.parse(userStr);
  if (user.role !== "researcher") {
    showWarn("Bu sayfa sadece araştırmacılar için.");
    return false;
  }
  return true;
}

document.getElementById("projectForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!(await guard())) return;
  await apiPost("/api/projects", {
    title: document.getElementById("p_title").value,
    summary: document.getElementById("p_summary").value
  }, token);
  alert("Proje eklendi!");
  e.target.reset();
});

document.getElementById("pubForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!(await guard())) return;
  await apiPost("/api/publications", {
    title: document.getElementById("pub_title").value,
    year: Number(document.getElementById("pub_year").value || 0) || null,
    summary: document.getElementById("pub_summary").value
  }, token);
  alert("Yayın eklendi!");
  e.target.reset();
});

document.getElementById("thesisForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!(await guard())) return;
  await apiPost("/api/theses", {
    title: document.getElementById("t_title").value,
    author_name: document.getElementById("t_author").value || null,
    year: Number(document.getElementById("t_year").value || 0) || null,
    summary: document.getElementById("t_summary").value
  }, token);
  alert("Tez eklendi!");
  e.target.reset();
});
