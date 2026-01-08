const BASE = "";

async function readAny(res) {
  const text = await res.text();
  try {
    return { ok: res.ok, data: JSON.parse(text) };
  } catch {
    return { ok: res.ok, data: { detail: text || "Sunucu boş yanıt döndü." } };
  }
}

export async function apiPost(path, body, token) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(BASE + path, {
    method: "POST",
    headers,
    body: JSON.stringify(body),
  });

  const out = await readAny(res);
  if (!out.ok) throw out.data;
  return out.data;
}

export async function apiGet(path, token) {
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(BASE + path, { headers });

  const out = await readAny(res);
  if (!out.ok) throw out.data;
  return out.data;
}
