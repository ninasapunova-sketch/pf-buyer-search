const images = [
  "0.jpg",
  "",
  "2.jpg",
  "3.jpg",
  "4.jpg",
  "",
  "",
  "",
  "",
  ...Array.from({ length: 9 }, (_, i) => i + ".webp"),
];
const paths = {
  hiddenTab:"M2 2l20 20M9 5q8-2 13 7l-3 4M5 7l-3 5q6 10 15 6M10 10a3 3 0 0 0 4 4",
  tag: "M3 4h9l9 9-8 8-10-10z M8 8h.01",
  beds: "M2 19v-7h20v7M2 16h20M4 12V6h16v6M12 7v5",
  building:
    "M4 21V3h11v18M15 9h5v12H4M8 7h.2M11 7h.2M8 11h.2M11 11h.2M8 15h.2M11 15h.2",
  down: "M5 9l7 7 7-7",
  order: "M7 20V4L3 8M7 4l4 4M17 4v16l4-4M17 20l-4-4",
  list: "M4 6h16M4 12h16M4 18h16",
  homeTab:
    "M1 10L12 1l11 9-1.5 1.8L12 4 2.5 11.8zM4 12l8-6.5 8 6.5v10h-6v-7h-4v7H4z",
  heartTab:
    "M12 22C8 19 1 14 1 8A6 6 0 0 1 12 5a6 6 0 0 1 11 3c0 6-7 11-11 14Z",
  barsTab:
    "M1 12q0-2 2-2h2q2 0 2 2v8q0 2-2 2H3q-2 0-2-2zM9 7q0-2 2-2h2q2 0 2 2v13q0 2-2 2h-2q-2 0-2-2zM17 4q0-2 2-2h2q2 0 2 2v16q0 2-2 2h-2q-2 0-2-2z",
  userTab:
    "M12 1a11 11 0 1 0 0 22 11 11 0 1 0 0-22M12 5a3.5 3.5 0 1 1 0 7 3.5 3.5 0 1 1 0-7M5 18q7-9 14 0a9 9 0 0 1-14 0",

  Properties: "M2 10L12 2L22 10M5 10V21H10V15H14V21H19V10",
  Activity: "M12 21 3.6 12.8A5.7 5.7 0 0 1 12 5.1a5.7 5.7 0 0 1 8.4 7.7Z",
  Transactions: "M4 20V12H7V20ZM11 20V8H14V20ZM18 20V4H21V20Z",
  Account:
    "M12 2A10 10 0 1 0 12 22A10 10 0 1 0 12 2M12 6A3 3 0 1 0 12 12A3 3 0 1 0 12 6M5 19Q12 11 19 19",
  search: "M10 2A8 8 0 1 0 10 18A8 8 0 1 0 10 2M16 16L22 22",
  filter: "M2 5H22M4 11H20M7 17H17",
  bell: "M3 18Q6 16 6 10C6 0 18 0 18 10Q18 16 21 18ZM10 21H14",
  map: "M2 6L9 2L15 6L22 2V18L15 22L9 18L2 22ZM9 2V18M15 6V22",
  phone: "M4 3L8 2L10 8L7 10Q9 15 14 17L16 14L22 16L21 20C15 26 -2 9 4 3Z",
  back: "M16 3L7 12L16 21",
  close: "M4 4L20 20M20 4L4 20",
};
const $ = (s) => document.querySelector(s),
  d = $("dialog"),
  esc = (s) =>
    String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll('"', "&quot;"),
  icon = (k) =>
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="' +
    paths[k] +
    '"/></svg>',
  btn = (t, a, c = "") =>
    `<button class="${c}" ${a ? 'onclick="' + esc(a) + '"' : "disabled"}>${t}</button>`,
  money = (n) => "AED " + n.toLocaleString("en-US"),
  mil = (n) =>
    n % 1000
      ? n.toLocaleString("en-US")
      : n < 1000000
        ? n / 1000 + "K"
        : n / 1e6 + "M",
  pic = (i) => '<img alt="" src="' + images[i] + '">';
const data = [
  ["A", "Marina Crest", 2250000, 2, 153, "Open", "Listed as vacant", 2],
  [
    "B",
    "Harbour Gate",
    2100000,
    3,
    129,
    "Closed",
    "Leased through June 2027",
    3,
  ],
  ["C", "Azure Quay", 2080000, 2, 149, "Closed", "Listed as vacant", 4],
  ["D", "Bay Terrace", 2220000, 3, 162, "Open", "Listed as vacant", 5],
  ["E", "Ocean Point", 2350000, 3, 158, "Open", "Listed as vacant", 6],
  ["F", "Pearl Heights", 2200000, 2, 145, "Unknown", "Check move-in date", 7],
  ["G", "Marina Vista", 2280000, 3, 147, "Open", "Listed as vacant", 8],
  ["H", "Palm Wharf", 1990000, 2, 140, "Closed", "Check move-in date", 1],
].map(([id, name, p, b, m, k, o, img], i) => ({
  id,
  name,
  p,
  b,
  m,
  k,
  o,
  img: 9 + (i % 3),
  photos: [9 + (i % 3), 12 + (i % 3), 15 + (i % 3)],
}));
const statuses = ["", "Off-plan", "Ready"];
const fresh = {
    completion: "",
    category: "",
    vacant:false,
    yieldFloor:0,
    modelRent:0,
    places: "",
    property: "",
    beds: 0,
    min: 0,
    max: 0,
    size: 0,
    extra: 0,
    date: "",
    k: "Any",
    sort: "Best match",
    only: 0,
    building: "",
    exclude: "",
    interests: [],
    required: [],
    note: "",
  },
  start = { ...fresh, beds: 3, max: 2300000 },
  refined = {
    ...start,
    min: 2000000,
    extra: 140,
    date: "2027-03-31",
    k: "Prefer open",
  };
function historyData() {
  return {
    q: fresh,
    saves: [],
    hidden: {},
    seen: [],
    read: [],
    thread: [],
    draft: "",
    views: [],
  };
}
function init() {
  return {
    day: 1,
    mine: historyData(),
    example: {
      ...historyData(),
      q: refined,
      saved: refined,
      last: refined,
      saves: ["A", "F"],
      hidden: { C: "Layout" },
      thread: [
        "Two beds over 140 m², open kitchen preferred.",
        "Included alongside three bedrooms.",
      ],
    },
  };
}
const original = "<!doctype html>" + document.documentElement.outerHTML;
const sharedFeed =
  new URLSearchParams(location.search).get("inventory") === "shared";
let privateMode = sharedFeed;
let s = init(),
  h,
  q,
  items,
  page = "home",
  subset = "",
  draft,
  undo,
  big = false,
  preview,
  pending,
  warning = "",
  key = "buyer-demo-v4";
try {
  if (!sharedFeed) s = JSON.parse(localStorage[key] || "null") || s;
} catch {}
function persist() {
  if (sharedFeed) return;
  try {
    localStorage[key] = JSON.stringify(s);
  } catch {
    warning = "Storage unavailable. Changes last only for this session.";
  }
}
function summary(x) {
  return [
    mode() === "Rent" ? "Annual rent" : mode() === "Invest" ? "Invest" : "",
    locationLabel(x),
    x.property,
    x.completion,
    x.category,
    x.vacant?"Exclude tenanted":"",
    x.yieldFloor?x.yieldFloor+"% gross · "+rentLabel(x):"",
    x.beds
      ? bedLabel(x.beds) + (x.extra ? " or 2 beds over " + x.extra + " m²" : "")
      : "Any beds",
    x.max
      ? "AED " + (x.min ? mil(x.min) + "–" : "up to ") + mil(x.max)
      : x.min
        ? "From " + money(x.min)
        : "",
    x.size ? "From " + x.size + " m²" : "",
    x.date
      ? "Move by " +
        new Date(x.date + "T12:00:00Z").toLocaleDateString("en-GB", {
          day: "numeric",
          month: "short",
          year: "numeric",
          timeZone: "Asia/Dubai",
        })
      : "",
    x.k === "Any" ? "" : x.k + " kitchen",
    x.only ? "Confirmed only" : "",
    x.exclude ? "Exclude " + x.exclude : "",
    chosen(x).map(f=>f[0]).join(" · "),
    x.sort === "Best match" ? "" : x.sort,
  ]
    .filter(Boolean)
    .join(" · ");
}
function uncertain(r, x) {
  return !!(
    (x.date && r.o.startsWith("Check")) ||
    (x.k === "Must have open" && r.k === "Unknown")
  );
}
function reason(r, x, hidden = h.hidden) {
  if (x.required?.length && chosen(x).some(f=>x.required.includes(f[0]) && finding(r,f)?.weight!==3)) return "Missing listing evidence";
  if (x.places && !x.places.split("|").some(place =>
    place === (r.area||"Dubai Marina") || place === "Dubai" || place === r.name)) return "Outside selected areas";
  // Both prototype feeds contain completed homes only.
  if (x.completion && x.completion !== (r.completion || "Ready")) return "Different completion status";
  if(x.yieldFloor && grossYield(r,x)<x.yieldFloor)return "Below modelled yield";
  if(x.vacant && r.occupancy==="Tenanted")return "Tenanted";
  if (x.category === "Commercial") return "Residential only";
  if (x.property && x.property !== "Apartment") return "Different property type";
  return hidden[r.id]
    ? "Hidden"
    : x.exclude === r.name
      ? "Excluded building"
      : x.building && x.building !== r.name
        ? "Other building"
        : r.p < x.min || (x.max && r.p > x.max)
          ? "Outside budget"
          : x.beds && !bedValues(x.beds).includes(r.b||"Studio") && !(x.extra && r.b === 2 && r.m > x.extra)
            ? "Bedroom rule"
            : r.m < x.size
              ? "Below minimum size"
              : x.date && r.id === "B" && x.date < "2027-07-01"
                ? "Lease ends too late"
                : x.k === "Must have open" && r.k === "Closed"
                  ? "Closed kitchen"
                  : x.only && uncertain(r, x)
                    ? "Unconfirmed"
                    : "";
}
function matches(x = q, list = items) {
  const score = (r) =>
    x.sort === "Largest area" ? -(r.m || 0) :
    x.sort === "Highest appreciation" ? -(r.market?.yoy ?? -Infinity) : x.sort === "Highest yield" ? -grossYield(r,x) : x.sort === "Newest"
      ? (r.rank ?? ["D", "A", "F", "C", "G", "H", "B", "E"].indexOf(r.id))
      : x.sort === "Highest price"
        ? -r.p
        : x.sort === "Lowest price"
          ? r.p
          : x.sort === "Space per dirham"
            ? r.p / r.m
            : x.k === "Any"
              ? 0
              : x.k === "Avoid closed"
                ? +(r.k === "Closed")
                : ["Open", "Unknown", "Closed"].indexOf(r.k);
  return list
    .filter((r) => !reason(r, x))
    .sort(
      (a, b) =>
        uncertain(a, x) - uncertain(b, x) ||
        (["Best match","Largest area"].includes(x.sort) ? evidenceScore(b,x)-evidenceScore(a,x) : 0) ||
        score(a) - score(b) ||
        (b.id === "D") - (a.id === "D") ||
        (privateMode ? a.rank - b.rank : a.id.localeCompare(b.id)),
    );
}
const labels = ["New", "Price drops", "Updated"];
function inventory(intent = mode()) {
  if (sharedFeed && intent !== "Rent") return s.day===2 && intent===mode() ? returnRows() : privateRows;
  let base = data.filter((r) => r.id !== "D");
  if (intent === "Rent") return [];
  if (s.day === 1 || s.quiet || intent !== mode()) return base;
  let x = h.base,
    fav = ["A", ...h.frozen.slice().reverse()]
      .map((i) => base.find((r) => r.id === i))
      .find(
        (r) => r && h.frozen.includes(r.id) && r.p > x.min && !reason(r, x),
      );
  return data.map((r) => {
    let p =
      r === fav
        ? Math.max(x.min, r.p - 70000)
        : r.id === "E" && x.max && r.p > x.max && x.min <= 2290000
          ? 2290000
          : r.p;
    let a = { ...r, p, old: r.p };
    if (!reason(a, x))
      a.event = r.id === "D" ? 0 : r === fav ? 1 : p !== r.p ? 2 : undefined;
    return a;
  });
}
function go(p = "home", sub = "") {
  document.querySelector(".notice")?.remove();
  d.close();
  if (page === "home" && p !== "home")
    window.history.pushState({ feed: true }, "");
  if(sharedFeed && s.day===2 && p==="home" && h?.base) h.q={...h.base};
  page = p;
  subset = sub;
  render();
  scrollTo(0, 0);
}
function day(n, example = n === 2 && !s.mine.last, quiet = false) {
  if(sharedFeed)return demoDay(n);
  s.intent = "Buy";
  contextId = null;
  s.day = n;
  s.demo = example;
  s.quiet = quiet;
  h = example ? s.example : s.mine;
  undo = pending = null;
  if (n === 2) {
    let sig = JSON.stringify([h.saved || h.last, h.saves, h.hidden]);
    if (!h.base || h.sig !== sig) {
      h.base = h.saved || h.last || fresh;
      h.frozen = h.saves.slice();
      h.sig = sig;
    }
    h.q = h.base;
  } else h.q = h.last || fresh;
  go();
}
function apply(x) {
  undo = { q, last: h.last, saved: h.saved };
  h.q = x;
  h.last=x;
  preview = pending = null;
  go("list");
  notice("Search updated", true);
}
function revert() {
  Object.assign(h, undo);
  undo = null;
  go("list");
}
function modal(title, body, cls = "") {
  d.style.removeProperty("top");
  d.className = cls;
  d.innerHTML =
    '<div class=row><h2 style="margin:0">' +
    title +
    "</h2>" +
    btn(icon("close") + (cls.startsWith("chat") ? '<span hidden>Close</span>' : " Close"), "d.close()", "bare") +
    "</div>" +
    body;
  if (!d.open) d.showModal();
  d.scrollTop = 0;
  restoreGalleries(d);

}
function demo() {
  modal(
    "Demo",
    [
      "Day with changes",
      "Quiet day",
      "Use example history",
      "Return to my history",
      "Reset prototype",
    ]
      .map((t, i) =>
        btn(
          t,
          [
            "day(2,s.demo)",
            "day(2,s.demo,true)",
            "day(2,true)",
            "day(s.mine.last?2:1,false)",
            "resetDemo()",
          ][i],
          "full bare",
        ),
      )
      .join("") +
      (window.parent !== window
        ? '<a href="/inventory" target="_top" class="privateEntry">Open Dubai listings</a>'
        : "") +
      btn("Download offline prototype", "downloadDemo()", "full link") +
      "<p>Sample listings and illustrative photos. Search uses rules and listing details. OpenAI can help interpret requests when connected. Overnight updates are simulated.</p>",
  );
}
async function downloadDemo() {
  let source = original;
  if (!original.includes("data:image/webp;base64,")) {
    try {
      const [css, js, ...assets] = await Promise.all(
        ["buyer.css", "buyer.js", ...images].map(async (url, i) => {
          if (!url) return "";
          const response = await fetch(url);
          if (!response.ok) throw Error(url);
          if (i < 2) return response.text();
          const blob = await response.blob();
          return new Promise((resolve, reject) => {
            let reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = reject;
            reader.readAsDataURL(blob);
          });
        }),
      );
      const copy = new DOMParser().parseFromString(original, "text/html");
      const style = copy.createElement("style");
      style.textContent = css.replace("0.jpg", assets[0]);
      copy.querySelector("link[rel=stylesheet]").replaceWith(style);
      const script = copy.createElement("script");
      script.textContent = js.replace(
        /const images[\s\S]*?;/,
        () => "const images=" + JSON.stringify(assets) + ";",
      );
      copy.querySelector("script").replaceWith(script);
      source = "<!doctype html>" + copy.documentElement.outerHTML;
    } catch {
      alert("Download unavailable. Check the connection and try again.");
      return;
    }
  }

  let a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([source], { type: "text/html" }));
  a.download = "Property-Finder.html";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
function resetDemo() {
    for (const id in positions) delete positions[id];
    s = init();
    day(1);
    if(sharedFeed)welcome();
}
let contextId = null;
const mode = () => s.intent === "Invest" ? "Invest" : "Buy";
const modes = ["Rent", "Buy", "Invest"];
const searchSpark = `<svg class="searchSpark" aria-hidden="true" viewBox="0 0 32 32">
  <defs><linearGradient id="sparkInk" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="#5222bb"/><stop offset=".46" stop-color="#9954dc"/><stop offset="1" stop-color="#fc5447"/>
  </linearGradient></defs>
  <path fill="url(#sparkInk)" d="M12 5C14 14 15 15 24 17C15 19 14 20 12 29C10 20 9 19 0 17C9 15 10 14 12 5Z"/>
  <path fill="#ee5d74" d="M24 0Q25 6 31 7Q25 8 24 14Q23 8 17 7Q23 6 24 0Z"/>
  <path fill="#8651ce" d="M26 21Q27 25 31 26Q27 27 26 31Q25 27 21 26Q25 25 26 21Z"/>
</svg>`;
function updateSearchLight(){
 document.body.classList.toggle("browsing",scrollY>95);
}
window.addEventListener("scroll",updateSearchLight,{passive:true});
const saleNotice = "<p>This prototype only includes properties for sale. Switch to Buy to explore available homes.</p>";
function showSaleNotice() {
  modal("Rentals aren’t available", saleNotice + btn("Go to Buy", "chooseMode('Buy')", "primary full"), "saleOnly");
}
function chooseMode(m) {
  if (m === "Rent") return showSaleNotice();
  if (!modes.includes(m)) return;
  const returning=s.day===2;
  s.intent = m;
  s.day = 1;
  s.demo = false;
  s.quiet = false;
  contextId = preview = pending = undo = null;
  if(returning && sharedFeed && m!=="Rent")return demoDay(2);
  go();
}
function alerts() {
  const events = items.filter(
    (r) =>
      r.event != null &&
      !reason(r,sharedFeed && s.day===2 ? h.base : q) &&
      (sharedFeed || r.event !== 1 || h.saves.includes(r.id)),
  );
  modal(
    "Notifications",
    events.length
      ? events
          .map((r) =>
            btn(
              (h.read.includes(r.id) ? "" : "● ") +
                r.name +
                " · " +
                labels[r.event],
              `detail('${r.id}')`,
              "full bare",
            ),
          )
          .join("")
      : "<p>No new updates. Save homes to follow price changes.</p>" +
          btn("View activity", "go('activity')", "full"),
  );
}
function search() {
  const unread = items.some(
    (r) =>
      r.event != null &&
      !reason(r,sharedFeed && s.day===2 ? h.base : q) &&
      !h.read.includes(r.id) &&
      (sharedFeed || r.event !== 1 || h.saves.includes(r.id)),
  );
  const scope = page==="map" && mapHomes.length ? esc(mapArea) :
    q.places || q.building ? locationLabel(q) : "All areas";
  return `<div class="searchrow launch compact"><div class=query><button class="intentPicker bare" aria-label="Search intent" onclick="pick('intent',this)"><span>${mode()}${icon("down")}</span></button><button class=searchOpen onclick="openQuery()">${searchSpark + '<span class="locationText">' + scope + "</span>"}</button>${filterIcon()}</div><button class="miniSort bell" aria-label="Sort results" onclick="pick('sort',this)">${icon("order")}</button><button aria-label="Notifications" class="bell ${unread ? "unread" : ""}" onclick="alerts()">${icon("bell")}</button></div>`;
}
function resizeSearch() {
  if (window.visualViewport && d.open && d.classList.contains("find")) {
    const viewport = mobileParentViewport();
    const available = Math.min(window.visualViewport.height, viewport?.height ?? Infinity);
    d.style.setProperty("--search-height", available + "px");
    d.style.top = (viewport?.offsetTop || 0) + "px";
  }
}
function mobileParentViewport() {
  try {
    if (window.parent !== window && window.frameElement?.getBoundingClientRect().width === window.parent.innerWidth)
      return window.parent.visualViewport;
  } catch { /* Cross-origin embeds use their own viewport. */ }
}
window.visualViewport?.addEventListener("resize", resizeSearch);
mobileParentViewport()?.addEventListener("resize",resizeSearch);
mobileParentViewport()?.addEventListener("scroll",resizeSearch);
const bedChoices = ["Studio",1,2,3];
function bedValues(value){
  return value ? String(value).split(/–|,/).map(v=>v==="Studio"?v:Number(v)) : [];
}
function bedLabel(value){
  if(!value || value==="Studio")return "Studio";
  if(value==="2–3")return "2–3 beds";
  return bedValues(value).map(v=>v==="Studio"?v:v===1?"1 bed":v+" beds").join(", ");
}
function toggleBedrooms(value,n){
  if(!n)return 0;
  const active = bedValues(value);
  const next=bedChoices.filter(v=>active.includes(v)!==(v===n));
  return next.length<2 ? next[0]||0 : next.join(",")==="2,3"?"2–3":next.join(",");
}
function bedroomOptions(){
  return [0,...bedChoices].map(n=>{
    const checked=n?bedValues(draft.beds).includes(n):!draft.beds;
    return `<button type="button" aria-pressed="${checked}" onclick="toggleBed(${n==="Studio"?"'Studio'":n})">${n?bedLabel(n):"Any"}</button>`;
  }).join("");
}
function toggleBed(n){
  draft.beds=toggleBedrooms(draft.beds,n);
  draft.extra = 0;
  $("#bedOptions").innerHTML = bedroomOptions();
  if ($("#flowCount")) updateCount();
  else if ($("#impact")) impact();
  else $("#applyBeds").textContent = "Show homes (" + matches(draft).length + ")";
}
function hasFilters() {
  return Object.keys(fresh).some((key) => JSON.stringify(q[key] ?? fresh[key]) !== JSON.stringify(fresh[key]));
}
function searchHeader() {
  const chip = (text, act, on = false) => btn(text, act, on ? "chosen" : "");
  const changed = hasFilters();
  const prefs = chosen(q).length || q.extra || q.k !== "Any" || q.date || q.note || q.vacant || mode()==="Invest";
  const prefChip = chip(searchSpark + "My preferences", "edit(true)", !!prefs);
  return `<section class=tools>${search()}<div class=chips>
 ${prefChip}
 ${chip(icon("tag") + priceLabel() + icon("down"), "priceSheet()", q.max || q.min)}
 ${chip(icon("building") + (q.property || "Property type") + icon("down"), "pick('property',this)", !!q.property)}
 ${chip(icon("beds") + (q.extra ? "2–3 beds" : q.beds ? bedLabel(q.beds) : "Bedrooms") + icon("down"), "pick('beds',this)", q.beds)}
 ${chip((q.completion || "Off-plan & Ready") + icon("down"), "pick('completion',this)", !!q.completion)}
 ${chip((q.category || "Residential") + icon("down"), "pick('category',this)", !!q.category)}

 ${chip(icon("filter") + " All filters", "openFilters()")}
 ${changed ? chip("× Clear filters", "apply(fresh)", true) : ""}
 </div></section>`;
}
function hiddenShortcut(){
  const count=Object.keys(h.hidden).length;
  return count?btn("Hidden · "+count,"go('hidden')","hiddenShortcut"):"";
}
function bookmarkIcon(savedHere=false){return `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${savedHere?'currentColor':'none'}" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M6 3h12v18l-6-4-6 4Z"/></svg>`;}
function toolbar(count) {
  const savedHere =
    h.saved && Object.keys(fresh).every((k) => JSON.stringify(h.saved[k]) === JSON.stringify(q[k]));
  const title=["New listings","Price drops","Updated homes","All updates","To review"][subset];
  return `${searchHeader()}${s.day===2?'<div class="updatesNav">'+btn("‹ Back to updates","go()","bare backUpdates")+(title?'<h2>'+title+'</h2>':'')+'</div>':""}<div class=count>
 <b>${count} ${count === 1 ? "property" : "properties"} ${s.day===2||Object.keys(h.hidden).length?"":mode()==="Rent"?"for rent":"for sale"}</b>${hiddenShortcut()}
 <button class="bookmark" title="${savedHere ? 'Remove saved search':'Save search'}" aria-label="Save search" aria-pressed="${!!savedHere}" onclick="saveQuery(this)">
 ${bookmarkIcon(savedHere)}</button>
 ${btn(icon("order") + sortLabel(q.sort), "pick('sort',this)", "sortControl")}</div>`;
}
function home() {
  return results();
}
let listingStart=0;
function matchIntro(r){
  if(!r)return "";
  const selected=chosen(q);
  const hits=selected.map(f=>finding(r,f)).filter(v=>v?.weight===3);
  const missing=selected.filter(f=>finding(r,f)?.weight!==3).map(f=>featureName(f[0]));
  const conflict=reason(r,q,{});
  const facts=[];
  if(q.places||q.building)facts.push("in "+(r.area||"Dubai Marina"));
  if(q.min||q.max)facts.push("within your budget");
  if(q.size)facts.push("at or above your minimum size");
  if(q.k!=="Any" && r.k==="Open")facts.push("listed with an open kitchen");
  const join=values=>new Intl.ListFormat("en").format(values);
  let lead=conflict?"This home falls outside your search ("+conflict.toLowerCase()+").":
    facts.length?"It’s "+join(facts)+".":q.beds?"It fits your bedroom search.":"This home is in "+(r.area||"Dubai Marina")+".";
  if(hits.length)lead+=" The description mentions "+insightText(hits).toLowerCase()+".";
  if(!conflict && mode()==="Invest" && grossYield(r)>0)lead+=" Estimated gross yield is "+grossYield(r).toFixed(1)+"% before costs.";
  if(missing.length)lead+=" I couldn’t confirm "+join(missing.slice(0,2))+".";
  const source=hits.map(v=>"“"+esc(v.quote)+"”").join(" · ");
  return `<details class="matchIntro"><summary><b>${searchSpark}${conflict?"How it compares":hasFilters()?"Why it matches":"About this home"}</b>${esc(lead)}</summary>
  <small>${source? "From the description · "+source+"<br>":""}${esc(factsForIntro(r))}</small></details>`;
}
function factsForIntro(r){return facts(r)+" · "+money(r.p)}
function listingAI(id) {
  listingStart=h.thread.length;
  h.draft="";
  contextId = id;
  pending = null;
  chat();
}
function answer(text) {
  const r = get(contextId);
  if (!r) return false;
  let proposal = null,
    reply = "";
  if (/compar/i.test(text)) {
    h.draft = "";
    persist();
    compare(r.id);
    return true;
  }
  if (/cheaper|less|lower price/i.test(text)) {
    proposal = {
      ...q,
      beds: r.b,
      extra: 0,
      max: Math.min(q.max || Infinity, r.p - 1),
      sort: "Lowest price",
    };
    reply = "Keep " + bedLabel(r.b) + " and look below " + money(r.p) + ".";
  } else if (/another (bed)?room|more bedrooms/i.test(text)) {
    if (r.b === 3)
      reply =
        "This demo has up to three bedrooms. Try more floor space instead.";
    else {
      proposal = { ...q, beds: 3, extra: 0 };
      reply = "Look for three bedrooms within your current budget.";
    }
  } else if (/why|match|kitchen layout|vacant\?|move.in date\?/i.test(text)) {
    reply =
      r.name +
      " · " +
      facts(r) +
      " · " +
      money(r.p) +
      ". " +
      evidence(r) +
      ". " +
      (reason(r, q) || "Fits your current budget and bedroom filters.") +
      (q.k !== "Any" && r.k === "Closed"
        ? " The kitchen conflicts with your preference."
        : "");
  } else return false;
  if(/why|match/i.test(text)){
    const hits=chosen(q).map(f=>finding(r,f)).filter(Boolean);
    if(hits.length)reply="The description mentions "+insightText(hits).toLowerCase()+"."+(hits.some(v=>v.weight!==3)?" Some details are only possible matches.":"");
  }
  h.thread.push(text, reply);
  h.draft = "";
  persist();
  preview = proposal;
  big = true;
  chat(true);
  return true;
}
function contextual() {
  let r = get(contextId);
  if (!r) return "";
  return `<div class="row focusHome">${privateMode ? "" : pic(r.img)}<b class=grow>${r.name}<br>${money(r.p)} · ${bedLabel(r.b)}</b>${btn("×", "contextId=null;chat()", "bare")}</div>`;
}
function prompts() {
  return (
    "<div class=choices>" +
    [
      ...(mode()==="Invest"?["Estimate gross yield"]:[]),
      "Find similar homes for less",
      "I need another bedroom",
      "Compare with saved homes",
    ]
      .map((t) => btn(t, `ask('${t}')`, "full"))
      .join("") +
    "</div>"
  );
}
function dashboard() {
  if(sharedFeed)return returnCard();
  let events = items
      .filter(
        (r) =>
          r.event != null &&
          !h.hidden[r.id] &&
          (sharedFeed || r.event !== 1 || h.saves.includes(r.id)),
      )
      .sort((a, b) => [2, 0, 1][a.event] - [2, 0, 1][b.event]),
    a = events[0];
  return (
    searchHeader() +
    `<section class="panel dash"><small>${h.saved ? "Saved search" : "Last search"} · Checked today at 9:00 am</small><h2>Your Dubai Marina search</h2><p>${summary(h.base)}</p>${
      a
        ? `<b>Since your last visit · ${events.filter((r) => !h.read.includes(r.id)).length} unread</b><div class=counts>${labels
            .map((l, i) => {
              let n = events.filter((r) => r.event === i).length;
              return btn("<b>" + n + "</b>" + l, n ? "updates(" + i + ")" : "");
            })
            .join(
              "",
            )}</div>${btn(pic(a.img) + "<b>" + a.name + "<br>" + (a.event === 1 ? "Saved home down " + money(a.old - a.p) : labels[a.event]) + "<br>" + (a.old !== a.p ? "<s>" + mil(a.old) + "</s> → " : "") + money(a.p) + "</b> ›", "detail('" + a.id + "')", "full row")}<br>${btn("See today’s updates", "updates(3)", "primary full")}`
        : "<h3>No confirmed changes since yesterday</h3><p>" +
          (h.saves.includes("F")
            ? "Ask when Pearl Heights will be vacant."
            : "Revisit your priorities before narrowing your search.") +
          "</p>" +
          btn(
            h.saves.length ? "Compare saved homes" : "Refine search",
            h.saves.length ? "compare()" : "edit(true)",
            "primary full",
          )
    }${btn("All results", 'updates("")', "full bare")}</section><h3>Pick up where you left off</h3><div class=tabs>${btn("Compare saved homes", "compare()")}${btn(page==="map"?"Ask about "+(mapArea==="Dubai Marina"?"Marina":mapArea):"Ask AI", "contextId=null;pending=null;chat()", "scoutBtn")}${btn("Activity", "go('activity')")}</div>${listings()}`
  );
}
function updates(i) {
  h.q = h.base;
  go("list", i);
}
const get = (id) => items.find((r) => r.id === id);
function toggle(id) {
  const suggest=maySuggestSave() && !h.saves.length;
  if(suggest)s.savePrompt=true;
  h.saves = h.saves.includes(id)
    ? h.saves.filter((i) => i !== id)
    : [...h.saves, id];
  render();
  if(suggest)queueMicrotask(()=>{
    document.querySelector(".notice")?.remove();
    (d.open?d:document.body).insertAdjacentHTML("beforeend",savePrompt(true));
    const el=document.querySelector(".heartPrompt");
    setTimeout(()=>el?.remove(),12000);
  });
}
function facts(r) {
  if (privateMode)
    return (
      bedLabel(r.b) + " · " +
      (r.baths == null ? "" : r.baths + " baths · ") +
      Math.round(r.m) +
      " m²"
    );
  return r.b + " beds · " + (r.b + 1) + " baths · " + Math.round(r.m) + " m²";
}
function evidence(r) {
  return (
    (r.k === "Unknown" ? "Kitchen layout unclear" : r.k + " kitchen") +
    " · " +
    r.o
  );
}
const positions = {};
function syncGallery(rail) {
  const i = Math.round(rail.scrollLeft / rail.clientWidth);
  positions[rail.dataset.id] = i;
  rail.parentNode
    .querySelectorAll(".dots i")
    .forEach((dot, j) => dot.classList.toggle("lit", j === i));
}
function stepGallery(button, dir) {
  const rail = button.parentNode.querySelector(".rail");
  const count = rail.children.length;
  const next =
    (Math.round(rail.scrollLeft / rail.clientWidth) + dir + count) % count;
  rail.scrollTo({ left: rail.clientWidth * next, behavior: "smooth" });
}
  const agents = [
    "Mira Ellis",
    "Leo Finn",
    "Zara Ray",
    "Ari Hill",
    "Sam Lee",
    "Nora Rose",
    "Alex Gray",
    "Lena Bell",
  ];

function gallery(r, detailView = false) {
  if (privateMode) return privateGallery(r, detailView);
  const id = r.id,
    index = id.charCodeAt(0) - 65,
    saved = h.saves.includes(id);
  const age = [
    "1 day",
    "2 weeks",
    "4 days",
    "Today",
    "3 weeks",
    "2 days",
    "5 days",
    "1 week",
  ];
  return `<div class="photo gallery">
 <div class=rail tabindex=0 role=region aria-label="${r.name} photos" data-id="${id}" onscroll="syncGallery(this)">
 ${r.photos.map((src, j) => `<img src="${images[src]}" draggable=false alt="${r.name} · ${["Living room", "Bedroom", "Kitchen"][j]} · ${j + 1} of 3" ${detailView ? "" : `onclick="detail('${id}')"`}>`).join("")}</div>
 <span class=agent><b class=initial>${agents[index]
   .split(" ")
   .map((w) => w[0])
   .join("")}</b><i>SuperAgent</i><br>${agents[index]}</span>
 <span class=verified>Verified · ${age[index]}</span>
 <span class=dots aria-hidden=true><i class=lit></i><i></i><i></i></span>
 <span class=illustration>AI-generated illustration</span>
 <button class=prev aria-label="Previous photo" onclick="stepGallery(this,-1)">${icon("back")}</button>
 <button class=next aria-label="Next photo" onclick="stepGallery(this,1)">${icon("back")}</button>
 ${detailView ? `<button class="heart ${saved ? "link" : ""}" aria-label="${saved ? "Unsave" : "Save"} ${r.name}" onclick="toggle('${id}');if(d.open)detail('${id}')">${icon("Activity")}</button>` : ""}</div>`;
}
function restoreGalleries(root) {
  root.querySelectorAll(".rail").forEach((el) => {
    el.scrollLeft = (positions[el.dataset.id] || 0) * el.clientWidth;
    syncGallery(el);
  });
}
function filterIcon() {
  const count = Object.keys(fresh).filter(
    (k) => JSON.stringify(q[k] ?? fresh[k]) !== JSON.stringify(fresh[k]) && !["note","required"].includes(k),
  ).length;
  return `<button type=button class="inlineFilter bare" aria-label="Open filters" onclick="openFilters()">${icon("filter")}${count ? "<b>" + count + "</b>" : ""}</button>`;
}
function listings() {
  const homes = matches();
  return `<div class="row heading"><h2>Homes in Dubai Marina</h2>${btn("See all", "apply(q)", "bare link")}</div><small>Sample listings · Simulated agent and verification badges</small><div class=grid>${homes.slice(0, 3).map(card).join("") || btn("Adjust filters", "edit()")}</div>`;
}

function contacts(id){return `<div class="row contact">${btn(icon("phone") + " Call", `contact('${id}','Call')`)}${btn(`<svg class="whatsapp" aria-hidden="true" viewBox="0 0 24 24"><path d="M2 22l1.5-5A10.5 10.5 0 1 1 7 21Z"/><path fill="white" transform="translate(4 4) scale(.65)" d="${paths.phone}"/></svg> WhatsApp`, `contact('${id}','WhatsApp')`)}</div>`}
function contact(id, method) {
  modal(
    method + " · " + get(id).name,
    "<p>Live contact is unavailable.</p><p>Suggested question</p><p>" +
    (mode()==="Invest"?"Could you share the rent history and annual service fees for ":"Can you confirm the earliest move-in date and share a floor plan for ") +
      get(id).name +
      "?</p>",
  );
}
function compare(id = "", second = "") {
  let ids = [...new Set([id, second, ...h.saves].filter((i) => get(i)))].slice(
    0,
    2,
  );
  modal(
    "Compare homes",
    ids
      .map((i) => {
        let r = get(i);
        return (
          "<div class=panel><h3>" +
          r.name +
          " · " +
          money(r.p) +
          "</h3>" +
          facts(r) +
          " · " +
          money(Math.round(r.p / r.m)) +
          "/m²<p>" +
          evidence(r) +
          "</p>" +
          (reason(r, q) ||
            (uncertain(r, q) ? "Needs confirmation" : "Fits current filters")) +
          "</div>"
        );
      })
      .join("") +
      "<b>" +
      (ids.length < 2 ? "Choose another home" : "Change comparison") +
      "</b><div class=tabs>" +
      [...new Set([...h.saves, ...matches().map((r) => r.id)])]
        .filter((i) => get(i) && !ids.includes(i))
        .map((i) => btn(get(i).name, `compare('${ids[0] || ""}','${i}')`))
        .join("") +
      "</div>",
  );
}
function activity() {
  const saved = h.saves.map(get).filter(Boolean);
  const recent = h.views.filter(get);
  const savedDetails=h.saved && summary(h.saved).split(" · ").filter(t=>t!==locationLabel(h.saved)&&t!=="Any beds"&&t!=="Invest").join(" · ");
  return `<section class="activityPage">
    <h2>Activity</h2>
    <h3>Saved searches</h3>
    ${h.saved ? btn(icon("filter")+"<span><b>"+locationLabel(h.saved)+"</b><small>"+(savedDetails||"All homes for sale")+"</small></span>›","h.q={...h.saved};go('list')","activityRow") :
      '<p>Tap the bookmark above your results to save a search.</p>'}
    <div class=row><h3>Saved homes</h3>${saved.length>1?btn("Compare","compare()","bare link"):""}</div>
    ${saved.length?'<div class=grid>'+saved.map(card).join("")+'</div>':'<p>Tap the heart on a home to save it here.</p>'}
    <h3>Recently viewed</h3>
    ${recent.map(i=>btn("<span>"+esc(get(i).name)+"</span>›",`detail('${i}')`,"activityRow")).join("")||"<p>Homes you open will appear here.</p>"}
    ${btn(icon("hiddenTab")+"<span>Hidden homes</span>"+Object.keys(h.hidden).length+"　›","go('hidden')","activityRow hiddenLink")}
  </section>`;
}
let mapHomes=[];
function results() {
  let index=0;
  let list = matches().filter(
    (r) =>
      subset === "" ||
      (r.event != null &&
        (subset === 3 || (!h.read.includes(r.id) && (subset===4 || r.event === subset)) || (!sharedFeed && r.event === subset)) &&
        (sharedFeed || r.event !== 1 || h.saves.includes(r.id))),
  );
  const mapMarkup=page==="map" ? marinaMap(list) : "";
  mapHomes=page==="map" ? list.filter(r=>(r.area||"Dubai Marina")===mapArea) : [];
  const visible=page==="map"?mapHomes:list;
  h.seen = [...new Set([...h.seen, ...list.map((r) => r.id)])];
  return (
    toolbar(visible.length) + (subset!=="" && !visible.length && sharedFeed ? '<p class="scope">No updates left here.</p>' : subset!=="" ? "" : searchReceipt(q,visible)) + coverage(q) +


    (!list.length && q.completion === "Off-plan"
      ? '<p class="scope">This preview only includes Ready homes.</p>' +
        btn("Switch to Ready · " + totalLabel({...q,completion:"Ready"},mode()), "apply({...q,completion:'Ready'})", "full link")
      : "") +
    (page === "map"
      ? mapMarkup
      : [false, true]
          .map((u) => {
            let group = list.filter((r) => uncertain(r, q) === u);
            return group.length
              ? (u ? "<h3>Needs confirmation</h3>" : "") +
                  "<div class=grid>" +
                  group.map(r=>{
                    index++;
                    if(index===4 && maySuggestSave() && hasFilters())return card(r)+savePrompt();
                    return card(r)+(index%8===4 && index<list.length-2?enhance(index):"");
                  }).join("") +
                  "</div>"
              : "";
          })
          .join("")) +
    (!list.length && subset===""
      ? btn(
          "Clear criteria · " + matches(fresh).length + " homes",
          "apply(fresh)",
        )
      : "") +
    (page==="map"||subset!==""?"":enhance(index+1))+
    browseDock()
  );
}
function browseDock(){
  return (
    "<div class=dock>" +
    `<button class="switchView" aria-label="${page === "map" ? "List" : "Map"}" onclick="go(page==='map'?'list':'map',subset)">${icon(page === "map" ? "list" : "map")}</button>` +
    btn(page==="map"?"Ask about "+(mapArea==="Dubai Marina"?"Marina":mapArea):"Ask AI", "contextId=null;pending=null;chat()", "scoutBtn") +
    "</div>"
  );
}
let nudgeObserver;
function maySuggestSave(){
  return sharedFeed && !h.saved && !s.savePrompt && subset==="" && ["home","list","map"].includes(page);
}
function savePrompt(afterHeart=false){
  const details=summary(q).split(" · ").filter(t=>t!=="Any beds").join(" · ");
  return `<section class="savePrompt ${afterHeart?"heartPrompt":"scrollPrompt"}" aria-label="Save this search">
    <strong>${afterHeart?"Home saved":"Keep track of this search"}</strong>
    <p>${afterHeart?"Save this search to follow new matches and price drops.":"See new matches and price drops when you come back."}</p>
    <small>${details}</small>
    <div>${btn(bookmarkIcon()+"Save search","finishPrompt(true)","primary")}${btn("Not now","finishPrompt(false)","bare")}</div>
  </section>`;
}
function finishPrompt(save){
  s.savePrompt=true;
  const prompt=document.querySelector(".savePrompt");
  if(prompt)prompt.remove();
  if(save){
    saveQuery({ariaPressed:"false"});
    if(d.open){
      const message=document.querySelector(".notice");
      if(message)d.append(message);
    }
  }
}
function observePrompt(){
  nudgeObserver?.disconnect();
  const card=document.querySelector(".scrollPrompt");
  if(!card)return;
  nudgeObserver=new IntersectionObserver(entries=>{
    if(card.isConnected && !d.open && entries.some(e=>e.isIntersecting && e.intersectionRatio>=0.35)){
      s.savePrompt=true;
      nudgeObserver.disconnect();
    }
  },{threshold:0.35,rootMargin:"-110px 0px -120px"});
  nudgeObserver.observe(card);
}
function render() {
  document.querySelector(".heartPrompt")?.remove();
  privateMode = sharedFeed && mode() !== "Rent";
  h =
    mode() === "Buy"
      ? s.demo
        ? s.example
        : s.mine
      : (s[mode()] ??= historyData());
  q = h.q;
  items = inventory();
  $("aside").innerHTML = sharedFeed
    ? `<div class=reviewBar>${btn("◈ Demo ▾","demoControls()")}${btn("Day 1","demoDay(1)",s.day===1?"active":"")}${btn("Day 2","demoDay(2)",s.day===2?"active":"")}${btn("Reset","resetDemo()")}</div>`
    : "<div class=bar>" +
      btn("Demo ⌄", "demo()") +
      [1, 2]
        .map((i) =>
          btn(
            "Day " +
              i +
              "<span class=wide> · " +
              (i === 1 ? "Discover" : "Return") +
              "</span>",
            "day(" + i + ")",
            s.day === i ? "on" : "",
          ),
        )
        .join("") +
      btn("Reset", "resetDemo()") +
      "</div>";
  $("output").textContent = [
    warning,
    s.demo ? "Using example history" : "",
    s.day === 2 && !sharedFeed ? "Simulated updates" : "",
  ]
    .filter(Boolean)
    .join(" · ");
  $(".top").innerHTML = "";
  $("main").innerHTML =
    (page === "home"
      ? s.day === 1
        ? home()
        : dashboard()
      : page==="hidden"?hiddenHomes():page === "activity"
        ? activity()
        : results()) +
    (privateMode
      ? "<small>Prototype · Sample agents and badges. Saves last for this visit.</small>"
      : "<small>Sample listings · Illustrative photos</small>");
  if(sharedFeed && s.day===2 && page==="home") $("main").insertAdjacentHTML("beforeend",browseDock());
  observePrompt();
  restoreGalleries($("main"));
  $("nav").innerHTML =
    "<footer>" +
    ["Properties", "New projects","Activity","Account"]
      .map((t,i)=>btn(icon(["homeTab","building","heartTab","userTab"][i])+t,
       ["go()","projects()","go('activity')","templatePage('Account')"][i],
       i===(page==="activity"||page==="hidden"?2:0)?"link":""))
      .join("") +
    "</footer>";
  updateSearchLight();
  persist();
}
function select(k, t, values) {
  return (
    "<label>" +
    t +
    '<select onchange="draft.' +
    k +
    "=typeof draft." +
    k +
    "==='number'?+this.value:this.value;impact()\">" +
    values
      .map(
        (v) =>
          '<option value="' +
          v +
          '" ' +
          (draft[k] === v ? "selected" : "") +
          ">" +
          (v === 0 || v === "" ? "Any" : v >= 100000 ? money(v) : v) +
          "</option>",
      )
      .join("") +
    "</select></label>"
  );
}
function edit(pref=false,x=q){
  if(pref)return preferences(x)
  setFlow(x,mode())
  filterScreen()
}
function changedKeys(before,after){
  return Object.keys(fresh).filter(k=>{
    const value=x=>Array.isArray(x[k])?[...x[k]].sort():x[k]??fresh[k];
    return JSON.stringify(value(before))!==JSON.stringify(value(after));
  });
}
function describeChange(before,x){
  const labels={
    beds:x.beds?bedLabel(x.beds):"any bedroom count",min:"from "+money(x.min),max:x.max?"up to "+money(x.max):"no price cap",
    k:({"Prefer open":"a preference for open kitchens","Must have open":"an open kitchen","Avoid closed":"fewer closed kitchens","Any":"any kitchen layout"})[x.k],
    size:x.size+" m² or more",extra:"two beds above "+x.extra+" m²",places:x.places?.split("|").join(", "),
    sort:x.sort,date:x.date?"move in by "+x.date:"flexible move-in",vacant:x.vacant?"vacant homes":"all occupancy types",
    yieldFloor:x.yieldFloor+"% minimum gross yield",only:x.only?"confirmed matches":"all matches"
  };
  const changes=changedKeys(before,x).filter(k=>!["interests","required"].includes(k)).map(k=>labels[k]||x[k]||"any "+k);
  for(const name of x.interests||[])if(!before.interests?.includes(name))changes.push(name.toLowerCase());
  for(const name of before.interests||[])if(!x.interests?.includes(name))changes.push("remove "+name.toLowerCase());
  return new Intl.ListFormat("en").format(changes.map(String));
}
function chatReply(text,base,x,fallback){
  if(!x)return fallback;
  const changes=changedKeys(base,x);
  const requested=requestedFeatures(text);
  if(!changes.length && (requested.length || /open.*kitchen/i.test(text))){
    if(/open.*kitchen/i.test(text)&&x.k==="Prefer open")return "You already prefer open kitchens.";
    if(requested.length && requested.every(f=>x.interests?.includes(f[0])))return "That’s already part of your search.";
  }
  if(requested.length===1 && !/remove|ignore|drop|without|avoid/i.test(text)){
    const f=requested[0], rows=matches(x);
    const count=rows.filter(r=>finding(r,f)?.weight===3).length;
    const detail=f[0]==="Quiet surroundings"?"a quiet setting":featureName(f[0]);
    const note=f[0]==="Near metro"?" I don’t have exact walking distances.":f[0]==="Quiet surroundings"?" I can’t verify noise levels.":"";
    if(!count){
      const related=rows.filter(r=>finding(r,f)?.weight===1).length;
      return "None of these listings mention "+detail+"."+(related?" I found "+related+" with related details.":"")+note;
    }
    const other=describeChange(base,{...x,interests:base.interests,required:base.required});
    return (count===1?"One listing mentions ":count+" listings mention ")+detail+"."+note+(other?" I can also apply "+other+".":"");
  }
  if(changes.length===1 && changes[0]==="sort")return "I can sort by "+x.sort.toLowerCase()+".";
  if(changes.length)return "I can update your search to include "+describeChange(base,x)+".";
  return fallback||"That’s already in your search.";
}
function chatActions(x){
  if(!x||!changedKeys(q,x).length)return "";
  if(x.max && x.min>x.max)return btn("Check price range","edit(false,draft)","soft");
  const ranked=changedKeys(q,x).every(k=>["interests","sort","k"].includes(k)) && matches().length===matches(x).length;
  const label=ranked?"Update ranking":"Show "+totalLabel(x,mode());
  return '<div class=tabs>'+btn(label,"apply(draft)","primary grow")+btn("Edit","edit(true,draft)","soft")+btn("Cancel","preview=pending=null;chat(true)","bare")+'</div>';
}
function proposal(x) {
  if (x.max && x.min > x.max)
    return "<p>Minimum exceeds maximum. Edit the budget.</p>";
  let a = matches(),
    b = matches(x),
    added = b.filter((r) => !a.includes(r)),
    removed = a.filter((r) => !b.includes(r));
  return (
    "<p><small>Current · " +
    summary(q) +
    "</small></p><p><b>Proposed · " +
    summary(x) +
    "</b></p><p>" +
    b.length +
    " homes · " +
    added.length +
    " added · " +
    removed.length +
    " removed</p>" +
    (added.length
      ? "<p>Added " +
        added.slice(0,3).map((r) => r.name).join(", ")+(added.length>3?" and "+(added.length-3)+" more":"") +
        (a.length
          ? " · " + Math.round(added[0].m) + " m² vs " + Math.round(a[0].m) + " m² at " + a[0].name
          : "") +
        "</p>"
      : q.max && x.max > q.max
        ? "<p>No additional homes.</p>"
        : a.map((r) => r.id).join() != b.map((r) => r.id).join() &&
            !removed.length
          ? "Same homes, new order"
          : "") +
    "<div class=tabs>" +
    btn("Apply · " + totalLabel(x,mode()), "apply(draft)", "primary grow") +
    btn("Cancel", "d.close()") +
    "</div>"
  );
}
function impact() {
  if(d.classList.contains("preferences")){
    refreshPreferenceChoices();
    $("#applyPref").disabled=!!draft.max && draft.max<draft.min || draft.extra<0
    $("#applyPref").textContent=$("#applyPref").disabled?"Check range":"Show "+totalLabel(draft,mode())
    return
  }
  if ($("#flowCount")) return updateCount();
  $("#impact").innerHTML = proposal(draft);
}
function interpret(message, activeSearch, pendingQuestion, intent=mode()) {
  let t = message
      .toLowerCase()
      .replaceAll(",", "")
      .replace(/(\d+)k\b/g, "$1000")
      .replace(/two/g, "2")
      .replace(/three/g, "3")
      .replace(/-/g, " "),
    x = { ...activeSearch },
    size = t.match(/(\d{2,3})\s*(?:m²|sqm|sq m|square met|m2|m\b)/),
    // A short figure next to a purchase budget cue is in AED millions.
    prices = [...t.matchAll(/(\d+(?:\.\d+)?)\s*(million|m\b)?/g)]
      .map(m => {
        const amount = Number(m[1]);
        if (m[2] || amount >= 20 || amount < 0.1 || intent === "Rent")
          return m[2] && amount < 20 ? amount * 1e6 : amount;
        const before = t.slice(0,m.index).trimEnd();
        const after = t.slice(m.index+m[1].length).replace(/^[\s.!?]+/,"");
        const cue = /\b(?:budget|max(?:imum)?|under|below|up to|limit|price cap|no more than)\s*(?:is|of|to|at)?\s*[:=–—]?\s*(?:aed)?$/i;
        const cap = /^(?:max(?:imum)?|budget|or less|aed)\b/.test(after);
        const end = !after || /^(?:and|with|in|for|please)\b/.test(after);
        return cap || (cue.test(before) && end) ? amount * 1e6 : amount;
      })
      .filter((n) => n >= 100000);
  const offPlan = /\b(?:off\s*plan|under construction)\b/.test(t);
  const ready = /\b(?:ready|completed)\b/.test(t);
  if (ready || offPlan) {
    const excludeOff = /\b(?:no|not|exclude) off\s*plan\b/.test(t);
    x.completion = excludeOff ? "Ready" : ready && offPlan ? "" : ready ? "Ready" : "Off-plan";
  }
  if (/compare/.test(t)) return { compare: true };
  if (/value/.test(t) && !/space|lower/.test(t))
    return {
      question: "Lower total price or more space per dirham?",
      pending: "value",
    };
  if (!/yield|appreciat|growth|yoy/.test(t) && /10\s*%/.test(t)) {
    if (!x.max) return { question: "What maximum price should I start from?" };
    x.max = Math.round(x.max * 1.1);
  }
  if (prices.length === 1 && /(?:at least|minimum|from|above|over)\s*(?:aed\s*)?\d[.\d]*\s*(?:m(?:illion)?\b|k\b|\d{4})/.test(t)) {
    x.min = Math.round(prices[0]);
  } else if (prices.length) x.max = Math.round(prices.at(-1));
  if (prices.length > 1) x.min = prices[0];
  if (/3\s*(bed|br|bdr)/.test(t)) {
    x.beds = 3;
    if (/only/.test(t)) x.extra = 0;
  }
  if (/2\s*(bed|br|bdr)/.test(t) || pendingQuestion === "size") {
    if (size && (pendingQuestion==="size" || /settle|include|also|compromise/.test(t))) {
      x.beds = 3;
      x.extra = +size[1];
    } else if (/include|too|also/.test(t)) {
      x.beds = "2–3";
      x.extra = 0;
    } else if (!/compromise/.test(t)||/2 bdr/.test(t)) {
      x.beds = 2;
      if (size) x.size = +size[1];
      x.extra = 0;
    }
  } else if (size) x.size = +size[1];
  if (!size && /compromise/.test(t) && !/2 bdr/.test(t))
    return {
      question: "Keep three beds and allow two above what size?",
      pending: "size",
    };
  if (/open.{0,14}kitchen|kitchen.{0,12}open|open plan|avoid closed|no closed|remove.{0,12}kitchen/.test(t))
    x.k = /remove/.test(t)
      ? "Any"
      : /no closed|exclude|must/.test(t)
        ? "Must have open"
        : /avoid/.test(t)
          ? "Avoid closed"
          : "Prefer open";
  if (/march|2027 03 31/.test(t)) x.date = "2027-03-31";
  if (/within 3 months|end of (the |this )?month/.test(t)){
    const now=new Date()
    x.date=new Date(now.getFullYear(),now.getMonth()+(/within/.test(t)?3:1),/within/.test(t)?now.getDate():0,12).toISOString().slice(0,10)
  }
  if (/\bstudios?\b/.test(t)) x.beds="Studio";
  if (/\b(one|1)[ -]?(bed|br)/.test(t)) x.beds=1;
  if (/lower|lowest|cheaper/.test(t)) x.sort = "Lowest price";
  if (/space per|more space|more room for my money|low price per m²/.test(t))
    x.sort = "Space per dirham";
  if(/exclude tenanted|avoid tenanted|no tenanted/.test(t))x.vacant=true;
  if(/price per (m|square)/.test(t))x.sort="Space per dirham";
  if(intent==="Invest" && /appreciat|price growth|capital growth|year.over.year|yoy/.test(t))x.sort="Highest appreciation";
  if(/yield/.test(t)&&intent==="Invest"){
    x.sort="Highest yield";
    x.yieldFloor=Number(t.match(/(\d+(?:\.\d+)?)\s*%/)?.[1]||x.yieldFloor||6);
  }
  if(/confirmed only/.test(t)) x.only = 1;
  let question = "";
  if (
    /beach|bright|light|balcony|pool|view|garden|metro|school|downtown|jbr|parking|quiet|sunny|terrace|garage|maid|furnished|gym|floor|pets|school|lift|sea facing/.test(
      t,
    ) ||
    (JSON.stringify(x) === JSON.stringify(activeSearch) &&
      !ready && !offPlan && !t.includes("dubai marina"))
  ) {
    question = "I can’t verify this from the listings. Your results are unchanged.";
  }
  return { x, question, hasPrice: prices.length > 0 };
}

// A feature is a buyer intent, a direct listing phrase and optional related or conflicting facts.
const features = [
 ["Quiet surroundings", /quiet|peaceful|tranquil|noise|calm|soundproof/i, /quiet|peaceful/i, /glazed|courtyard|soundproof/i, /main road/i],
 ["Near metro", /metro|subway/i, /metro/i],
 ["Floor-to-ceiling windows", /(?:floor|down)[ -]+to[ -]+(?:the[ -]+)?(?:floor|ceiling)[ -]+windows?|ceiling[ -]+to[ -]+floor[ -]+windows?|full[ -]+height windows?/i, /floor[- ]to[- ]ceiling windows/i],
 ["Natural light", /bright|sunny|daylight|natural light|sunlight/i, /natural light|bright/i, /ceiling windows/i],
 ["Home office", /home office|work(?:ing)? from home|study room|workspace/i, /home office|study room/i],
 ["Balcony", /balcon/i, /balcon/i],
 ["Covered parking", /parking/i, /covered parking/i],
 ["Marina view", /marina views?/i, /marina view/i],
 ["Sea view", /sea views?|ocean view/i, /sea view/i],
 ["Renovated", /renovat|upgrad/i, /renovated|upgraded/i],
 ["Private terrace", /terrace/i, /terrace/i],
 ["Private garden", /garden/i, /garden/i],
 ["Private pool", /\b(?:private|own)\s+(?:swimming\s+)?pools?\b/i, /\bprivate\s+(?:swimming\s+)?pools?\b/i],
 ["Shared pool", /\b(?:shared|communal|community|building|residents[’']?)\s+(?:swimming\s+)?pools?\b|\bpools?\s+(?:(?:in|at|for|within)\s+(?:the |my |our )?(?:building|community|residents)|shared)\b|\bbuilding\s+(?:with|has)\s+(?:a\s+)?(?:swimming\s+)?pool\b/i, /\b(?:shared|communal|community|building|residents[’']?)\s+(?:swimming\s+)?pools?\b/i],
 ["Swimming pool", /\bpools?\b(?!\s+view)/i, /\bpools?\b/i],
 ["Laundry room", /laundry/i, /laundry/i],
 ["Storage room", /storage/i, /storage/i],
 ["Maid room", /maid/i, /maid/i],
 ["Vacant on transfer", /vacant on transfer/i, /vacant on transfer/i],
 ["Walk to beach", /beach/i, /beach/i],
 ["Near schools", /school/i, /school/i],
 ["Closed kitchen", /closed kitchen/i, /closed kitchen/i],
 ["Open-plan kitchen", /open[- ]plan kitchen/i, /open.plan kitchen/i]
];
const poolTypes=["Shared pool","Private pool","Swimming pool"];
function requestedFeatures(input){
  const hits=features.filter(f=>f[1].test(input));
  const specific=hits.some(f=>poolTypes.slice(0,2).includes(f[0]));
  return specific ? hits.filter(f=>f[0]!=="Swimming pool") : hits;
}
function chosen(x) {
  return !x.interests?.length ? [] : features.filter(([name])=>x.interests.includes(name));
}
function finding(r,[name,,direct,related,conflict]) {
  for(const [pattern,weight,label] of [[conflict,-1,"Check"],[direct,3,"Listing"],[related,1,"Related detail"]]){
    const quote = pattern && r.evidence?.find(v=>pattern.test(v));
    if(quote) return {quote,weight,label};
  }
  const code=({"Quiet surroundings":"QUIET","Near metro":"METRO","Natural light":"LIGHT","Home office":"WORK","Renovated":"RENO"})[name];
  const quote=code && Object.keys(r.related||{}).find(v=>r.related[v]===code);
  if(quote) return {quote,weight:1,label:"Related detail"};
}
function evidenceScore(r,x) {
  return chosen(x).reduce((total,f)=>total+(finding(r,f)?.weight||0),0);
}
function featureName(name){
  return ({"Marina view":"marina views","Sea view":"sea views","Near metro":"a nearby metro station","Near schools":"nearby schools","Balcony":"a balcony","Home office":"a home office","Walk to beach":"a walk to the beach","Vacant on transfer":"vacant possession on transfer","Renovated":"renovations"})[name] ||
    (/room|kitchen|private|pool/.test(name.toLowerCase())?(/^Open/.test(name)?"an ":"a "):"")+name.toLowerCase();
}
function insightText(hits){
  const words=hits.slice(0,2).map(h=>h.quote.toLowerCase().replace(/^marina view$/,"marina views"));
  const phrase=new Intl.ListFormat("en").format(words);
  return phrase.charAt(0).toUpperCase()+phrase.slice(1);
}
function evidenceCard(r,x){
  const hits=chosen(x).map(f=>finding(r,f)).filter(Boolean);
  if(!hits.length)return "";
  const related=hits.some(h=>h.weight===1), caution=hits.some(h=>h.weight<0);
  const label=caution?"Worth checking — ":related?"Related detail — ":"";
  return '<details class="evidence" onclick="event.stopPropagation()"><summary class="aiSummary">'+searchSpark+'<span>'+label+esc(insightText(hits))+'</span>'+icon("down")+'</summary><small>From the property description'+(related?". These details may be relevant, but don’t confirm your preference.":"")+'</small><ul>'+
    hits.map(h=>"<li>“"+esc(h.quote)+"”</li>").join("")+"</ul></details>";
}
function eligibleHomes(x,intent) {
  const hidden=intent===mode()?h.hidden:(intent==="Buy"?s.mine:s[intent])?.hidden||{};
  return inventory(intent).filter(r=>!reason(r,x,hidden));
}
function discover(x,intent=mode()){
  const rows=eligibleHomes(x,intent);
  return features.filter(f=>!x.interests?.includes(f[0]) && (f[0]!=="Swimming pool" || !x.interests?.some(t=>poolTypes.includes(t)))).map(f=>({
    label:f[0], count:rows.filter(r=>finding(r,f)?.weight===3).length
  })).filter(o=>o.count && o.count<rows.length).sort((a,b)=>b.count-a.count);
}
function lifestyle(text,base,x,code="",intent=mode()){
  x.note=base.note||"";
  const input=({QUIET:"quiet",LIGHT:"natural light",SCHOOL:"school",SIZE:"spacious",WORK:"home office",METRO:"metro",RENO:"renovated",BALCONY:"balcony",PARK:"parking"})[code]||text;
  const prefs=new Set(chosen(base).map(f=>f[0]));
  const requested=requestedFeatures(input);
  const spacious=/spacious|roomy|largest|biggest|more room|more floor space/i.test(input);
  if(spacious) x.sort="Largest area";
  if(!requested.length) return spacious?"I can show larger homes first, within your filters.":"";
  const pool=requested.find(f=>poolTypes.includes(f[0]));
  if(pool && !/remove|ignore|drop|forget|without|avoid/i.test(input)){
    for(const type of poolTypes) prefs.delete(type);
    x.required=(x.required||[]).map(t=>poolTypes.includes(t)?pool[0]:t);
    x.interests=[...prefs,pool[0]];
  }
  const rows=eligibleHomes(x,intent), messages=[];
  for(const f of requested){
    const name=f[0];
    if(/(?:remove|ignore|drop|forget|without|avoid|no need for|don.t want|not interested in)\b/i.test(input)){
      prefs.delete(name); messages.push(name+" removed from preferences.");continue;
    }
    const scores=rows.map(r=>finding(r,f)?.weight||0);
    const direct=scores.filter(v=>v===3).length, related=scores.filter(v=>v===1).length;
    if(!direct&&!related){if(poolTypes.includes(name)){prefs.add(name);messages.push("No listings here confirm a "+name.toLowerCase()+".");continue;}if(name==="Floor-to-ceiling windows")prefs.add(name);messages.push(!rows.length?"No homes match the current filters.":rows.some(r=>r.indexed===false)?"Some descriptions are unavailable. I kept the existing order.":"No listing evidence for "+name.toLowerCase()+".");continue;}
    prefs.add(name);
    messages.push(name+" · "+direct+" direct "+(direct===1?"match":"matches")+(related?" and "+related+" with related details":"")+".");
  }
  if (prefs.size || base.interests?.length) x.interests=[...prefs];
  if (x.required?.length) x.required=x.required.filter(name=>prefs.has(name));
  return messages.join(" ");
}

function investmentQuestions(){
  const rows=mapHomes;
  const questions=new Map();
  if(!rows.length)return questions;
  const yields=rows.filter(r=>grossYield(r)>0).sort((a,b)=>grossYield(b)-grossYield(a));
  const best=yields[0];
  if(best)questions.set("Which home has the highest gross yield?",
    best.name+" leads in "+mapArea+" at an estimated "+grossYield(best).toFixed(1)+"% gross yield. That uses "+money(best.p)+" asking and "+money(q.modelRent||best.market.rent)+(q.modelRent?" assumed annual rent":" median annual rent for "+bedLabel(best.b))+", before fees and vacancy.");
  const groups=[...new Map(rows.filter(r=>r.market).map(r=>[r.b,r])).values()].sort((a,b)=>a.b-b.b);
  const breakdown=(field,format)=>groups.filter(r=>Number.isFinite(r.market[field])).map(r=>bedLabel(r.b)+" "+format(r.market[field])).join(" · ");
  const rent=breakdown("rent",v=>money(v));
  if(rent)questions.set("What could I earn in rent?",mapArea+" median annual rents by home size (DLD, Jun–Dec 2026). "+rent+". Actual rent can vary by unit.");
  const growth=breakdown("yoy",v=>growthLabel({yoy:v}));
  if(growth)questions.set("How have sale prices changed?",mapArea+" median sale price per m² by home size. "+growth+". DLD, 1 Jan–19 Dec 2026 compared with the same dates in 2025.");
  const lowest=rows.filter(r=>r.m>0).sort((a,b)=>rate(a)-rate(b))[0];
  if(lowest)questions.set("Which home costs least per m²?",lowest.name+" has the lowest asking price per m² among your "+mapArea+" matches at "+money(rate(lowest))+"/m². The asking price is "+money(lowest.p)+" for "+Math.round(lowest.m)+" m².");
  const prices=rows.map(r=>r.p);
  questions.set("What’s the asking price range?",mapArea+" asking prices for your matches range from "+money(Math.min(...prices))+" to "+money(Math.max(...prices))+".");
  return questions;
}
function ask(v, direct = d.open && d.classList.contains("find")) {
  let n = v.trim();
  if (!n) return;
  if(!contextId && page==="map" && mode()==="Invest"){
    const response=investmentQuestions().get(n);
    if(response){
      h.thread.push(n,response);
      h.draft="";preview=pending=null;persist();chat(true);return;
    }
  }
  if(mode()==="Invest" && /yield|rental income|annual rent|lease|tenan/i.test(n) && specialAnswer(n))return;
  const requested = modes.find((m) =>
    new RegExp("\\b" + m + "\\b", "i").test(n),
  );
  if (requested && requested !== mode()) {
    const rest = n
      .replace(new RegExp("\\b" + requested + "\\b", "i"), "")
      .trim();
    if (direct) {
      chooseMode(requested);
      if (rest) ask(rest, true);
      return;
    }
    modal(
      "Switch to " + requested + "?",
      "<p>" +
        esc(n) +
        "</p><p>Your current search will stay saved separately on this device.</p>" +
        btn(
          "Switch to " + requested,
          "chooseMode('" + requested + "');ask(" + JSON.stringify(rest) + ")",
          "full primary",
        ) +
        btn("Cancel", "d.close()", "bare full"),
    );
    return;
  }
  if(contextId && n==="What else stands out?"){
    const home=get(contextId);
    const used=chosen(q).map(f=>finding(home,f)?.quote);
    const more=home.evidence.filter(v=>!used.includes(v)).slice(0,3);
    h.thread.push(n,more.length?"The description also mentions "+new Intl.ListFormat("en").format(more.map(v=>v.toLowerCase()))+".":"Those are the only details I could verify from the description.");
    h.draft="";persist();chat(true);return;
  }
  if(n==="Show larger homes"){contextId=null;n="Largest homes first";}
  if(contextId && features.some(f=>f[1].test(n))){
    const home=get(contextId);
    const facts=requestedFeatures(n).map(f=>home&&finding(home,f)).filter(Boolean);
    h.thread.push(n,facts.length?"The description mentions "+insightText(facts).toLowerCase()+".":"This listing doesn’t mention that detail.");
    h.draft="";persist();chat(true);return;
  }
  if(specialAnswer(n))return;
  if (contextId && answer(n)) return;
  const building = items.find((r) => r.name.toLowerCase() === n.toLowerCase());
  const area=Object.keys(areas).find(a=>areas[a].includes(norm(n)));
  if (area || building) {
    apply({ ...(!direct && preview || q), building: "", places: building?.name || area });
    return;
  }
  const baseSearch = !direct && d.classList.contains("chat") && preview ? preview : q;
  const a = interpret(n, baseSearch, direct ? null : pending);
  const localReply = a.x && lifestyle(n,baseSearch,a.x);
  if (localReply) a.question = localReply;
  if (direct && a.x) {
    if (a.x.max && a.x.min > a.x.max) {
      $("#suggestions").innerHTML =
        '<p role="alert">The minimum exceeds the maximum. Adjust your price range.</p>' +
        btn("Edit budget", "edit(false, draft)");
      draft = a.x;
      return;
    }
    h.thread.push(
      n,
      "Search applied · " + summary(a.x).replaceAll("&lt;", "<"),
    );
    apply(a.x);
    return;
  }
  h.thread.push(
    n,
    a.compare ? "Compare your shortlist." : chatReply(n,baseSearch,a.x,a.question),
  );
  h.draft = "";
  pending = a.pending;
  preview = a.x;
  persist();
  if (a.compare) return compare();
  if(preview && changedKeys(q,preview).length>2) big=true;
  chat(true);
  if (!direct && !localReply && a.question?.startsWith("I can’t verify")) {
    const thread = h.thread, index = thread.length - 1;
    fetch("/api/clarify", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message:n,intent:mode()}), signal:AbortSignal.timeout(9500)
    }).then(res=>res.ok ? res.json() : null).then(data=>{
      if (!data || h.thread !== thread || thread.length !== index+1 ||
          thread[index] !== a.question || !d.open) return;
      const bubble = [...d.querySelectorAll(".scroll p")].findLast(el=>el.textContent===a.question);
      if (!bubble) return;
      if (preview === a.x && data.preference) {
        const response = lifestyle(n,baseSearch,a.x,data.preference);
        if (response) { thread[index]=chatReply(n,baseSearch,a.x,response); persist(); chat(true); return; }
      }
      if (preview === a.x && ["Lowest price","Space per dirham","Newest"].includes(data.sort)) {
        preview = {...a.x,sort:data.sort};
        thread[index] = "AI suggests sorting by " + data.sort + ". Review before applying.";
        persist();
        chat(true);
        return;
      }
      bubble.textContent = thread[index] =
        data.reason==="filtered" ? a.question : "AI unavailable. Review your search preferences.";
      persist();
    }).catch(()=>{}); // Keep the original answer if unavailable.
  }
}
const feedbackReasons = [
  "Inaccurate information",
  "Irrelevant properties",
  "Didn't understand my preferences",
  "Too much information",
  "Too generic",
  "Other",
];

// Each intent has its own append-only chat history.
function responseFeedback(index) {
  const rating = h.feedback?.[index];
  const choosing = rating?.vote === "down" && !rating.reason;
  const label = !rating || choosing ? "" : "Thanks for your feedback";
  return `<div class="replyFeedback" data-reply="${index}">
    <div class="voteRow" role="group" aria-label="Rate this response">
      <span role="status">${label}</span>
      <button type="button" aria-label="Helpful" aria-pressed="${rating?.vote === 'up'}" onclick="rateReply(this,'up')">👍</button>
      <button type="button" aria-label="Not helpful" aria-pressed="${rating?.vote === 'down'}" aria-expanded="${choosing}" onclick="rateReply(this,'down')">👎</button>
    </div>
    ${choosing ? `<div class="reasonList" role="group" aria-label="What went wrong?">
      ${feedbackReasons.map((reason,i)=>`<button type="button" onclick="rateReply(this,'down',${i})">${reason}</button>`).join("")}
    </div>` : ""}
  </div>`;
}
function rateReply(button,vote,reasonIndex) {
  const block = button.closest(".replyFeedback");
  const index = Number(block.dataset.reply);
  const ratings = h.feedback ??= {};
  const prior = ratings[index];
  if (prior?.vote === vote && !prior.reason && reasonIndex == null) delete ratings[index];
  else ratings[index] = {vote,reason:feedbackReasons[reasonIndex]};
  persist();
  // Replace just the controls so the draft and surrounding replies stay intact.
  const template = document.createElement("template");
  template.innerHTML = responseFeedback(index);
  const next = template.content.firstElementChild;
  block.replaceWith(next);
  const target = next.querySelector(vote === "up" ? "button" : "button[aria-expanded]");
  target.focus({preventScroll:true});
  target.scrollIntoView({block:"nearest"});
  if (next.querySelector(".reasonList")) next.scrollIntoView({block:"start"});
}

function chat(keep = false) {
  if (!keep) {
    preview = null;
    big = false;
  }
  if (contextId && !keep) big = true;
  draft = preview;
  let options =
    pending === "size"
      ? ["Over 140 m²"]
      : pending === "value"
        ? ["Lower price", "More space per dirham"]
        : [
            "I’d settle for two bedrooms if it’s over 140 m², ideally with an open kitchen.",
            "Move by March 2027",
            "Raise budget by 10%",
            "Compare favourites",
            "Better value",
          ];
  if(!pending && mode()==="Invest")options=["Estimate gross yield","Show price growth","Lowest price per m²","Exclude tenanted","Compare favourites"];
  if (!pending && !contextId && mode()!=="Invest") options=discover(preview||q).slice(0,4).map(o=>o.label);
  const areaChat=!contextId&&page==="map";
  if(areaChat) options=[];
  const previous=d.open && d.classList.contains("chat") ? d.querySelector(".scroll") : null;
  const previousTop=previous?.scrollTop||0;
  const appended=previous && h.thread.length>Number(previous.dataset.turns);
  const investing=areaChat && mode()==="Invest";
  const questions=areaChat ? (investing ? [...investmentQuestions().keys()] :
    ["What’s "+mapArea+" like?",...(mapArea==="Dubai Marina"?["How do I get around by metro?","Can I walk to the beach?"]:["What are historical median rents?"]),"What do matching homes cost?"]) : [];
  const mapSummary=areaChat && mapHomes.length ? esc(mapArea) : q.places||q.building ? locationLabel(q) : "All areas";
  if(contextId && !pending){
    const home=get(contextId);
    options=[...(mode()==="Invest"?["Estimate gross yield"]:[]),...(home?.evidence?.some(v=>!chosen(q).some(f=>finding(home,f)?.quote===v))?["What else stands out?"]:[]),"Find similar homes for less","Show larger homes","Compare with saved homes"];
  }
  if(!pending&&!contextId&&!areaChat) options.push("Show larger homes","Lowest price");
  const lastPrompt=contextId && h.thread.length===listingStart?"":h.thread.at(-2)||"";
  options=options.filter(v=>!lastPrompt.endsWith(v));
  modal(
    investing?mapArea+" investments":page==="map"&&!contextId?"Ask about "+(mapArea==="Dubai Marina"?"Marina":mapArea):mode()==="Invest"?"Investment AI":"Ask AI",
    `${contextual()}${areaChat||contextId?"":`<small>${mapSummary}</small>`}<div class=scroll data-turns="${h.thread.length}">${contextId?matchIntro(get(contextId)):""}${h.thread.map((v, i) => contextId && i<listingStart?"":(i % 2 ? "<p>" + esc(v.replace(/\d+\.\d+(?=\s*(?:m²|sq ft|sqm|km\b|minutes?\b))/gi, n=>String(Math.round(+n)))) + "</p>" + responseFeedback(i) : "<div class=bubble>" + esc(v) + "</div>")).join("") || (contextId ? "" : investing?"<p>"+(mapHomes.length?"What would you like to compare in "+mapArea+"?":"Try widening your filters to compare investments.")+"</p>":areaChat?"<p>What would you like to know about "+mapArea+"?</p>":"<p>What would make a home work for you?</p>")}${areaChat?'<div class="areaQuestions">'+questions.filter(t=>t!==lastPrompt).slice(0,4).map(t=>btn(t,`ask(${JSON.stringify(t)})`,"soft")).join("")+"</div>":""}${chatActions(preview)}</div><div class=strip>${options.map(v=>btn(esc(v), "ask("+JSON.stringify(v)+")", "soft")).join("")}</div><form onsubmit="event.preventDefault();ask($('#reply').value)"><input id=reply aria-label="Reply" placeholder="${contextId ? "Ask about this home or refine…" : areaChat?"Ask about the area…":"Reply…"}" value="${esc(h.draft)}" oninput="h.draft=this.value;persist()"><button class=purple>Send</button></form><div class=row><small></small>${btn(big ? "Collapse" : "Expand", "big=!big;chat(true)", "bare")}</div>`,
    "chat" + (big ? " big" : "") + (areaChat?" areaChat":""),
  );
  const pane=d.querySelector(".scroll");
  const latest=[...pane.querySelectorAll(".bubble")].at(-1);
  const target=contextId && !latest ? 0 : latest && !preview ? Math.min(pane.scrollHeight-pane.clientHeight,latest.getBoundingClientRect().top-pane.getBoundingClientRect().top+pane.scrollTop-18) : pane.scrollHeight;
  if(appended && !matchMedia("(prefers-reduced-motion: reduce)").matches){
    pane.scrollTop=previousTop;
    for(const el of [latest,latest?.nextElementSibling]) el?.animate(
      [{opacity:0,transform:"translateY(16px)"},{opacity:1,transform:"translateY(0)"}],
      {duration:300,delay:el===latest?0:90,fill:"backwards"});
    requestAnimationFrame(()=>pane.scrollTo({top:target,behavior:"smooth"}));
  }else pane.scrollTop=target;
}
d.addEventListener("close", () => {
  if (!d.open) contextId = null;
});
d.onclick = (e) => {
  if (e.target === d && e.clientY < d.getBoundingClientRect().top) d.close();
};
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !d.open && page !== "home") go();
});
window.onpopstate = () => {
  if (d.open) {
    d.close();
    if (page !== "home") window.history.pushState({ feed: true }, "");
  } else go();
};
let touch;
d.ontouchstart = (e) => (touch = e.touches[0].clientY);
d.ontouchend = (e) => {
  if (
    !d.classList.contains("chat") ||
    touch > d.getBoundingClientRect().top + 70
  )
    return;
  let dy = e.changedTouches[0].clientY - touch;
  if (dy > 75 && !big) d.close();
  else if (Math.abs(dy) > 60) {
    big = dy < 0;
    chat(true);
  }
};
// The Next.js parent owns authentication. Only authorized image bytes enter this frame.
let privateRows;

const photoPreviews = new Map();
// Fetch the verified original independently of the browser's image request.
// Share in-flight downloads across cards and details, without retaining the whole feed.
const recoveryPhotos = new Map();
function originalPhoto(digest) {
  if (!recoveryPhotos.has(digest)) {
    const pending = fetch("/gallery/"+digest+".json")
      .then(response => {
        if (!response.ok) throw Error("Gallery unavailable");
        return response.json();
      })
      .then(async data => {
        const full = new Image();
        full.src = "data:image/jpeg;base64," + data.jpeg;
        await full.decode();
        return full.src;
      })
      .catch(error => {
        if (recoveryPhotos.get(digest)===pending) recoveryPhotos.delete(digest);
        throw error;
      });
    recoveryPhotos.set(digest,pending);
    if (recoveryPhotos.size>36) recoveryPhotos.delete(recoveryPhotos.keys().next().value);
  }
  return recoveryPhotos.get(digest);
}
async function imageFallback(img) {
  const original = img.getAttribute("src");
  const digest = original.match(/^\/photos\/([a-f0-9]{64})\.jpg$/)?.[1];
  img.onerror = null;
  img.src = photoPreviews.get(original) || "/photo-unavailable.svg";
  if (!digest) return;
  for (const delay of [0,1000,4000,12000]) {
    if (delay) await new Promise(resolve=>setTimeout(resolve,delay));
    if (!img.isConnected) return;
    try {
      const full = await originalPhoto(digest);
      if (img.isConnected) img.src = full;
      return;
    } catch {
      // Keep the preview while connectivity recovers.
    }
  }
  const retry=img.nextElementSibling;
  retry.onclick = () => {
    retry.textContent="";
    img.onerror=()=>imageFallback(img);
    img.src=original;
  };
  img.nextElementSibling.textContent = "Tap to retry photo";
}
function privateGallery(r, detailView) {
  const photos = r.photos;
  if (!photos.length)
    return `<div class="listingMeta"><span>Ready apartment</span><span>Photo unavailable</span></div>`;
  const agent = agents[r.rank % agents.length];
  const frames = photos
    .map(
      (photo, index) => `<div class="privateFrame">
    <img loading="lazy" src="${esc(photo.object_path)}" onerror="imageFallback(this)" alt="Property image ${index + 1}" ${detailView ? "" : `onclick="detail('${r.id}')"`}>
    <small>${photo.kind === "photo" ? "" : "AI-generated illustration"}</small></div>`,
    )
    .join("");
  return `<div class="photo gallery"><div class=rail tabindex=0 data-id="${r.id}" onscroll="syncGallery(this)">${frames}</div>
    <span class=agent><b class=initial>${agent.split(" ").map(w=>w[0]).join("")}</b><i>Sample agent</i><br>${agent}</span>
    ${badges(r)}
    ${
      photos.length > 1
        ? `<span class=dots>${photos.map(() => "<i></i>").join("")}</span>
    <button class=prev aria-label="Previous photo" onclick="stepGallery(this,-1)">${icon("back")}</button>
    <button class=next aria-label="Next photo" onclick="stepGallery(this,1)">${icon("back")}</button>`
        : ""
    }</div>`;
}
function showInventory(rows) {
  photoPreviews.clear();
  for (const row of rows) for (const photo of row.listing_images || []) {
    if (photo.preview) photoPreviews.set(photo.object_path, "data:image/webp;base64,"+photo.preview);
  }
  privateRows = rows.map((row, i) => ({
    id: "live" + (row.galleryId || i),
    // Only plain building names may enter the prototype's HTML and action templates.
    name:
      String(row.building_or_project || row.subcommunity || "")
        .replace(/[^\p{L}\p{M}\p{N} .,-]/gu, "")
        .trim() || "Dubai Marina",
    area:row.community==="Jumeirah Village Circle"?"JVC":row.community||"Dubai Marina",
    market:row.market,
    p: row.price_aed,
    b: row.bedrooms,
    baths: row.bathrooms,
    m: row.area_sqft * 0.09290304,
    evidence:row.evidence||[],related:row.related||{},indexed:row.indexed===true,
    description:row.demo?.description,
    occupancy:row.demo?.occupancy||"Unknown",
    k: row.demo?.kitchen||"Unknown",
    o: row.demo?.occupancy==="Tenanted"?"Listed as tenanted":row.demo?.occupancy==="Vacant"?"Listed as vacant":"Check move-in date",
    photos: [...(row.listing_images || [])]
      .sort((a, b) => a.position - b.position)
      .slice(0, 3),
    rank: i,
  }));
  render();
};
async function loadHomes() {
  $("main").textContent = "Loading Dubai homes…";
  try {
    const result = await fetch("/api/homes");
    if (!result.ok) throw Error();
    const rows = await result.json();
    if (!rows.length) throw Error();
    showInventory(rows);
    if(new URLSearchParams(location.search).has("welcome")) welcome();
  } catch {
    $("main").innerHTML = '<p>Could not load Dubai homes.</p><button onclick="loadHomes()">Try again</button>';
  }
}
if (privateMode) loadHomes();
else render();
