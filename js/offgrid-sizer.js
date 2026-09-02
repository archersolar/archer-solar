/* Archer Solar — off-grid load & backup sizer.
   Sizes from the actual load profile, then maps to the published
   indicative project bands. No invented pricing. */
(function(){
  var root = document.getElementById("ogSizer");
  if(!root) return;

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var APPLIANCES = [
    {id:"light",  name:"LED Lights",        watts:10,   qty:10, hours:6,  icon:"M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.4.9 1 .9 1.6V16h5.2v-.5c0-.6.3-1.2.9-1.6A6 6 0 0 0 12 3z"},
    {id:"fan",    name:"Ceiling Fans",      watts:60,   qty:5,  hours:8,  icon:"M12 12c0-3 1-5 3.5-5S19 9 17 11s-5 1-5 1zm0 0c3 0 5 1 5 3.5S15 19 13 17s-1-5-1-5zm0 0c0 3-1 5-3.5 5S5 15 7 13s5-1 5-1zm0 0c-3 0-5-1-5-3.5S9 5 11 7s1 5 1 5z"},
    {id:"fridge", name:"Refrigerator",      watts:150,  qty:1,  hours:10, icon:"M6 2h12v20H6zM6 9h12M9 5.5v2M9 12.5v3"},
    {id:"tv",     name:"Television",        watts:100,  qty:1,  hours:4,  icon:"M3 5h18v12H3zM8 21h8M12 17v4"},
    {id:"wifi",   name:"Wi-Fi / Router",    watts:15,   qty:1,  hours:24, icon:"M5 12.5a10 10 0 0 1 14 0M8 15.8a5.5 5.5 0 0 1 8 0M12 19h.01"},
    {id:"pump",   name:"Water Pump",        watts:750,  qty:1,  hours:2,  icon:"M6 21V10l6-4 6 4v11M9 21v-6h6v6M12 3v3"},
    {id:"ac",     name:"Air Conditioner",   watts:1500, qty:0,  hours:6,  icon:"M3 6h18v8H3zM6 17l2-3M12 18v-4M18 17l-2-3"},
    {id:"washer", name:"Washing Machine",   watts:500,  qty:0,  hours:1,  icon:"M5 3h14v18H5zM8 6h.01M11 6h.01M12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"},
    {id:"pc",     name:"Computer / Laptop", watts:120,  qty:0,  hours:6,  icon:"M4 5h16v10H4zM2 19h20"},
    {id:"kitchen",name:"Kitchen Appliances",watts:500,  qty:0,  hours:1,  icon:"M6 3v18M6 3c-1.5 0-2.5 1.5-2.5 3.5S4.5 10 6 10M18 3v6.5c0 1.4-1 2.5-2 2.5v9"}
  ];

  /* Indicative project bands as published on this page — mapped by system size,
     never computed. Keeps the estimator honest. */
  var BANDS = [
    {kw:1,  label:"1 kW",   range:"₹1.5 – 2.5 lakh",  note:"Small home / essential loads"},
    {kw:2,  label:"2 kW",   range:"₹2.5 – 4 lakh",    note:"Small home / backup loads"},
    {kw:3,  label:"3 kW",   range:"₹3.5 – 5.5 lakh",  note:"Home / farmhouse"},
    {kw:5,  label:"5 kW",   range:"₹5 – 8 lakh",      note:"Larger home / farmhouse"},
    {kw:10, label:"10 kW",  range:"₹9 – 14 lakh",     note:"Larger property / commercial"},
    {kw:20, label:"20 kW+", range:"Project-specific", note:"Commercial / industrial"}
  ];

  var PEAK_SUN_HOURS = 4.2;   /* Gujarat planning figure */
  var SYSTEM_LOSSES  = 0.80;  /* array to load */
  var USABLE_DOD     = 0.80;  /* usable fraction of rated battery */
  var ROUNDTRIP      = 0.90;  /* charge/discharge efficiency */

  var state = { days: 1, items: {} };
  APPLIANCES.forEach(function(a){ state.items[a.id] = {qty:a.qty, hours:a.hours}; });

  var listEl   = root.querySelector("[data-og-list]");
  var daysEls  = root.querySelectorAll("[data-og-days]");
  var out = {
    energy:  root.querySelector("[data-og-energy]"),
    solar:   root.querySelector("[data-og-solar]"),
    battery: root.querySelector("[data-og-battery]"),
    inverter:root.querySelector("[data-og-inverter]"),
    band:    root.querySelector("[data-og-band]"),
    bandsize:root.querySelector("[data-og-bandsize]"),
    bandnote:root.querySelector("[data-og-bandnote]"),
    summary: root.querySelector("[data-og-summary]")
  };

  function svgIcon(d){
    return '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
           'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>';
  }

  APPLIANCES.forEach(function(a){
    var row = document.createElement("div");
    row.className = "og-row";
    row.innerHTML =
      '<div class="og-ico">'+svgIcon(a.icon)+'</div>' +
      '<div class="og-name"><b>'+a.name+'</b><span>'+a.watts+' W each</span></div>' +
      '<div class="og-ctrl">' +
        '<button type="button" class="og-btn" data-act="dec" aria-label="Decrease '+a.name+'">–</button>' +
        '<span class="og-qty" data-qty>'+a.qty+'</span>' +
        '<button type="button" class="og-btn" data-act="inc" aria-label="Increase '+a.name+'">+</button>' +
      '</div>' +
      '<div class="og-hours"><input type="number" min="0" max="24" step="0.5" value="'+a.hours+'" ' +
        'aria-label="Hours per day for '+a.name+'"><span>hrs/day</span></div>';

    row.querySelector('[data-act="dec"]').addEventListener("click", function(){
      state.items[a.id].qty = Math.max(0, state.items[a.id].qty - 1);
      row.querySelector("[data-qty]").textContent = state.items[a.id].qty;
      row.classList.toggle("off", state.items[a.id].qty === 0);
      render();
    });
    row.querySelector('[data-act="inc"]').addEventListener("click", function(){
      state.items[a.id].qty = Math.min(99, state.items[a.id].qty + 1);
      row.querySelector("[data-qty]").textContent = state.items[a.id].qty;
      row.classList.remove("off");
      render();
    });
    row.querySelector(".og-hours input").addEventListener("input", function(){
      var v = parseFloat(this.value);
      state.items[a.id].hours = (isNaN(v) || v < 0) ? 0 : Math.min(24, v);
      render();
    });
    if(a.qty === 0) row.classList.add("off");
    listEl.appendChild(row);
  });

  daysEls.forEach(function(btn){
    btn.addEventListener("click", function(){
      daysEls.forEach(function(b){ b.classList.remove("selected"); });
      btn.classList.add("selected");
      state.days = parseFloat(btn.getAttribute("data-og-days"));
      render();
    });
  });

  function compute(){
    var wh = 0, peak = 0;
    APPLIANCES.forEach(function(a){
      var it = state.items[a.id];
      wh   += a.watts * it.qty * it.hours;
      peak += a.watts * it.qty;
    });
    var dailyKwh = wh / 1000;
    var solarKw  = dailyKwh / (PEAK_SUN_HOURS * SYSTEM_LOSSES);
    var battKwh  = (dailyKwh * state.days) / (USABLE_DOD * ROUNDTRIP);
    /* diversity: not everything runs at once, but size for surge headroom */
    var invKw    = Math.max(1, (peak / 1000) * 0.7 * 1.25);
    return {dailyKwh:dailyKwh, solarKw:solarKw, battKwh:battKwh, invKw:invKw};
  }

  function bandFor(kw){
    for(var i=0;i<BANDS.length;i++){ if(kw <= BANDS[i].kw) return BANDS[i]; }
    return BANDS[BANDS.length-1];
  }

  function fmt(n, dp){ return n.toFixed(dp === undefined ? 1 : dp); }

  function render(){
    var r = compute();
    /* band from the displayed (rounded) array size so the two never disagree */
    var shownSolar = parseFloat(fmt(r.solarKw));
    var band = bandFor(shownSolar);
    out.energy.textContent   = fmt(r.dailyKwh) + " kWh";
    out.solar.textContent    = fmt(r.solarKw) + " kW";
    out.battery.textContent  = fmt(r.battKwh) + " kWh";
    out.inverter.textContent = fmt(r.invKw) + " kW";
    out.band.textContent     = band.range;
    out.bandsize.textContent = band.label;
    out.bandnote.textContent = band.note;
    out.summary.textContent  =
      "Roughly a " + band.label + " off-grid system with about " + fmt(r.battKwh) +
      " kWh of storage for " + state.days + (state.days === 1 ? " day" : " days") + " of autonomy.";
  }

  render();
})();
