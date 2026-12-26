(function(){
  "use strict";
  var $ = function(s, r){ return (r || document).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;
  function track(name){ try { if (window.zaraz) zaraz.track(name); } catch (e) {} }

  // Drama / Comedia: cambia colores, portada y vídeos. Se recuerda y se puede compartir con ?modo=comedia
  function setModo(m, save){
    root.setAttribute("data-modo", m);
    $$("[data-set-modo]").forEach(function(b){ b.setAttribute("aria-pressed", String(b.getAttribute("data-set-modo") === m)); });
    if (save) { try { localStorage.setItem("jj-modo", m); } catch (e) {} track("modo-" + m); }
  }
  setModo(root.getAttribute("data-modo") || "drama", false);
  window.addEventListener("hashchange", function(){ if (location.hash === "#comedia") setModo("comedia", true); if (location.hash === "#drama") setModo("drama", true); });
  $$("[data-set-modo]").forEach(function(b){
    b.addEventListener("click", function(){ setModo(b.getAttribute("data-set-modo"), true); });
  });

  // Reproductor: los vídeos se abren aquí mismo, sin salir de la web
  var player = $(".player");
  if (player && player.showModal && !root.hasAttribute("data-preview")) {
    var box = $(".player__box", player);
    var close = function(){ box.innerHTML = ""; if (player.open) player.close(); };
    $$("[data-yt]").forEach(function(a){
      a.addEventListener("click", function(e){
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        var id = a.getAttribute("data-yt");
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0&modestbranding=1&playsinline=1";
        f.title = a.getAttribute("data-title") || "Vídeo";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        box.innerHTML = ""; box.appendChild(f);
        $(".player__t", player).textContent = a.getAttribute("data-title") || "";
        $(".player__yt", player).href = "https://www.youtube.com/watch?v=" + id;
        player.showModal();
        track("play-" + id);
      });
    });
    $(".player__x", player).addEventListener("click", close);
    player.addEventListener("close", function(){ box.innerHTML = ""; });
    player.addEventListener("click", function(e){ if (e.target === player) close(); });
  }

  // Visor de fotos del book
  var visor = $(".visor"), items = $$(".book__item"), at = 0;
  function show(i){
    at = (i + items.length) % items.length;
    var a = items[at], img = $(".visor__fig img", visor);
    img.src = a.getAttribute("data-full");
    img.alt = a.getAttribute("data-alt") || "";
    var dl = $(".visor__dl", visor);
    dl.href = a.getAttribute("href");
    dl.textContent = a.getAttribute("data-dl");
  }
  if (visor && visor.showModal && items.length) {
    items.forEach(function(a, i){
      a.addEventListener("click", function(e){ e.preventDefault(); show(i); visor.showModal(); track("foto"); });
    });
    $(".visor__close", visor).addEventListener("click", function(){ visor.close(); });
    $(".visor__prev", visor).addEventListener("click", function(){ show(at - 1); });
    $(".visor__next", visor).addEventListener("click", function(){ show(at + 1); });
    visor.addEventListener("keydown", function(e){
      if (e.key === "ArrowLeft") show(at - 1);
      if (e.key === "ArrowRight") show(at + 1);
    });
    visor.addEventListener("click", function(e){ if (e.target === visor) visor.close(); });
  }

  // Pedir self-tape: prepara un email a la representante con los datos del proyecto
  $$(".selftape form").forEach(function(form){
    form.addEventListener("submit", function(e){
      e.preventDefault();
      var v = function(n){ return (form.elements[n].value || "").trim() || "—"; };
      var subject = form.getAttribute("data-subject").replace("{proyecto}", v("proyecto"));
      var body = form.getAttribute("data-body")
        .replace("{proyecto}", v("proyecto")).replace("{personaje}", v("personaje"))
        .replace("{fecha}", v("fecha")).replace("{casting}", v("casting"))
        .replace(/\\n/g, "\n");
      track("selftape");
      window.location.href = "mailto:" + form.getAttribute("data-to") + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
  });

  // Barra fija en el móvil: aparece cuando la portada sale de pantalla
  var dock = $(".dock"), hero = $(".hero");
  if (dock && hero && "IntersectionObserver" in window) {
    new IntersectionObserver(function(en){ dock.classList.toggle("is-on", !en[0].isIntersecting); }, {threshold: 0.05}).observe(hero);
  }

  $$("[data-track]").forEach(function(a){ a.addEventListener("click", function(){ track(a.getAttribute("data-track")); }); });
})();
