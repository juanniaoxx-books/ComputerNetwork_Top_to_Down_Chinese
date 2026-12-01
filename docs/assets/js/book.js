/* 数据库系统概念 · 阅读增强脚本
 * - 正文字号调节（A A A，记忆在 localStorage）
 * - 顶部阅读进度条
 * - 插图点击放大
 * - 页头「四卷 / 附录」下拉菜单
 */
(function () {
  "use strict";

  var doc$ = typeof document$ !== "undefined" && document$.subscribe
    ? document$
    : { subscribe: function (fn) { if (document.readyState !== "loading") { fn(); } else { document.addEventListener("DOMContentLoaded", fn); } } };

  var SCALES = [0.94, 1, 1.08];
  var STORE_KEY = "book-scale-index";

  function applyScale(idx) {
    var i = Math.max(0, Math.min(SCALES.length - 1, idx));
    document.documentElement.style.setProperty("--book-scale", String(SCALES[i]));
    try { localStorage.setItem(STORE_KEY, String(i)); } catch (e) { /* ignore */ }
    var ctl = document.querySelector(".font-ctl");
    if (ctl) {
      ctl.querySelectorAll(".font-btn").forEach(function (b, k) {
        b.classList.toggle("on", k === i);
        b.setAttribute("aria-pressed", k === i ? "true" : "false");
      });
    }
  }

  function buildFontCtl() {
    if (document.querySelector(".font-ctl")) { return; }
    var ctl = document.createElement("div");
    ctl.className = "font-ctl";
    ctl.setAttribute("role", "group");
    ctl.setAttribute("aria-label", "正文字号");
    ["A", "A", "A"].forEach(function (label, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "font-btn";
      b.dataset.i = String(i);
      b.textContent = label;
      b.title = ["小号字", "标准字", "大号字"][i];
      b.setAttribute("aria-label", ["小号字", "中号字", "大号字"][i]);
      b.addEventListener("click", function () { applyScale(i); });
      ctl.appendChild(b);
    });
    document.body.appendChild(ctl);
    var saved = 1;
    try {
      var v = localStorage.getItem(STORE_KEY);
      if (v !== null) { saved = parseInt(v, 10) || 1; }
    } catch (e) { /* ignore */ }
    applyScale(saved);
  }

  function buildProgress() {
    if (document.querySelector(".read-progress")) { return; }
    var bar = document.createElement("div");
    bar.className = "read-progress";
    bar.innerHTML = "<i></i>";
    document.body.appendChild(bar);
    var fill = bar.querySelector("i");
    var ticking = false;
    function update() {
      ticking = false;
      var doc = document.documentElement;
      var top = window.scrollY || doc.scrollTop;
      var height = doc.scrollHeight - window.innerHeight;
      var pct = height > 0 ? Math.min(1, Math.max(0, top / height)) : 0;
      fill.style.width = (pct * 100).toFixed(2) + "%";
    }
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  function buildZoom() {
    var mask = document.querySelector(".img-mask");
    if (!mask) {
      mask = document.createElement("div");
      mask.className = "img-mask";
      mask.innerHTML = '<img alt=""><span class="img-hint">点击任意处关闭 · Esc</span>';
      document.body.appendChild(mask);
      mask.addEventListener("click", function () { mask.classList.remove("show"); });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { mask.classList.remove("show"); }
      });
    }
    var big = mask.querySelector("img");
    document.querySelectorAll(".book-figure img").forEach(function (img) {
      if (img.dataset.zoomBound) { return; }
      img.dataset.zoomBound = "1";
      img.classList.add("zoomable");
      img.addEventListener("click", function () {
        big.src = img.currentSrc || img.src;
        big.alt = img.alt || "";
        mask.classList.add("show");
      });
    });
  }

  function buildDropdowns() {
    var drops = document.querySelectorAll(".booknav-drop");
    if (!drops.length) { return; }
    if (!document.body.dataset.booknavBound) {
      document.body.dataset.booknavBound = "1";
      document.addEventListener("click", function (e) {
        document.querySelectorAll(".booknav-drop[open]").forEach(function (d) {
          if (!d.contains(e.target)) { d.removeAttribute("open"); }
        });
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
          document.querySelectorAll(".booknav-drop[open]").forEach(function (d) { d.removeAttribute("open"); });
        }
      });
    }
    drops.forEach(function (d) {
      if (d.dataset.bound) { return; }
      d.dataset.bound = "1";
      d.addEventListener("toggle", function () {
        if (d.open) {
          drops.forEach(function (o) { if (o !== d) { o.removeAttribute("open"); } });
        }
      });
    });
  }

  function init() {
    buildFontCtl();
    buildProgress();
    buildZoom();
    buildDropdowns();
  }

  doc$.subscribe(init);
})();
