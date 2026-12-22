// Lightbox sem dependências. Sem JS, os links da galeria abrem o arquivo diretamente.
(function () {
  var dlg = document.getElementById("lightbox");
  if (!dlg || !dlg.showModal) return;
  var stage = dlg.querySelector(".lb-stage");
  var links = [], idx = 0, opener = null;

  function show(i) {
    idx = (i + links.length) % links.length;
    var a = links[idx], el;
    stage.textContent = "";
    if (a.dataset.type === "video") {
      el = document.createElement("video");
      el.controls = true; el.autoplay = true; el.playsInline = true;
      el.poster = a.dataset.poster;
      [[a.href, "video/mp4"], [a.dataset.webm, "video/webm"]].forEach(function (s) {
        var src = document.createElement("source"); src.src = s[0]; src.type = s[1]; el.appendChild(src);
      });
    } else {
      el = document.createElement("img");
      el.src = a.href; el.alt = a.dataset.alt || "";
    }
    stage.appendChild(el);
  }
  function open(group, a) {
    links = Array.prototype.slice.call(group.querySelectorAll("a"));
    opener = a; show(links.indexOf(a));
    dlg.querySelector(".lb-prev").hidden = dlg.querySelector(".lb-next").hidden = links.length < 2;
    dlg.showModal();
  }
  document.querySelectorAll(".gallery").forEach(function (g) {
    g.addEventListener("click", function (e) {
      var a = e.target.closest("a"); if (!a) return;
      e.preventDefault(); open(g, a);
    });
  });
  dlg.querySelector(".lb-close").onclick = function () { dlg.close(); };
  dlg.querySelector(".lb-prev").onclick = function () { show(idx - 1); };
  dlg.querySelector(".lb-next").onclick = function () { show(idx + 1); };
  dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") show(idx - 1);
    if (e.key === "ArrowRight") show(idx + 1);
  });
  dlg.addEventListener("close", function () { stage.textContent = ""; if (opener) opener.focus(); });
})();
