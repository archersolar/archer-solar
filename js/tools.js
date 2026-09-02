/* ===========================================================
   ARCHER SOLAR — page tools
   Four small utilities. All of them are pure logic or real
   geography; none asserts a consumption or savings figure.
   =========================================================== */
(function(){
"use strict";

/* ---------------------------------------------------------------
   1 · NEAREST OFFICE — by Gujarat PIN prefix
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-pinfind]");
  if(!root) return;

  var OFFICES = {
    ahmedabad:   {name:"Ahmedabad", addr:"408 Shilp One, Khyati Circle, Thaltej – Shilaj Road, Thaltej 380059",
                  maps:"408+Shilp+One+Khyati+Circle+Thaltej+Ahmedabad+380059"},
    gandhinagar: {name:"Gandhinagar", addr:"Pandit Dindayal Upadhyay Marg, Kudasan, Gandhinagar 382419",
                  maps:"Pandit+Dindayal+Upadhyay+Marg+Kudasan+Gandhinagar+382419"},
    vadodara:    {name:"Vadodara", addr:"316, Third Floor, Red Coral Complex, Airport Harni Road, Near GADA Circle",
                  maps:"Red+Coral+Complex+Airport+Harni+Road+GADA+Circle+Vadodara"},
    godhra:      {name:"Godhra", addr:"S/4 Trimurti Complex, Gayatri Chokdi, Vavadi, Bujarg Village, Godhra 389001",
                  maps:"Trimurti+Complex+Gayatri+Chokdi+Vavadi+Godhra+389001"},
    lunawada:    {name:"Lunawada", addr:"101, Palace Society, Lunawada 389230",
                  maps:"Palace+Society+Lunawada+389230"}
  };
  /* Gujarat postal prefixes mapped to whichever office is closest by road. */
  var PIN = {
    "380":"ahmedabad","381":"ahmedabad","382":"gandhinagar","383":"gandhinagar",
    "384":"gandhinagar","385":"gandhinagar","386":"gandhinagar",
    "387":"vadodara","388":"vadodara","392":"vadodara","393":"vadodara",
    "390":"vadodara","391":"vadodara","394":"vadodara","395":"vadodara","396":"vadodara",
    "389":"godhra",
    "360":"ahmedabad","361":"ahmedabad","362":"ahmedabad","363":"ahmedabad","364":"ahmedabad",
    "365":"ahmedabad","370":"ahmedabad","371":"ahmedabad"
  };
  /* Checked before the 3-digit table: Lunawada and Santrampur sit inside the
     389xxx block but have their own office, closer than Godhra. */
  var PIN4 = {"3892":"lunawada"};

  var input = root.querySelector("[data-pin-input]");
  var out   = root.querySelector("[data-pin-out]");
  var name  = root.querySelector("[data-pin-name]");
  var addr  = root.querySelector("[data-pin-addr]");
  var link  = root.querySelector("[data-pin-map]");
  var msg   = root.querySelector("[data-pin-msg]");

  function render(){
    var v = (input.value || "").replace(/\D/g, "").slice(0, 6);
    input.value = v;
    if(v.length < 3){
      out.classList.remove("show");
      msg.textContent = v.length ? "Keep going — six digits." : "";
      return;
    }
    var key = PIN4[v.slice(0, 4)] || PIN[v.slice(0, 3)];
    if(!key){
      out.classList.remove("show");
      msg.textContent = v.slice(0,1) === "3"
        ? "That PIN is in Gujarat but outside our usual patch. Call us — we may still cover it."
        : "That doesn't look like a Gujarat PIN code. We install across Gujarat.";
      return;
    }
    var o = OFFICES[key];
    name.textContent = o.name;
    addr.textContent = o.addr;
    link.href = "https://maps.google.com/?q=" + o.maps;
    out.classList.add("show");
    msg.textContent = v.length === 6 ? "" : "Six digits gives us the most accurate answer.";
  }
  input.addEventListener("input", render);
  render();
})();


/* ---------------------------------------------------------------
   2 · WHO TO TALK TO — routes an enquiry to the right channel
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-router]");
  if(!root) return;
  var PLANS = {
    quote:    {ch:"WhatsApp your latest electricity bill", why:"A bill photo is the single fastest route to a real number — we can size a system from it before anyone visits.",
               ready:["Latest electricity bill","Your PIN code","Rough idea of your roof area"],
               cta:"WhatsApp Us", href:"https://wa.me/918000041003"},
    commercial:{ch:"Call the commercial line", why:"Commercial sizing depends on sanctioned load and operating hours, which is a conversation rather than a form.",
               ready:["Last 3–6 months of bills","Sanctioned load","Operating hours","Rooftop area"],
               cta:"Call 1800 203 7191", href:"tel:18002037191"},
    society:  {ch:"Email the committee's details", why:"Society projects involve several people, so a written trail everyone can forward works better than a phone call.",
               ready:["Common-area bills","Number of flats and lifts","Terrace area","Committee contact"],
               cta:"Email Us", href:"mailto:info@archersolar.in"},
    subsidy:  {ch:"Call — eligibility is quick to check", why:"Whether you qualify depends on your connection and equipment, and we can usually tell you in one call.",
               ready:["Latest electricity bill","Consumer number","Whether you've applied on the portal"],
               cta:"Call 1800 203 7191", href:"tel:18002037191"},
    service:  {ch:"Call the service line", why:"If an existing system isn't performing, we want to get someone to it rather than trade messages.",
               ready:["Installation address","Roughly when it was installed","What you're seeing"],
               cta:"Call 1800 203 7191", href:"tel:18002037191"},
    partner:  {ch:"Use the partner form", why:"Partnership enquiries go to a different team than customer enquiries.",
               ready:["Your business type","Where you operate","The kind of work you already do"],
               cta:"Become a Partner", href:"become-a-partner.html"}
  };
  var out  = root.querySelector("[data-router-out]");
  var ch   = root.querySelector("[data-router-ch]");
  var why  = root.querySelector("[data-router-why]");
  var list = root.querySelector("[data-router-list]");
  var cta  = root.querySelector("[data-router-cta]");

  root.querySelectorAll("[data-route]").forEach(function(b){
    b.addEventListener("click", function(){
      root.querySelectorAll("[data-route]").forEach(function(x){ x.classList.remove("on"); });
      b.classList.add("on");
      var p = PLANS[b.getAttribute("data-route")];
      ch.textContent = p.ch;
      why.textContent = p.why;
      list.innerHTML = p.ready.map(function(r){
        return '<li><svg width="16" height="16" viewBox="0 0 24 24" fill="none">' +
               '<path d="M4 12.5l5 5L20 7" stroke="currentColor" stroke-width="2.8" ' +
               'stroke-linecap="round" stroke-linejoin="round"/></svg>' + r + '</li>';
      }).join("");
      cta.textContent = p.cta + " →";
      cta.href = p.href;
      out.classList.add("show");
    });
  });
})();


/* ---------------------------------------------------------------
   3 · SOCIETY READINESS — what a committee needs before a proposal
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-readiness]");
  if(!root) return;
  var boxes = [].slice.call(root.querySelectorAll("input[type=checkbox]"));
  var bar   = root.querySelector("[data-rd-bar]");
  var pct   = root.querySelector("[data-rd-pct]");
  var msg   = root.querySelector("[data-rd-msg]");
  var todo  = root.querySelector("[data-rd-todo]");

  function render(){
    var done = boxes.filter(function(b){ return b.checked; });
    var p = Math.round(done.length / boxes.length * 100);
    bar.style.width = p + "%";
    pct.textContent = p + "%";
    var missing = boxes.filter(function(b){ return !b.checked; })
                       .map(function(b){ return b.getAttribute("data-label"); });
    if(p === 100){
      msg.textContent = "That's everything. We can put a proper proposal together from this.";
      todo.innerHTML = "";
    } else {
      msg.textContent = done.length
        ? "Good start. Gather the rest and the proposal gets a lot more specific."
        : "Tick what your committee already has to hand.";
      todo.innerHTML = "<b>Still to gather:</b> " + missing.join(" · ");
    }
    root.classList.toggle("complete", p === 100);
  }
  boxes.forEach(function(b){ b.addEventListener("change", render); });
  render();
})();


/* ---------------------------------------------------------------
   4 · PARTNERSHIP MODEL — matches a business type to a model
   --------------------------------------------------------------- */
(function(){
  var root = document.querySelector("[data-models]");
  if(!root) return;
  var MAP = {
    electrical: {model:"Installation Partner", alt:"Sales Partner",
      why:"You already do the electrical work. The natural fit is executing alongside our team rather than handing the whole job over."},
    builder:    {model:"Business / Channel Partner", alt:"Sales Partner",
      why:"Developments come in batches, so a standing arrangement beats quoting each one from scratch."},
    architect:  {model:"Referral Partner", alt:"Business / Channel Partner",
      why:"You shape the decision early but don't want to carry delivery risk. Refer it and stay the trusted advisor."},
    dealer:     {model:"Sales Partner", alt:"Business / Channel Partner",
      why:"You have the customer relationships and the storefront. We supply the technical side behind you."},
    consultant: {model:"Referral Partner", alt:"Business / Channel Partner",
      why:"Independence matters to your clients. A referral keeps that clean."},
    owner:      {model:"Referral Partner", alt:"Sales Partner",
      why:"Start with introductions and no obligation. If the volume builds, we can formalise it."}
  };
  var out   = root.querySelector("[data-models-out]");
  var model = root.querySelector("[data-models-model]");
  var why   = root.querySelector("[data-models-why]");
  var alt   = root.querySelector("[data-models-alt]");

  root.querySelectorAll("[data-biz]").forEach(function(b){
    b.addEventListener("click", function(){
      root.querySelectorAll("[data-biz]").forEach(function(x){ x.classList.remove("on"); });
      b.classList.add("on");
      var m = MAP[b.getAttribute("data-biz")];
      model.textContent = m.model;
      why.textContent = m.why;
      alt.textContent = "Also worth discussing: " + m.alt + ".";
      out.classList.add("show");
    });
  });
})();

})();
