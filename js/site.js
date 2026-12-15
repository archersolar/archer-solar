
(function(){
  /* header shadow on scroll */
  var header = document.getElementById("siteHeader");
  window.addEventListener("scroll", function(){
    header.classList.toggle("scrolled", window.scrollY > 8);
  });

  /* desktop dropdown nav */
  var navItems = document.querySelectorAll(".nav-item[data-nav]");
  navItems.forEach(function(item){
    var btn = item.querySelector(".nav-link");
    btn.addEventListener("click", function(e){
      e.stopPropagation();
      var wasOpen = item.classList.contains("open");
      navItems.forEach(function(other){ other.classList.remove("open"); });
      if(!wasOpen) item.classList.add("open");
    });
  });
  document.addEventListener("click", function(){
    navItems.forEach(function(item){ item.classList.remove("open"); });
  });
  document.addEventListener("keydown", function(e){
    if(e.key === "Escape") navItems.forEach(function(item){ item.classList.remove("open"); });
  });

  /* mobile menu */
  var mobileMenu = document.getElementById("mobileMenu");
  var navToggle = document.getElementById("navToggle");
  var mobileMenuClose = document.getElementById("mobileMenuClose");
  var mobileMenuBackdrop = document.getElementById("mobileMenuBackdrop");
  function openMobileMenu(){ mobileMenu.classList.add("open"); document.body.style.overflow = "hidden"; }
  function closeMobileMenu(){ mobileMenu.classList.remove("open"); document.body.style.overflow = ""; }
  if(navToggle){
    navToggle.addEventListener("click", openMobileMenu);
    mobileMenuClose.addEventListener("click", closeMobileMenu);
    mobileMenuBackdrop.addEventListener("click", closeMobileMenu);
  }
  document.querySelectorAll(".mobile-acc-head").forEach(function(head){
    head.addEventListener("click", function(){
      var acc = head.parentElement;
      var body = acc.querySelector(".mobile-acc-body");
      var wasOpen = acc.classList.contains("open");
      document.querySelectorAll(".mobile-acc.open").forEach(function(other){
        other.classList.remove("open");
        other.querySelector(".mobile-acc-body").style.maxHeight = null;
      });
      if(!wasOpen){
        acc.classList.add("open");
        body.style.maxHeight = body.scrollHeight + "px";
      }
    });
  });

  /* scroll reveal */
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var revealEls = document.querySelectorAll(".reveal");
  if(reduceMotion){
    revealEls.forEach(function(el){ el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(entry.isIntersecting){ entry.target.classList.add("in"); io.unobserve(entry.target); }
      });
    }, {threshold:.12, rootMargin:"0px 0px -40px 0px"});
    revealEls.forEach(function(el){ io.observe(el); });

    /* IntersectionObserver only fires when an element actually crosses the
       viewport. Landing on a #hash — or the browser restoring a scroll
       position — jumps straight past everything in between, and those
       sections stay at opacity 0 for good. Sweep anything already scrolled
       past and reveal it. */
    var ticking = false;
    function sweep(){
      ticking = false;
      var limit = window.innerHeight;
      revealEls.forEach(function(el){
        if(el.classList.contains("in")) return;
        if(el.getBoundingClientRect().top < limit){
          el.classList.add("in");
          io.unobserve(el);
        }
      });
    }
    function queueSweep(){
      if(ticking) return;
      ticking = true;
      requestAnimationFrame(sweep);
    }
    window.addEventListener("scroll", queueSweep, {passive:true});
    window.addEventListener("hashchange", function(){ setTimeout(sweep, 60); });
    window.addEventListener("load", function(){ setTimeout(sweep, 60); });
    setTimeout(sweep, 0);
  }

  /* hero stat counters */
  function animateCounter(el){
    var target = parseFloat(el.getAttribute("data-count"));
    var suffix = el.getAttribute("data-suffix") || "";
    if(reduceMotion){ el.textContent = target + suffix; return; }
    var start = null, duration = 1200;
    function step(ts){
      if(!start) start = ts;
      var p = Math.min((ts-start)/duration, 1);
      var eased = 1 - Math.pow(1-p, 3);
      var val = Math.round(target * eased);
      el.textContent = val + suffix;
      if(p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var counted = false;
  var statsEl = document.querySelector(".hero-stats");
  if(statsEl){
    var cio = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(entry.isIntersecting && !counted){
          counted = true;
          statsEl.querySelectorAll("[data-count]").forEach(animateCounter);
          cio.disconnect();
        }
      });
    }, {threshold:.5});
    cio.observe(statsEl);
  }

  /* FAQ accordion */
  document.querySelectorAll(".faq-item").forEach(function(item){
    var q = item.querySelector(".faq-q");
    var a = item.querySelector(".faq-a");
    q.addEventListener("click", function(){
      var isOpen = item.classList.contains("open");
      document.querySelectorAll(".faq-item.open").forEach(function(openItem){
        if(openItem !== item){
          openItem.classList.remove("open");
          openItem.querySelector(".faq-a").style.maxHeight = null;
        }
      });
      if(isOpen){
        item.classList.remove("open");
        a.style.maxHeight = null;
      } else {
        item.classList.add("open");
        a.style.maxHeight = a.scrollHeight + "px";
      }
    });
  });

  /* bill range pill selector */
  var heroBillOptions = document.getElementById("heroBillOptions");
  var heroBillInput = document.getElementById("heroBill");
  if(heroBillOptions){
    heroBillOptions.querySelectorAll(".bill-opt").forEach(function(btn){
      btn.addEventListener("click", function(){
        heroBillOptions.querySelectorAll(".bill-opt").forEach(function(b){ b.classList.remove("selected"); });
        btn.classList.add("selected");
        heroBillInput.value = btn.textContent;
        heroBillOptions.classList.remove("invalid");
      });
    });
  }

  /* lead form handling (client-side only — wire up to your CRM / Meta Lead endpoint) */
  function handleLeadForm(formId, successId){
    var form = document.getElementById(formId);
    var success = document.getElementById(successId);
    if(!form) return;
    form.addEventListener("submit", function(e){
      e.preventDefault();
      if(!form.checkValidity()){ form.reportValidity(); return; }
      var billInput = form.querySelector("#heroBill");
      if(billInput && !billInput.value){
        heroBillOptions.classList.add("invalid");
        heroBillOptions.scrollIntoView({behavior: reduceMotion ? "auto" : "smooth", block:"center"});
        return;
      }
      // TODO: send lead data to your CRM / webhook / Meta Conversions API here.
      // if (typeof fbq === "function") { fbq('track', 'Lead'); }
      form.parentElement.style.display = "none";
      success.classList.add("show");
    });
  }
  handleLeadForm("heroForm", "heroSuccess");

  /* generic lead forms on inner pages:
     <form data-lead-success="someSuccessId"> ... </form>
     optional pill group: <div class="bill-options" data-pill-target="hiddenInputId"> */
  document.querySelectorAll("[data-pill-target]").forEach(function(group){
    var target = document.getElementById(group.getAttribute("data-pill-target"));
    group.querySelectorAll(".bill-opt").forEach(function(btn){
      btn.addEventListener("click", function(){
        group.querySelectorAll(".bill-opt").forEach(function(b){ b.classList.remove("selected"); });
        btn.classList.add("selected");
        if(target){ target.value = btn.getAttribute("data-val") || btn.textContent.trim(); }
        group.classList.remove("invalid");
      });
    });
  });

  document.querySelectorAll("form[data-lead-success]").forEach(function(form){
    var success = document.getElementById(form.getAttribute("data-lead-success"));
    form.addEventListener("submit", function(e){
      e.preventDefault();
      var pillGroup = form.querySelector("[data-pill-target]");
      if(pillGroup){
        var hidden = document.getElementById(pillGroup.getAttribute("data-pill-target"));
        if(hidden && hidden.required && !hidden.value){
          pillGroup.classList.add("invalid");
          pillGroup.scrollIntoView({behavior: reduceMotion ? "auto" : "smooth", block:"center"});
          return;
        }
      }
      if(!form.checkValidity()){ form.reportValidity(); return; }

      var btn = form.querySelector('button[type="submit"]');
      var btnText = btn ? btn.textContent : "";
      if(btn){ btn.disabled = true; btn.textContent = "Sending\u2026"; }
      showFormError(form, null);

      sendLead(form).then(function(){
        /* GA4 conversion. Fires only after Web3Forms confirms delivery, so a
           failed send never counts as a lead. Guarded because the tag may be
           blocked by an ad blocker. */
        if(window.gtag){
          gtag('event', 'generate_lead', {
            form_location: window.location.pathname,
            form_id: form.id || form.getAttribute("data-lead-success") || "unknown"
          });
        }
        /* Meta Pixel Lead, same rule: only after confirmed delivery. */
        if(window.fbq){ fbq('track', 'Lead'); }
        var wrap = form.closest("[data-form-wrap]") || form.parentElement;
        wrap.style.display = "none";
        if(success){
          success.classList.add("show");
          success.scrollIntoView({behavior: reduceMotion ? "auto" : "smooth", block:"center"});
        }
      }).catch(function(err){
        // never show a success screen for a lead that did not send
        if(btn){ btn.disabled = false; btn.textContent = btnText; }
        showFormError(form,
          "Sorry \u2014 we could not send that just now. Please call " +
          "1800 203 7191 or WhatsApp 80000 41003 and we will pick it up straight away.");
        if(window.console) console.error("Lead submission failed:", err);
      });
    });
  });

  /* ---- Savings Calculator logic ---- */
  var ANCHORS = [
    {bill:500,  kw:2.16,  roof:128, monthly:2895,  yearly:34736,  lifetime:868404,   co2:2540,  trees:85,  dist:22680},
    {bill:4000, kw:3.78,  roof:224, monthly:5066,  yearly:60788,  lifetime:1519709,  co2:4445,  trees:148, dist:39690},
    {bill:5000, kw:4.86,  roof:288, monthly:6513,  yearly:78156,  lifetime:1953909,  co2:5715,  trees:191, dist:51030},
    {bill:5600, kw:5.4,   roof:320, monthly:7237,  yearly:86840,  lifetime:2171012,  co2:6350,  trees:212, dist:56700},
    {bill:6000, kw:7.02,  roof:416, monthly:9408,  yearly:112893, lifetime:2822317,  co2:8256,  trees:275, dist:73710},
    {bill:7600, kw:10.26, roof:608, monthly:13750, yearly:164997, lifetime:4124925,  co2:12066, trees:402, dist:107730}
  ];
  var CITY_PREFIX = {
    "380":"Ahmedabad","382":"Gandhinagar","390":"Vadodara","391":"Vadodara",
    "395":"Surat","394":"Surat","360":"Rajkot","361":"Jamnagar",
    "364":"Bhavnagar","370":"Kutch","363":"Morbi","384":"Mehsana"
  };
  function lerp(a,b,t){ return a + (b-a)*t; }
  function computeFor(bill){
    if(bill <= ANCHORS[0].bill) return ANCHORS[0];
    var last = ANCHORS[ANCHORS.length-1];
    if(bill >= last.bill) return last;
    for(var i=0;i<ANCHORS.length-1;i++){
      var a = ANCHORS[i], b = ANCHORS[i+1];
      if(bill >= a.bill && bill <= b.bill){
        var t = (bill - a.bill) / (b.bill - a.bill);
        return {
          kw: lerp(a.kw,b.kw,t), roof: lerp(a.roof,b.roof,t),
          monthly: lerp(a.monthly,b.monthly,t), yearly: lerp(a.yearly,b.yearly,t),
          lifetime: lerp(a.lifetime,b.lifetime,t), co2: lerp(a.co2,b.co2,t),
          trees: lerp(a.trees,b.trees,t), dist: lerp(a.dist,b.dist,t)
        };
      }
    }
    return last;
  }
  function inr(n){ return "₹" + Math.round(n).toLocaleString("en-IN"); }
  function num(n){ return Math.round(n).toLocaleString("en-IN"); }

  var calcHeroSlider = document.getElementById("calcHeroSlider");
  var calcSlider = document.getElementById("calcBillSlider");
  var calcPill = document.getElementById("calcBillPill");
  var calcHeroBillLabel = document.getElementById("calcHeroBillLabel");
  var calcPinInput = document.getElementById("calcPincode");
  var calcCityHint = document.getElementById("calcCityHint");
  var calcHeroAmountEl = document.getElementById("calcHeroAmount");
  var calcCurrentDisplayed = 0;

  function setFill(el){
    var min = +el.min, max = +el.max, val = +el.value;
    el.style.setProperty("--fill", (((val-min)/(max-min))*100) + "%");
  }
  function animateCount(el, from, to, duration){
    if(reduceMotion){ el.textContent = inr(to); calcCurrentDisplayed = to; return; }
    var start = null;
    function step(ts){
      if(!start) start = ts;
      var p = Math.min((ts - start) / duration, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      var val = from + (to - from) * eased;
      el.textContent = inr(val);
      if(p < 1){ requestAnimationFrame(step); }
      else { el.textContent = inr(to); calcCurrentDisplayed = to; }
    }
    requestAnimationFrame(step);
  }
  function renderCalc(bill, animateHero){
    var r = computeFor(bill);
    document.getElementById("calcSysSize").textContent = r.kw.toFixed(2) + " kW";
    document.getElementById("calcRoofArea").textContent = num(r.roof) + " sq. ft.";
    document.getElementById("calcMonthlySave").textContent = inr(r.monthly);
    document.getElementById("calcYearlySave").textContent = inr(r.yearly);
    document.getElementById("calcLifetimeSave").textContent = inr(r.lifetime);
    document.getElementById("calcCo2").textContent = num(r.co2) + " Kg";
    document.getElementById("calcTrees").textContent = num(r.trees);
    document.getElementById("calcDistance").textContent = num(r.dist) + " Kms";
    calcHeroBillLabel.textContent = "₹" + bill.toLocaleString("en-IN");
    if(animateHero){ animateCount(calcHeroAmountEl, calcCurrentDisplayed, r.lifetime, 900); }
    var units = Math.round(bill / 8);
    document.getElementById("calcBillUnits").textContent = units + " units";
    document.getElementById("calcBillUnits2").textContent = "~0 units";
    document.getElementById("calcBillBefore").textContent = inr(bill);
    var afterBill = Math.max(0, Math.round(bill * 0.08));
    document.getElementById("calcBillAfter").textContent = inr(afterBill);
  }
  function syncFrom(source){
    var bill = parseInt(source.value, 10);
    calcHeroSlider.value = bill; setFill(calcHeroSlider);
    calcSlider.value = bill; setFill(calcSlider);
    calcPill.textContent = "₹" + bill.toLocaleString("en-IN");
    renderCalc(bill, true);
  }
  function renderCity(){
    var v = calcPinInput.value.trim();
    var prefix3 = v.slice(0,3);
    calcCityHint.textContent = (v.length === 6 && CITY_PREFIX[prefix3]) ? CITY_PREFIX[prefix3] : "";
  }
  if(calcHeroSlider && calcSlider){
    calcHeroSlider.addEventListener("input", function(){ syncFrom(calcHeroSlider); });
    calcSlider.addEventListener("input", function(){ syncFrom(calcSlider); });
    calcPinInput.addEventListener("input", renderCity);
    setFill(calcHeroSlider); setFill(calcSlider);
    renderCalc(500, false);
    calcHeroAmountEl.textContent = "₹0";
    renderCity();

    var played = false;
    var obs = new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(entry.isIntersecting && !played){
          played = true;
          animateCount(calcHeroAmountEl, 0, computeFor(parseInt(calcHeroSlider.value,10)).lifetime, 1400);
          obs.disconnect();
        }
      });
    }, {threshold:0.4});
    obs.observe(document.querySelector(".calc-hero"));
  }
})();

/* ---- horizontal rails: arrow controls + edge state ---- */
(function(){
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-rail]").forEach(function(wrap){
    var rail = wrap.querySelector(".rail");
    var prev = wrap.querySelector("[data-rail-prev]");
    var next = wrap.querySelector("[data-rail-next]");
    if(!rail || !prev || !next) return;
    var card = rail.querySelector(".rail-card");
    var step = card ? card.offsetWidth + 20 : 320;

    function sync(){
      prev.disabled = rail.scrollLeft < 8;
      next.disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 8;
    }
    function go(dir){
      rail.scrollBy({left: dir * step, behavior: reduceMotion ? "auto" : "smooth"});
    }
    prev.addEventListener("click", function(){ go(-1); });
    next.addEventListener("click", function(){ go(1); });
    rail.addEventListener("scroll", sync, {passive:true});
    window.addEventListener("resize", function(){
      card = rail.querySelector(".rail-card");
      step = card ? card.offsetWidth + 20 : 320;
      sync();
    });
    sync();
  });
})();

/* ---- infographics draw when they're properly in view ----
   The shared .reveal observer fires at 12% visibility, which for a tall chart
   card means the animation finishes below the fold. Charts get their own
   trigger at 35% so the bars are actually seen growing. */
(function(){
  var charts = document.querySelectorAll("[data-chart]");
  if(!charts.length) return;
  if(window.matchMedia("(prefers-reduced-motion: reduce)").matches){
    charts.forEach(function(c){ c.classList.add("drawn"); });
    return;
  }
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(e.isIntersecting){ e.target.classList.add("drawn"); io.unobserve(e.target); }
    });
  }, {threshold:.35});
  charts.forEach(function(c){ io.observe(c); });
})();

/* The sticky mobile CTA and the calculator's buttons point at #get-started,
   which only exists on the homepage. Off the homepage, send them to the page's
   own lead form instead — and to Contact for the few pages that have none. */
(function(){
  var links = document.querySelectorAll('a[href="#get-started"]');
  if (!links.length || document.getElementById("get-started")) return;
  var form = document.querySelector("form[data-lead-success]");
  var host = form && form.closest("section[id]");
  var target = host ? "#" + host.id : "contact-us.html#form";
  links.forEach(function(a){ a.setAttribute("href", target); });
})();

/* Blog index: "browse by category" filter. The featured card is the promoted
   copy of one post, so it steps aside as soon as a category is chosen. */
(function(){
  var chips = document.querySelectorAll("[data-filter]");
  if(!chips.length) return;
  var cards = document.querySelectorAll(".gridwrap .gcard");
  var feat  = document.querySelector(".feat");
  var none  = document.querySelector(".noresults");
  function apply(cat){
    var shown = 0;
    cards.forEach(function(c){
      var hit = (cat === "all") || (c.getAttribute("data-cat") === cat);
      c.hidden = !hit;
      if(hit) shown++;
    });
    if(feat) feat.style.display = (cat === "all") ? "" : "none";
    if(none) none.style.display = shown ? "none" : "block";
  }
  chips.forEach(function(chip){
    chip.addEventListener("click", function(){
      chips.forEach(function(c){ c.classList.remove("on"); c.setAttribute("aria-pressed","false"); });
      chip.classList.add("on"); chip.setAttribute("aria-pressed","true");
      apply(chip.getAttribute("data-filter"));
    });
  });
})();


/* ---------------------------------------------------------------
   LEAD DELIVERY
   Static hosting has no backend, so submissions are posted to a form
   relay that emails them on. Paste the access key from web3forms.com
   below (free, no account — they email you a key) and every form on
   the site starts delivering to the inbox tied to that key.
   Until a key is set the forms refuse to fake a success.
   --------------------------------------------------------------- */
var LEAD_ENDPOINT   = "https://api.web3forms.com/submit";
var LEAD_ACCESS_KEY = "deb47b7b-0334-4c5a-9b8e-e57d403a1838";

/* Inputs on this site carry ids and placeholders rather than name
   attributes, so build a readable payload from whatever labels exist. */
function leadFields(form){
  var out = {};
  Array.prototype.forEach.call(form.elements, function(el){
    if(!el.name && !el.id) return;
    if(el.type === "submit" || el.type === "button") return;
    if(el.type === "checkbox" && !el.checked) return;
    var value = el.value;
    if(value == null || String(value).trim() === "") return;
    var label = "";
    var lab = el.id ? form.querySelector('label[for="' + el.id + '"]') : null;
    if(lab) label = lab.textContent.trim();
    if(!label) label = el.getAttribute("placeholder") || "";
    if(!label && el.previousElementSibling) label = el.previousElementSibling.textContent.trim();
    if(!label) label = el.name || el.id;
    out[label.replace(/\s+/g, " ").slice(0, 60)] = value;
  });
  return out;
}

function sendLead(form){
  if(!LEAD_ACCESS_KEY || LEAD_ACCESS_KEY.indexOf("PASTE-") === 0){
    return Promise.reject(new Error(
      "No form access key set. Add LEAD_ACCESS_KEY in js/site.js."));
  }
  var payload = leadFields(form);
  payload.access_key = LEAD_ACCESS_KEY;
  payload.subject    = "New website enquiry \u2014 " + (document.title.split("|")[0] || "").trim();
  payload.from_name  = "Archer Solar website";
  payload["Page"]    = location.pathname.replace(/^\//, "") || "index.html";
  payload["Form"]    = form.id || "(unnamed)";
  payload.botcheck   = "";

  return fetch(LEAD_ENDPOINT, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Accept": "application/json" },
    body: JSON.stringify(payload)
  }).then(function(res){
    return res.json().catch(function(){ return {}; }).then(function(data){
      if(res.ok && data.success !== false) return data;
      throw new Error(data.message || ("HTTP " + res.status));
    });
  });
}

function showFormError(form, message){
  var box = form.querySelector(".form-error");
  if(!message){ if(box) box.remove(); return; }
  if(!box){
    box = document.createElement("p");
    box.className = "form-error";
    box.setAttribute("role", "alert");
    var btn = form.querySelector('button[type="submit"]');
    if(btn && btn.parentNode) btn.parentNode.insertBefore(box, btn);
    else form.appendChild(box);
  }
  box.textContent = message;
}
