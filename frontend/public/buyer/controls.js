function notice(message, canUndo = false) {
  document.querySelector(".notice")?.remove();
  const el = document.createElement("div");
  el.className = "notice";
  el.setAttribute("role", "status");
  el.innerHTML = message + (canUndo ? btn("Undo", "revert()", "bare") : "");
  document.body.append(el);
  setTimeout(() => el.remove(), canUndo ? 4500 : 2300);
}
function saveQuery(button) {
  h.saved = button.ariaPressed === "true" ? null : { ...q };
  render();
  notice(h.saved ? "Search saved to Activity" : "Saved search removed");
}
function sortLabel(value) {
  return (
    {
      "Highest appreciation":"Price growth",
      "Lowest price": "Price (low)",
      "Highest price": "Price (high)",
      "Space per dirham": "Price/m²",
    }[value] || value
  );
}
function pick(key, anchor) {
  const options = {
    intent: modes,
    property: ["Apartment", "Villa", "Townhouse"],
    category: ["", "Commercial"],
    completion: statuses,
    beds: bedChoices,
    sort: [
      "Best match",
      "Largest area",
      ...(mode()==="Invest"?["Highest yield","Highest appreciation"]:[]),
      "Newest",
      "Lowest price",
      "Highest price",
      "Space per dirham",
    ],
  }[key];
  const multi = key === "beds";
  // Committing a pending bedroom edit replaces the header during this click.
  if (!anchor.isConnected) {
    anchor = document.querySelector(`button[onclick="pick('${key}',this)"]`);
    if (!anchor) return;
  }
  const strip = $(".chips");
  const menu = document.createElement("div");
  menu.popover = "manual";
  menu.className = "quickMenu " + key;
  anchor.setAttribute("aria-expanded", "true");
  function position() {
    const box = anchor.getBoundingClientRect();
    const bounds = strip.contains(anchor)
      ? strip.getBoundingClientRect()
      : { left: 0, right: innerWidth };
    const start = Math.max(box.left, bounds.left, 0);
    const end = Math.min(box.right, bounds.right, innerWidth);
    if (!anchor.isConnected || end <= start) return menu.hidePopover();
    const width = Math.min(innerWidth - 20, key === "sort" ? 218 : 244);
    const center = (start + end) / 2;
    const left = Math.max(
      10,
      Math.min(innerWidth - width - 10, center - width / 2),
    );
    menu.style.width = width + "px";
    menu.style.left = left + "px";
    menu.style.setProperty(
      "--tip",
      Math.min(width - 28, Math.max(28, center - left)) + "px",
    );
    const below = innerHeight - box.bottom - 20;
    const above = box.top - 20;
    const up = below < menu.scrollHeight && above > below;
    menu.classList.toggle("up", up);
    menu.style.maxHeight = (up ? above : below) + "px";
    menu.style.top =
      (up ? box.top - menu.offsetHeight - 10 : box.bottom + 10) + "px";
  }
  const initial = q;
  let current = q;

  function draw() {
    menu.replaceChildren();
    for (const v of options) {
      const selected =
        key === "intent"
          ? mode() === v
          : multi
            ? bedValues(current.beds).includes(v)
            : (current[key] || "") === v;
      const label = multi
        ? bedLabel(v)
        : key === "sort"
          ? sortLabel(v)
          : v || (key === "category" ? "Residential" : "Off-plan & Ready");
      const el = document.createElement("button");
      el.setAttribute("aria-pressed", selected);
      el.textContent = label;
      if (!["intent", "sort", "category"].includes(key) && v) {
        const count = countHomes(
          { ...current, [key]: v, ...(multi ? { extra: 0 } : {}) },
          mode(),
        );
        el.innerHTML += "<small>" + count + "</small>";
      }
      el.onclick = () => {
        if (multi)
          return updateBeds(toggleBedrooms(current.beds,v));
        const offset = strip.scrollLeft;
        menu.hidePopover();
        if (key === "intent") return chooseMode(v);
        apply({ ...q, [key]: v });
        $(".chips").scrollLeft = offset;
      };
      menu.append(el);
    }
    if (multi || key === "property") {
      const clear = document.createElement("button");
      clear.className = "resetOption";
      clear.textContent = "×  Clear all";
      clear.disabled = !current[key];
      clear.onclick = () => {
        if (multi) return updateBeds(0);
        menu.hidePopover();
        apply({ ...q, property: "" });
      };
      menu.append(clear);
    }
  }
  function updateBeds(beds) {
    current = { ...current, beds, extra: 0 };
    draw();
    anchor.classList.toggle("chosen", !!beds);
    anchor.innerHTML =
      icon("beds") + (beds ? beds + " beds" : "Bedrooms") + icon("down");
    $(".count b").textContent =
      totalLabel(current, mode()) +
      " for " +
      (mode() === "Rent" ? "rent" : "sale");
  }
  draw();
  document.body.append(menu);
  menu.showPopover();
  // Use a single click for dismissal and activation. Native light dismissal
  // otherwise closes on pointer-up and the subsequent click reopens the menu.
  function outside(event) {
    if (menu.contains(event.target)) return;
    if (anchor.contains(event.target)) event.stopPropagation();
    menu.hidePopover();
  }
  function escape(event) {
    if (event.key !== "Escape") return;
    event.stopPropagation();
    menu.hidePopover();
    anchor.focus({ preventScroll: true });
  }
  const listeners = new AbortController();
  const opts = { signal: listeners.signal };
  document.addEventListener("click", outside, { ...opts, capture: true });
  document.addEventListener("keydown", escape, { ...opts, capture: true });
  strip.addEventListener("scroll", position, opts);
  window.addEventListener("resize", position, opts);
  window.addEventListener("scroll", () => menu.hidePopover(), opts);
  const observer = new ResizeObserver(position);
  observer.observe(anchor);
  menu.addEventListener("beforetoggle", (e) => {
    if (e.newState !== "closed") return;
    listeners.abort();
    observer.disconnect();
    anchor.setAttribute("aria-expanded", "false");
    if (current !== initial) {
      const offset = strip.scrollLeft;
      apply(current);
      $(".chips").scrollLeft = offset;
    }
    queueMicrotask(() => menu.remove());
  });
  position();
}
function priceLabel() {
  return q.min && q.max
    ? mil(q.min) + " – " + mil(q.max) + " AED"
    : q.min
      ? "From " + mil(q.min)
      : q.max
        ? "Up to " + mil(q.max)
        : "Price";
}
function priceSheet() {
  const base = { ...q, min: 0, max: 0 };
  const prices = matches(base).map((r) => r.p);
  const step = mode() === "Rent" ? 1000 : 10000;
  const start = Math.max(
    0,
    Math.floor(
      (Math.min(
        ...items.map((r) => r.p),
        q.min || Infinity,
        q.max || Infinity,
      ) *
        0.9) /
        step,
    ) * step,
  );
  const end =
    Math.ceil(
      Math.max(
        start + step * 10,
        q.min,
        q.max,
        ...prices,
        ...items.map((r) => r.p),
      ) / step,
    ) * step;
  const bins = Array(40).fill(0);
  for (const price of prices)
    bins[Math.min(39, Math.floor(((price - start) / (end - start)) * 40))]++;
  modal(
    "Price range",
    `
    <div class="bounds"><span>Min<strong></strong></span><span>Max<strong></strong></span></div>
    <div class="hist">${bins.map((n) => '<i style="height:' + (n / Math.max(1, ...bins)) * 100 + '%"></i>').join("")}</div>
    <div class="track">${["Minimum", "Maximum"].map((label) => `<input aria-label="${label} slider" type=range min=${start} max=${end} step=${step}>`).join("")}</div>
    <div class="amounts"><input inputmode=numeric aria-label="Minimum AED" placeholder="No min"> → <input inputmode=numeric aria-label="Maximum AED" placeholder="No max"></div>
    <div class="priceActions"><button class=bare>Clear all</button><button class=primary></button></div>`,
    "priceSheet",
  );
  const ranges = d.querySelectorAll(".track input"),
    fields = d.querySelectorAll(".amounts input");
  const show = d.querySelector(".primary");
  const values = [q.min, q.max];
  function sync() {
    const [min, max] = values;
    const next = { ...base, min, max };
    const cap = max || end;
    const span = end - start;
    for (const i of [0, 1]) {
      fields[i].value = values[i] ? values[i].toLocaleString("en-US") : "";
      ranges[i].value = i ? cap : min;
      d.querySelectorAll("strong")[i].textContent = values[i]
        ? money(values[i])
        : "Any";
    }
    ranges[0].style.zIndex = min >= end - step ? "2" : "1";
    const track = d.querySelector(".track");
    track.style.setProperty(
      "--a",
      Math.max(0, Math.min(100, ((min - start) / span) * 100)) + "%",
    );
    track.style.setProperty(
      "--b",
      Math.max(0, Math.min(100, ((cap - start) / span) * 100)) + "%",
    );
    d.querySelectorAll(".hist i").forEach((bar, i) =>
      bar.classList.toggle(
        "lit",
        start + ((i + 1) * span) / 40 >= min && start + (i * span) / 40 <= cap,
      ),
    );
    show.disabled = !!max && min > max;
    show.textContent = show.disabled
      ? "Check price range"
      : "Show " + totalLabel(next, mode());
    show.onclick = () => apply(next);
  }
  for (const i of [0, 1]) {
    ranges[i].oninput = () => {
      const n = +ranges[i].value;
      values[i] = i
        ? n === end
          ? 0
          : Math.max(values[0], step, n)
        : n === start
          ? 0
          : Math.min(n, values[1] || end);
      sync();
    };
    fields[i].oninput = () => {
      const el = fields[i],
        rest = el.value.length - el.selectionStart;
      values[i] = Number(el.value.replace(/\D/g, "").slice(0, 10));
      sync();
      const pos = Math.max(0, el.value.length - rest);
      el.setSelectionRange(pos, pos);
    };
  }
  d.querySelector(".priceActions .bare").onclick = () => {
    values.fill(0);
    sync();
  };
  sync();
}
