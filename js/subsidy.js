/* Archer Solar — PM Surya Ghar subsidy calculator.
   Residential: Rs 30,000/kW up to 2 kW, Rs 18,000/kW for capacity
   from 2 to 3 kW, central cap Rs 78,000.
   Group housing society / RWA: Rs 18,000/kW, max Rs 90 lakh up to 500 kW. */
(function(){
  var root = document.getElementById("subsidyCalc");
  if(!root) return;

  var mode = "home";
  var slider   = root.querySelector("[data-sub-slider]");
  var sizeOut  = root.querySelector("[data-sub-size]");
  var amtOut   = root.querySelector("[data-sub-amount]");
  var noteOut  = root.querySelector("[data-sub-note]");
  var capOut   = root.querySelector("[data-sub-cap]");
  var barOut   = root.querySelector("[data-sub-bar]");
  var modeBtns = root.querySelectorAll("[data-sub-mode]");
  var unitOut  = root.querySelector("[data-sub-unit]");

  function inr(n){ return "₹" + Math.round(n).toLocaleString("en-IN"); }

  function residential(kw){
    var first = Math.min(kw, 2) * 30000;
    var next  = Math.max(0, Math.min(kw, 3) - 2) * 18000;
    return Math.min(first + next, 78000);
  }
  function society(kw){
    return Math.min(kw * 18000, 9000000);
  }

  function setFill(el){
    var min = +el.min, max = +el.max, val = +el.value;
    el.style.setProperty("--fill", (((val - min) / (max - min)) * 100) + "%");
  }

  function render(){
    var kw = parseFloat(slider.value);
    var amount, capped, capText;

    if(mode === "home"){
      amount  = residential(kw);
      capped  = kw >= 3;
      capText = "Central residential subsidy is capped at " + inr(78000) + " for systems of 3 kW and above.";
      noteOut.textContent = kw < 1
        ? "Systems below 1 kW attract proportionally lower assistance."
        : (capped
            ? "You reach the maximum central subsidy at 3 kW. A larger system won't increase it — but may still make sense if your consumption needs the extra generation."
            : "Currently ₹30,000 per kW up to 2 kW, then ₹18,000 per kW up to 3 kW.");
    } else {
      amount  = society(kw);
      capped  = kw >= 500;
      capText = "Stated maximum of " + inr(9000000) + " for eligible systems up to 500 kW.";
      noteOut.textContent = "Group housing societies and RWAs: currently ₹18,000 per kW for eligible common-facility installations.";
    }

    sizeOut.textContent = (kw % 1 === 0 ? kw : kw.toFixed(1)) + " kW";
    amtOut.textContent  = inr(amount);
    capOut.textContent  = capText;

    var max = mode === "home" ? 78000 : 9000000;
    barOut.style.width = Math.min(100, (amount / max) * 100) + "%";
    barOut.classList.toggle("full", capped);
    setFill(slider);
  }

  modeBtns.forEach(function(btn){
    btn.addEventListener("click", function(){
      modeBtns.forEach(function(b){ b.classList.remove("selected"); });
      btn.classList.add("selected");
      mode = btn.getAttribute("data-sub-mode");
      if(mode === "home"){
        slider.min = 1; slider.max = 10; slider.step = 0.5; slider.value = 3;
        unitOut.textContent = "Rooftop system size (1 – 10 kW)";
      } else {
        slider.min = 10; slider.max = 500; slider.step = 10; slider.value = 100;
        unitOut.textContent = "Society system size (10 – 500 kW)";
      }
      render();
    });
  });

  slider.addEventListener("input", render);
  render();
})();
