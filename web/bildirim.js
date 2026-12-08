// Bildirim sayfası: il/ilçe ve ürün seçimi, telefondan izin isteme, aboneliği kaydetme ve kapatma.
(async () => {
  const kutu = document.getElementById("bildirim");
  const { vapid, adres } = kutu.dataset;
  const il = document.getElementById("il");
  const ilce = document.getElementById("ilce");
  const ac = document.getElementById("ac");
  const kapat = document.getElementById("kapat");
  const urunKutulari = [...document.querySelectorAll("select.urun")];
  const durum = document.getElementById("durum");
  const yaz = (metin) => { durum.textContent = metin; };

  const iphone = /iPhone|iPad|iPod/.test(navigator.userAgent);
  const anaEkranda = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  if (iphone && !anaEkranda) document.getElementById("iphone").hidden = false;

  if (!vapid || !adres) return yaz("Bildirim hizmeti henüz açılmadı. Yakında burada olacak.");
  if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
    return yaz(iphone ? "Önce aşağıdaki adımlarla siteyi Ana Ekrana ekleyin, sonra oradan açın."
      : "Bu tarayıcı bildirimi desteklemiyor. Chrome ile açmayı deneyin.");
  }

  const konumlar = await (await fetch("konumlar.json")).json();
  for (const ad of Object.keys(konumlar)) il.add(new Option(ad, ad));
  const ilceleriDoldur = () => {
    ilce.length = 0;
    for (const ad of konumlar[il.value] || []) ilce.add(new Option(ad, ad));
  };
  il.addEventListener("change", ilceleriDoldur);
  const kayitli = JSON.parse(localStorage.getItem("bildirim_urunler") || "[]");
  urunKutulari.forEach((kutu, i) => { if (kayitli[i]) kutu.value = kayitli[i]; });

  const kayit = await navigator.serviceWorker.register("../sw.js");
  const gosterDurum = async () => {
    const abonelik = await kayit.pushManager.getSubscription();
    const yer = localStorage.getItem("bildirim_yer");
    kapat.hidden = !abonelik;
    ac.textContent = abonelik ? "Seçimi değiştir" : "Bildirimleri aç";
    yaz(abonelik ? `Bildirimler açık${yer ? ` (${yer})` : ""}.` : "Bildirimler kapalı.");
  };
  ilceleriDoldur();
  await gosterDurum();
  document.getElementById("secim").hidden = false;

  const gonder = (yol, veri) => fetch(adres + yol, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(veri),
  });

  ac.addEventListener("click", async () => {
    if (!il.value || !ilce.value) return yaz("Önce il ve ilçe seçin.");
    if ((await Notification.requestPermission()) !== "granted") {
      return yaz("İzin verilmedi. Telefon ayarlarından bu siteye bildirim izni verebilirsiniz.");
    }
    try {
      const abonelik = (await kayit.pushManager.getSubscription()) || await kayit.pushManager.subscribe({
        userVisibleOnly: true, applicationServerKey: b64Bayt(vapid),
      });
      const urunler = [...new Set(urunKutulari.map((k) => k.value).filter(Boolean))];
      const c = await gonder("/abone", { abonelik: abonelik.toJSON(), il: il.value, ilce: ilce.value, urunler });
      if (!c.ok) throw new Error(String(c.status));
      localStorage.setItem("bildirim_yer", `${ilce.value} / ${il.value}${urunler.length ? ` · ${urunler.join(", ")}` : ""}`);
      localStorage.setItem("bildirim_urunler", JSON.stringify(urunler));
      await gosterDurum();
    } catch {
      yaz("Kayıt yapılamadı. İnternet bağlantınızı kontrol edip yeniden deneyin.");
    }
  });

  kapat.addEventListener("click", async () => {
    const abonelik = await kayit.pushManager.getSubscription();
    if (abonelik) {
      await gonder("/iptal", { endpoint: abonelik.endpoint }).catch(() => {});
      await abonelik.unsubscribe();
    }
    localStorage.removeItem("bildirim_yer");
    localStorage.removeItem("bildirim_urunler");
    await gosterDurum();
  });

  function b64Bayt(metin) {
    const b64 = (metin + "=".repeat((4 - (metin.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/");
    return Uint8Array.from(atob(b64), (h) => h.charCodeAt(0));
  }
})();
