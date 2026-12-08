// Service worker: telefonda arka planda çalışır; gelen bildirimi gösterir, dokununca siteyi açar.
// Uyarı içeren bildirimde (soru: true) "Evet, yaptım / Hayır" düğmeleri olur (iPhone düğme göstermez).
// "Evet" yalnız o günün tarihini Worker'a bildirir (POST /geri); başka bilgi gitmez.
const DUGME_VAR = self.Notification && Notification.maxActions > 0;

self.addEventListener("push", (olay) => {
  let veri = {};
  try { veri = olay.data ? olay.data.json() : {}; } catch { veri = { metin: olay.data && olay.data.text() }; }
  const baslik = veri.baslik || "Çiftçi uyarısı";
  const soru = Boolean(veri.soru && veri.geri && DUGME_VAR);
  olay.waitUntil(self.registration.showNotification(baslik, {
    body: (veri.metin || "") + (soru ? "\nUyarıya göre hareket ettiniz mi?" : ""),
    data: { adres: veri.adres || self.registration.scope, geri: veri.geri, tarih: veri.tarih },
    actions: soru ? [{ action: "evet", title: "✅ Evet, yaptım" }, { action: "hayir", title: "Hayır" }] : [],
    lang: "tr",
  }));
});

async function cevapGonder(veri) {
  const abonelik = await self.registration.pushManager.getSubscription();
  if (!abonelik || !veri.geri || !veri.tarih) return;
  await fetch(veri.geri + "/geri", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ endpoint: abonelik.endpoint, tarih: veri.tarih, cevap: "evet" }),
  }).catch(() => {});
}

self.addEventListener("notificationclick", (olay) => {
  olay.notification.close();
  const veri = olay.notification.data || {};
  if (olay.action === "evet") return olay.waitUntil(cevapGonder(veri));
  if (olay.action === "hayir") return;
  const hedef = veri.adres && veri.adres.startsWith(self.registration.scope) ? veri.adres : self.registration.scope;
  olay.waitUntil(self.clients.openWindow(hedef));
});
