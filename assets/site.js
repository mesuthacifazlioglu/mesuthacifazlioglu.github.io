/* mesuthacifazlioglu.com: site behaviour. No dependencies; Chart.js is loaded only on pages with charts. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var azHareket = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var dil = root.lang === "en" ? "en" : "tr";
  var loc = dil === "en" ? "en-US" : "tr-TR";

  /* theme */
  var tema = doc.getElementById("tema");
  if (tema) tema.addEventListener("click", function () {
    var y = root.dataset.tema === "koyu" ? "acik" : "koyu";
    root.dataset.tema = y;
    try { localStorage.setItem("tema", y); } catch (e) {}
    tema.setAttribute("aria-pressed", y === "koyu" ? "true" : "false");
    doc.dispatchEvent(new Event("temadegisti"));
  });
  if (tema) tema.setAttribute("aria-pressed", root.dataset.tema === "koyu" ? "true" : "false");

  /* mobile menu */
  var nav = doc.getElementById("nav"), burger = doc.getElementById("burger");
  function menuKapat() { if (!nav) return; nav.classList.remove("acik"); if (burger) burger.setAttribute("aria-expanded", "false"); }
  if (burger && nav) {
    burger.addEventListener("click", function () {
      var acik = nav.classList.toggle("acik");
      burger.setAttribute("aria-expanded", acik ? "true" : "false");
    });
    nav.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", menuKapat); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape") { menuKapat(); } });
  }
  doc.addEventListener("click", function (ev) {
    doc.querySelectorAll("details.dil-secici[open]").forEach(function (d) { if (!d.contains(ev.target)) d.removeAttribute("open"); });
  });

  /* masthead rule + reading progress */
  var mast = doc.querySelector(".mast"), bar = doc.querySelector(".ilerleme span"), metin = doc.querySelector(".metin");
  var bekliyor = false;
  function kaydir() {
    bekliyor = false;
    if (mast) mast.classList.toggle("kaydi", window.scrollY > 8);
    if (bar && metin) {
      var r = metin.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, (window.innerHeight * 0.6 - r.top) / r.height));
      bar.style.setProperty("--p", p.toFixed(4));
    }
  }
  window.addEventListener("scroll", function () { if (!bekliyor) { bekliyor = true; requestAnimationFrame(kaydir); } }, { passive: true });
  kaydir();

  /* one-shot reveals */
  var izle = doc.querySelectorAll(".acil, .izle");
  if ("IntersectionObserver" in window && !azHareket) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("gorundu"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -12% 0px" });
    izle.forEach(function (el) { io.observe(el); });
  } else {
    izle.forEach(function (el) { el.classList.add("gorundu"); });
  }

  /* the deflator: steps drive the sticky chart */
  var sahne = doc.querySelector(".grafik-sahne");
  var adimlar = doc.querySelectorAll(".adim[data-adim]");
  if (sahne && adimlar.length && !azHareket) {
    var dugmeler = sahne.querySelectorAll(".adim-dugmeler button");
    var ayarla = function (n) {
      sahne.dataset.adim = n;
      adimlar.forEach(function (a) { a.classList.toggle("aktif", a.dataset.adim === String(n)); });
      dugmeler.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.adim === String(n) ? "true" : "false"); });
    };
    ayarla(0);
    if ("IntersectionObserver" in window) {
      var so = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) ayarla(e.target.dataset.adim); });
      }, { rootMargin: "-45% 0px -45% 0px" });
      adimlar.forEach(function (a) { so.observe(a); });
    }
    dugmeler.forEach(function (b) {
      b.hidden = false;
      b.addEventListener("click", function () { ayarla(b.dataset.adim); });
    });
  }

  /* monthly scorecard: the month under the pointer is read out above each chart */
  doc.querySelectorAll(".karne-g").forEach(function (g) {
    var oku = g.querySelector(".karne-oku"), svg = g.querySelector("svg"), secili = null;
    var yaz = function (el) {
      oku.firstChild.textContent = el.dataset.ay; oku.lastChild.textContent = el.dataset.oku;
      if (secili) secili.classList.remove("secili");
      secili = el === oku ? null : el;
      if (secili) secili.classList.add("secili");
    };
    var sec = function (ev) { if (ev.target.classList.contains("kh")) yaz(ev.target); };
    svg.addEventListener("pointerover", sec);
    svg.addEventListener("click", sec);
    svg.addEventListener("pointerleave", function (ev) { if (ev.pointerType === "mouse") yaz(oku); });
  });

  /* article index filter */
  doc.querySelectorAll("[data-filtre]").forEach(function (kutu) {
    var liste = doc.getElementById(kutu.dataset.filtre);
    if (!liste) return;
    var bos = liste.parentElement.querySelector(".bos");
    kutu.hidden = false;
    kutu.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.dataset.k, n = 0;
        kutu.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        liste.querySelectorAll("li").forEach(function (li) {
          var goster = k === "*" || (" " + li.dataset.k + " ").indexOf(" " + k + " ") > -1;
          li.hidden = !goster; if (goster) n++;
        });
        if (bos) bos.hidden = n > 0;
      });
    });
  });

  /* copy link */
  doc.querySelectorAll(".kopyala").forEach(function (b) {
    b.addEventListener("click", function () {
      var s = b.querySelector("span");
      var bitti = function () { s.textContent = b.dataset.ok; setTimeout(function () { s.textContent = b.dataset.etiket; }, 2400); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.dataset.url).then(bitti, function () { window.prompt("Link:", b.dataset.url); });
      else window.prompt("Link:", b.dataset.url);
    });
  });

  /* newsletter (Buttondown embed-subscribe) */
  doc.querySelectorAll(".bulten-form").forEach(function (f) {
    f.addEventListener("submit", function (ev) {
      if (!window.fetch) return;
      ev.preventDefault();
      var d = f.parentElement.querySelector(".bulten-durum"), btn = f.querySelector("button"), eski = btn.textContent;
      btn.disabled = true; btn.textContent = f.dataset.gonderiliyor; d.className = "bulten-durum"; d.textContent = "";
      fetch(f.action, { method: "POST", body: new FormData(f), mode: "no-cors" })
        .then(function () { f.hidden = true; d.textContent = f.dataset.tamam; d.classList.add("ok"); })
        .catch(function () { d.textContent = f.dataset.hata; d.classList.add("hata"); btn.disabled = false; btn.textContent = eski; });
    });
  });

  /* live market tape (finans.truncgil.com). Values rendered at build time stay if the request fails. */
  var serit = doc.querySelector(".serit[data-canli]");
  if (serit && window.fetch) {
    var durum = doc.querySelector(".piyasa-durum");
    var fmt = function (v, o) { return Number(v).toLocaleString(loc, { minimumFractionDigits: o, maximumFractionDigits: o }); };
    var yaz = function (d) {
      var oldu = false;
      serit.querySelectorAll(".pk[data-k]").forEach(function (el) {
        var x = d[el.dataset.k]; if (!x || x.Selling == null) return;
        oldu = true;
        var o = +el.dataset.o, c = +x.Change || 0, p = el.querySelector(".pd");
        el.querySelector("b").textContent = fmt(x.Selling, o);
        p.className = "pd " + (c > 0 ? "up" : c < 0 ? "down" : "");
        p.textContent = (c > 0 ? "+" : c < 0 ? "\u2212" : "") + (dil === "tr" ? "%" + fmt(Math.abs(c), 2) : fmt(Math.abs(c), 2) + "%");
      });
      if (oldu && durum) {
        var t = new Date();
        durum.textContent = durum.dataset.metin.replace("{saat}", t.toLocaleTimeString(loc, { hour: "2-digit", minute: "2-digit" }));
      }
    };
    var al = function () {
      fetch(serit.dataset.canli, { cache: "no-store" }).then(function (r) { return r.json(); }).then(yaz)
        .catch(function () { if (durum && durum.dataset.hata) durum.textContent = durum.dataset.hata; });
    };
    al(); setInterval(function () { if (!doc.hidden) al(); }, 300000);
  }

  /* article charts (Chart.js) */
  var tuvaller = doc.querySelectorAll("canvas[data-grafik]");
  if (tuvaller.length && window.Chart) {
    var cv = function (n) { return getComputedStyle(root).getPropertyValue(n).trim(); };
    var grafikler = [];
    var ciz = function (c) {
      var g = JSON.parse(c.dataset.grafik);
      var renk = [cv("--signal"), cv("--ink"), cv("--t-sigorta"), cv("--t-servis-agi"), cv("--t-liderlik")];
      var f = function (v) {
        var n = Number(v), s = Math.abs(n).toLocaleString(g.sayi || loc), eksi = n < 0 ? "\u2212" : "";
        return g.birim === "%" && root.lang === "tr" ? eksi + "%" + s : eksi + s + (g.birim || "");
      };
      Chart.defaults.font.family = cv("--sans");
      return new Chart(c, {
        type: g.tip === "line" ? "line" : "bar",
        data: { labels: g.etiketler, datasets: g.seriler.map(function (s, i) {
          return { label: s.ad, data: s.degerler,
            backgroundColor: g.tip === "line" ? renk[i % 5] : s.degerler.map(function (v) { return v < 0 ? cv("--down") : renk[i % 5]; }),
            borderColor: renk[i % 5], borderWidth: g.tip === "line" ? 2.5 : 0, borderRadius: 0, tension: .25, pointRadius: g.tip === "line" ? 3 : 0,
            maxBarThickness: 64 };
        }) },
        options: { responsive: true, maintainAspectRatio: false, animation: azHareket ? false : { duration: 900, easing: "easeOutQuart" },
          plugins: { legend: { display: g.seriler.length > 1, align: "start", labels: { color: cv("--ink"), boxWidth: 10, boxHeight: 10 } },
            tooltip: { backgroundColor: cv("--ink"), titleColor: cv("--paper"), bodyColor: cv("--paper"), cornerRadius: 0, displayColors: false,
              callbacks: { label: function (ctx) { return (ctx.dataset.label ? ctx.dataset.label + ": " : "") + f(ctx.parsed.y); } } } },
          scales: { x: { ticks: { color: cv("--ink-2") }, grid: { display: false }, border: { color: cv("--ink") } },
                    y: { ticks: { color: cv("--ink-2"), callback: f }, grid: { color: cv("--rule") }, border: { display: false } } } }
      });
    };
    var basla = function (c) { if (!c._grafik) { c._grafik = ciz(c); grafikler.push(c); } };
    if ("IntersectionObserver" in window && !azHareket) {
      var go = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { basla(e.target); go.unobserve(e.target); } });
      }, { rootMargin: "0px 0px -15% 0px" });
      tuvaller.forEach(function (c) { go.observe(c); });
    } else tuvaller.forEach(basla);
    doc.addEventListener("temadegisti", function () {
      grafikler.forEach(function (c) { c._grafik.destroy(); c._grafik = ciz(c); });
    });
  }
})();
