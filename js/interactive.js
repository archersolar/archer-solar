/* ===========================================================
   ARCHER SOLAR — interactive widgets
   Each block is self-contained and exits if its markup isn't on
   the page. Nothing here asserts a figure the site doesn't
   already publish; the two modelled widgets label themselves
   as indicative and defer to a site survey.
   =========================================================== */
(function(){
"use strict";
var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
var clamp = function(v, a, b){ return Math.max(a, Math.min(b, v)); };


/* ---------------------------------------------------------------
   1 · SUN PATH — where the day's generation actually comes from
   Relative output only: a raised cosine peaking at solar noon.
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-sunpath]");
  if(!root) return;
  var svg   = root.querySelector("svg");
  var sun   = root.querySelector("[data-sp-sun]");
  var beam  = root.querySelector("[data-sp-beam]");
  var mark  = root.querySelector("[data-sp-mark]");
  var fill  = root.querySelector("[data-sp-fill]");
  var tOut  = root.querySelector("[data-sp-time]");
  var pOut  = root.querySelector("[data-sp-out]");
  var nOut  = root.querySelector("[data-sp-note]");
  var slider= root.querySelector("[data-sp-slider]");

  var CX = 360, CY = 262, RX = 292, RY = 186;      // the sun's arc
  var BASE = 262, TOP = 96, X0 = 68, X1 = 652;      // the curve's plot box
  var RISE = 6.5, SET = 18.5, NOON = 12.5;

  function out(t){
    if(t <= RISE || t >= SET) return 0;
    return Math.pow(Math.cos(((t - NOON) / ((SET - RISE) / 2)) * (Math.PI / 2)), 1.25);
  }
  function px(t){ return X0 + (X1 - X0) * (t - 5) / 14; }
  function arcPos(t){
    var a = Math.PI + Math.PI * (t - 5) / 14;
    return {x: CX + RX * Math.cos(a), y: CY + RY * Math.sin(a)};
  }
  function label(t){
    var h = Math.floor(t), m = Math.round((t - h) * 60);
    if(m === 60){ h += 1; m = 0; }
    return (h < 10 ? "0" : "") + h + ":" + (m < 10 ? "0" : "") + m;
  }

  /* the generation curve is drawn once */
  var d = "M" + px(RISE) + " " + BASE;
  for(var t = RISE; t <= SET + 0.001; t += 0.25){
    d += "L" + px(t).toFixed(1) + " " + (BASE - out(t) * (BASE - TOP)).toFixed(1);
  }
  d += "L" + px(SET) + " " + BASE + "Z";
  root.querySelector("[data-sp-curve]").setAttribute("d", d);

  function render(){
    var t = parseFloat(slider.value);
    var o = out(t), p = arcPos(t);
    sun.setAttribute("cx", p.x.toFixed(1));
    sun.setAttribute("cy", p.y.toFixed(1));
    beam.setAttribute("cx", p.x.toFixed(1));
    beam.setAttribute("cy", p.y.toFixed(1));
    beam.setAttribute("opacity", (0.15 + o * 0.5).toFixed(2));
    var mx = px(t);
    mark.setAttribute("x1", mx.toFixed(1)); mark.setAttribute("x2", mx.toFixed(1));
    mark.setAttribute("y2", (BASE - o * (BASE - TOP)).toFixed(1));
    fill.setAttribute("width", Math.max(0, mx - X0).toFixed(1));
    tOut.textContent = label(t);
    pOut.textContent = Math.round(o * 100) + "% of peak";
    nOut.textContent = o === 0
      ? "Outside daylight hours — the array isn't generating."
      : o > 0.85 ? "Close to peak. This is when a daytime load is worth the most."
      : o > 0.45 ? "Generating well, but below peak."
      : "Low sun angle — output falls away quickly at the ends of the day.";
    root.style.setProperty("--sp-fill", (((t - 5) / 14) * 100) + "%");
  }
  slider.addEventListener("input", render);
  render();

  /* run through the day once, when it first comes into view */
  if(!reduce){
    var played = false;
    new IntersectionObserver(function(es, io){
      es.forEach(function(e){
        if(!e.isIntersecting || played) return;
        played = true; io.disconnect();
        var from = 6.5, to = 18.5, dur = 4200, start = null;
        requestAnimationFrame(function run(ts){
          if(start === null) start = ts;
          var k = clamp((ts - start) / dur, 0, 1);
          slider.value = from + (to - from) * k;
          render();
          if(k < 1) requestAnimationFrame(run);
        });
      });
    }, {threshold:.4}).observe(root);
  }
})();


/* ---------------------------------------------------------------
   2 · ORIENTATION & SHADING — indicative relative yield
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-orient]");
  if(!root) return;
  /* Relative to a south-facing array at the local optimum tilt.
     Gujarat sits near 23°N, where the orientation penalty is milder
     than at high latitudes. Planning figures, not a simulation. */
  var AZ = {S:1.00, SE:0.97, SW:0.97, E:0.89, W:0.89, NE:0.79, NW:0.79, N:0.73};
  var SHADE = {none:1.00, light:0.92, moderate:0.80, heavy:0.62};
  var SHADE_TXT = {none:"an unshaded roof", light:"light shading for part of the day",
                   moderate:"moderate shading", heavy:"heavy shading"};
  var OPT = 23;

  var az = "S", shade = "none";
  var tilt   = root.querySelector("[data-or-tilt]");
  var tiltOut= root.querySelector("[data-or-tiltval]");
  var pct    = root.querySelector("[data-or-pct]");
  var barIn  = root.querySelector("[data-or-bar]");
  var note   = root.querySelector("[data-or-note]");
  var array  = root.querySelector("[data-or-array]");
  var needle = root.querySelector("[data-or-needle]");
  var DEG = {N:0, NE:45, E:90, SE:135, S:180, SW:225, W:270, NW:315};

  function tiltFactor(v){ return clamp(1 - Math.pow(Math.abs(v - OPT) / 46, 1.7) * 0.30, 0.6, 1); }

  function render(){
    var v = parseFloat(tilt.value);
    var y = AZ[az] * tiltFactor(v) * SHADE[shade];
    var p = Math.round(y * 100);
    pct.textContent = p + "%";
    barIn.style.width = p + "%";
    tiltOut.textContent = v + "°";
    needle.setAttribute("transform", "rotate(" + DEG[az] + " 90 90)");
    array.setAttribute("transform", "rotate(" + DEG[az] + " 90 90)");
    note.textContent = "A " + az + "-facing array at " + v + "° with " + SHADE_TXT[shade] +
      " yields roughly " + p + "% of what the same array would make facing south at " + OPT + "°.";
    root.querySelectorAll("[data-or-az]").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-or-az") === az);
    });
    root.querySelectorAll("[data-or-shade]").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-or-shade") === shade);
    });
  }
  root.querySelectorAll("[data-or-az]").forEach(function(b){
    b.addEventListener("click", function(){ az = b.getAttribute("data-or-az"); render(); });
  });
  root.querySelectorAll("[data-or-shade]").forEach(function(b){
    b.addEventListener("click", function(){ shade = b.getAttribute("data-or-shade"); render(); });
  });
  tilt.addEventListener("input", render);
  render();
})();


/* ---------------------------------------------------------------
   3 · DAY / NIGHT — where the energy comes from, either side of sunset
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-daynight]");
  if(!root) return;
  var btns = root.querySelectorAll("[data-dn]");
  var timer = null;
  function set(mode){
    root.setAttribute("data-mode", mode);
    btns.forEach(function(b){ b.classList.toggle("on", b.getAttribute("data-dn") === mode); });
  }
  btns.forEach(function(b){
    b.addEventListener("click", function(){
      if(timer){ clearInterval(timer); timer = null; }
      set(b.getAttribute("data-dn"));
    });
  });
  set("day");
  if(!reduce){
    new IntersectionObserver(function(es, io){
      es.forEach(function(e){
        if(!e.isIntersecting || timer) return;
        io.disconnect();
        timer = setInterval(function(){
          set(root.getAttribute("data-mode") === "day" ? "night" : "day");
        }, 4200);
      });
    }, {threshold:.4}).observe(root);
  }
})();


/* ---------------------------------------------------------------
   4 · BEFORE / AFTER — drag the divider
   --------------------------------------------------------------- */
(function(){
  document.querySelectorAll("[data-ba]").forEach(function(root){
    var frame = root.querySelector(".ba-frame");
    var top   = root.querySelector(".ba-top");
    var grip  = root.querySelector(".ba-grip");
    var range = root.querySelector("[data-ba-range]");
    function set(p){
      p = clamp(p, 2, 98);
      top.style.setProperty("--ba-w", p + "%");
      grip.style.left = p + "%";
      if(range) range.value = p;
    }
    function fromEvent(e){
      var r = frame.getBoundingClientRect();
      set(((e.clientX - r.left) / r.width) * 100);
    }
    var dragging = false;
    frame.addEventListener("pointerdown", function(e){
      dragging = true; frame.setPointerCapture(e.pointerId); fromEvent(e);
    });
    frame.addEventListener("pointermove", function(e){ if(dragging) fromEvent(e); });
    frame.addEventListener("pointerup",   function(){ dragging = false; });
    frame.addEventListener("pointercancel", function(){ dragging = false; });
    if(range) range.addEventListener("input", function(){ set(parseFloat(range.value)); });
    set(50);
  });
})();


/* ---------------------------------------------------------------
   5 · JOURNEY RAIL — where you are in a long page
   --------------------------------------------------------------- */
(function(){
  var rail = document.querySelector("[data-journey]");
  if(!rail) return;
  var links = [].slice.call(rail.querySelectorAll("a[href^='#']"));
  var targets = links.map(function(a){ return document.getElementById(a.getAttribute("href").slice(1)); });
  if(targets.some(function(t){ return !t; })){ rail.remove(); return; }

  function sync(){
    var y = window.scrollY + window.innerHeight * 0.34;
    var active = 0;
    targets.forEach(function(t, i){ if(t.offsetTop <= y) active = i; });
    links.forEach(function(a, i){ a.classList.toggle("on", i === active); });
    var doc = document.documentElement;
    var p = doc.scrollTop / (doc.scrollHeight - doc.clientHeight || 1);
    rail.style.setProperty("--jp", clamp(p, 0, 1) * 100 + "%");
    rail.classList.toggle("show", window.scrollY > window.innerHeight * 0.7);
  }
  window.addEventListener("scroll", sync, {passive:true});
  window.addEventListener("resize", sync);
  sync();
})();


/* ---------------------------------------------------------------
   6 · COUNT-UP — numbers that arrive rather than appear
   --------------------------------------------------------------- */
(function(){
  var els = document.querySelectorAll("[data-count-up]");
  if(!els.length) return;
  if(reduce) return;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(!e.isIntersecting) return;
      io.unobserve(e.target);
      var el = e.target;
      var raw = el.textContent.trim();
      var num = parseFloat(raw.replace(/[^0-9.]/g, ""));
      if(isNaN(num)) return;
      var pre = raw.slice(0, raw.search(/[0-9]/));
      var post = raw.slice(raw.search(/[0-9]/) + String(raw.match(/[0-9.,]+/)[0]).length);
      var dp = (raw.match(/\.(\d+)/) || ["", ""])[1].length;
      var start = null, dur = 1300;
      requestAnimationFrame(function step(ts){
        if(!start) start = ts;
        var k = clamp((ts - start) / dur, 0, 1);
        var eased = 1 - Math.pow(1 - k, 3);
        var v = num * eased;
        el.textContent = pre + (dp ? v.toFixed(dp) : Math.round(v).toLocaleString("en-IN")) + post;
        if(k < 1) requestAnimationFrame(step);
        else el.textContent = raw;
      });
    });
  }, {threshold:.6});
  els.forEach(function(el){ io.observe(el); });
})();

})();
