// Service worker: telefonda arka planda çalışır; gelen bildirimi gösterir, dokununca siteyi açar.
self.addEventListener("push", (olay) => {
  let veri = {};
  try { veri = olay.data ? olay.data.json() : {}; } catch { veri = { metin: olay.data && olay.data.text() }; }
  const baslik = veri.baslik || "Çiftçi uyarısı";
  olay.waitUntil(self.registration.showNotification(baslik, {
    body: veri.metin || "",
    data: { adres: veri.adres || self.registration.scope },
    lang: "tr",
  }));
});

self.addEventListener("notificationclick", (olay) => {
  olay.notification.close();
  const adres = olay.notification.data && olay.notification.data.adres;
  const hedef = adres && adres.startsWith(self.registration.scope) ? adres : self.registration.scope;
  olay.waitUntil(self.clients.openWindow(hedef));
});
