// Abonelik deposu (Cloudflare Worker + KV). Sitede "Bildirimleri aç" denince telefonun abonelik kodu ve
// seçilen il/ilçe burada saklanır. Ad, telefon, e-posta ALINMAZ. Gönderici listeyi gizli anahtarla okur.
//   POST /abone   {abonelik, il, ilce, urunler?}   (site; urunler: en fazla 3 ürün adı; ilk abonelik günü de saklanır)
//   POST /iptal   {endpoint}             (site)
//   POST /geri    {endpoint, tarih, cevap: "evet"}   (bildirimdeki "Evet, yaptım" düğmesi; o gün kaydedilir)
//   GET  /aboneler                       (gönderici, Authorization: Bearer ABONE_ANAHTARI)
//   POST /sil     {anahtarlar: [...]}    (gönderici, aynı anahtar)

const SITE = "https://beyzaalicii34-sys.github.io";
const IZINLI_SUNUCULAR = [/^fcm\.googleapis\.com$/, /^updates\.push\.services\.mozilla\.com$/,
  /^web\.push\.apple\.com$/, /\.notify\.windows\.com$/];
const EN_FAZLA_URUN = 3;
const YER_ADI = /^[\p{L} .'-]{2,40}$/u;
const B64URL = /^[A-Za-z0-9_-]+={0,2}$/;
const EN_FAZLA_GOVDE = 4096;
const EN_FAZLA_META = 1024; // KV meta verisi sınırı: liste tek okumada gelsin diye kayıt buraya yazılır

export default {
  async fetch(istek, env) {
    const yol = new URL(istek.url).pathname;
    if (istek.method === "OPTIONS") return cevap(null, 204);
    try {
      if (istek.method === "POST" && yol === "/abone") return await abone(istek, env);
      if (istek.method === "POST" && yol === "/iptal") return await iptal(istek, env);
      if (istek.method === "POST" && yol === "/geri") return await geri(istek, env);
      if (istek.method === "GET" && yol === "/aboneler") return await aboneler(istek, env);
      if (istek.method === "POST" && yol === "/sil") return await sil(istek, env);
    } catch {
      return cevap({ hata: "istek okunamadı" }, 400);
    }
    return cevap({ hata: "bulunamadı" }, 404);
  },
};

function cevap(veri, durum = 200) {
  return new Response(veri === null ? null : JSON.stringify(veri), {
    status: durum,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": SITE,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    },
  });
}

async function govde(istek) {
  const metin = await istek.text();
  if (metin.length > EN_FAZLA_GOVDE) throw new Error("çok büyük");
  return JSON.parse(metin);
}

async function kayitAnahtari(endpoint) {
  const ozet = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(endpoint));
  return [...new Uint8Array(ozet)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function gecerliEndpoint(endpoint) {
  if (typeof endpoint !== "string" || endpoint.length > 1000) return false;
  const adres = new URL(endpoint);
  return adres.protocol === "https:" && IZINLI_SUNUCULAR.some((d) => d.test(adres.hostname));
}

function gecerliAbonelik(a) {
  const k = a && a.keys;
  return Boolean(k) && gecerliEndpoint(a.endpoint)
    && typeof k.p256dh === "string" && k.p256dh.length <= 200 && B64URL.test(k.p256dh)
    && typeof k.auth === "string" && k.auth.length <= 50 && B64URL.test(k.auth);
}

async function abone(istek, env) {
  const v = await govde(istek);
  const urunler = v.urunler === undefined ? [] : v.urunler;
  if (!gecerliAbonelik(v.abonelik) || !YER_ADI.test(v.il || "") || !YER_ADI.test(v.ilce || "")
    || !Array.isArray(urunler) || urunler.length > EN_FAZLA_URUN
    || !urunler.every((u) => typeof u === "string" && YER_ADI.test(u))) {
    return cevap({ hata: "geçersiz abonelik" }, 400);
  }
  const kayit = await kayitAnahtari(v.abonelik.endpoint);
  const meta = { e: v.abonelik.endpoint, k: { p256dh: v.abonelik.keys.p256dh, auth: v.abonelik.keys.auth },
    il: v.il, ilce: v.ilce, u: [...new Set(urunler)], ...(await korunanlar(env, kayit)) };
  if (new TextEncoder().encode(JSON.stringify(meta)).length > EN_FAZLA_META) {
    return cevap({ hata: "abonelik çok uzun" }, 400);
  }
  await env.ABONELER.put(kayit, "1", { metadata: meta });
  return cevap({ tamam: true });
}

// Abonelik günü ve "Evet" günleri: yer/ürün değiştirmek bunları sıfırlamaz (özet abonelik gününden önceye gitmez).
async function korunanlar(env, anahtar) {
  const eski = (await env.ABONELER.getWithMetadata(anahtar)).metadata || {};
  return { t: eski.t || new Date().toISOString().slice(0, 10), ev: eski.ev || [] };
}

// "Evet, yaptım" cevabı: yalnız kayıtlı aboneye, gün olarak; son EN_FAZLA_EVET gün tutulur (haftalık özet için).
const EN_FAZLA_EVET = 14;
async function geri(istek, env) {
  const v = await govde(istek);
  if (!gecerliEndpoint(v.endpoint) || v.cevap !== "evet" || !/^\d{4}-\d{2}-\d{2}$/.test(v.tarih || "")) {
    return cevap({ hata: "geçersiz" }, 400);
  }
  const kayit = await kayitAnahtari(v.endpoint);
  const eski = await env.ABONELER.getWithMetadata(kayit);
  if (!eski.metadata) return cevap({ hata: "abone yok" }, 404);
  const gunler = [...new Set([...(eski.metadata.ev || []), v.tarih])].sort().slice(-EN_FAZLA_EVET);
  await env.ABONELER.put(kayit, "1", { metadata: { ...eski.metadata, ev: gunler } });
  return cevap({ tamam: true });
}

async function iptal(istek, env) {
  const v = await govde(istek);
  if (!gecerliEndpoint(v.endpoint)) return cevap({ hata: "geçersiz" }, 400);
  await env.ABONELER.delete(await kayitAnahtari(v.endpoint));
  return cevap({ tamam: true });
}

async function yetkiliMi(istek, env) {
  const gelen = new TextEncoder().encode(istek.headers.get("Authorization") || "");
  const beklenen = new TextEncoder().encode(`Bearer ${env.ABONE_ANAHTARI || ""}`);
  if (!env.ABONE_ANAHTARI || gelen.length !== beklenen.length) return false;
  return crypto.subtle.timingSafeEqual(gelen, beklenen);
}

async function aboneler(istek, env) {
  if (!(await yetkiliMi(istek, env))) return cevap({ hata: "yetki yok" }, 401);
  const liste = [];
  let imlec;
  do {
    const sayfa = await env.ABONELER.list({ cursor: imlec });
    for (const k of sayfa.keys) {
      if (!k.metadata) continue;
      liste.push({ anahtar: k.name, abonelik: { endpoint: k.metadata.e, keys: k.metadata.k },
        il: k.metadata.il, ilce: k.metadata.ilce, urunler: k.metadata.u || [], tarih: k.metadata.t || "",
        evet: k.metadata.ev || [] });
    }
    imlec = sayfa.list_complete ? undefined : sayfa.cursor;
  } while (imlec);
  return cevap(liste);
}

async function sil(istek, env) {
  if (!(await yetkiliMi(istek, env))) return cevap({ hata: "yetki yok" }, 401);
  const v = await govde(istek);
  const anahtarlar = Array.isArray(v.anahtarlar) ? v.anahtarlar.filter((a) => /^[0-9a-f]{64}$/.test(a)) : [];
  for (const a of anahtarlar.slice(0, 500)) await env.ABONELER.delete(a);
  return cevap({ silinen: Math.min(anahtarlar.length, 500) });
}
