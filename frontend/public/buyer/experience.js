function welcome() {
  d.className = "intro";
  d.setAttribute("tabindex", "-1");
  d.innerHTML = `<div class=orbit aria-hidden="true">${searchSpark}<i>✦</i><i>✦</i></div>
 <section>
 <h1>A search that<br>gets to know you.</h1>
 <p>Explore two visits, one continuous search.</p>
 <div class="steps">
   <div class="demoStep">
     <svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6M7 11l3-3 3 3v2H7Z"/></svg>
     <div><b>Day 1</b><strong>Find your matches</strong><span>Search in your own words, refine your preferences and save your search.</span></div>
   </div>
   <div class="demoStep">
     <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M17 10v1c0 4 3 4 3 6H4c0-2 3-2 3-6V9a5 5 0 0 1 6-5M10 20q2 2 4 0"/><circle cx="18" cy="5" r="2.5" fill="currentColor"/></svg>
     <div><b>Day 2</b><strong>Pick up where you left off</strong><span>See new matches and price drops for your saved search.</span></div>
   </div>
 </div>
 ${btn("Start exploring · Day 1 →", "demoDay(1)", "primary full")}
 ${btn("Preview Day 2", "demoDay(2)", "bare full")}
 <div class="demoInfo"><strong>About this prototype</strong>Search a snapshot of a real listing segment. OpenAI can interpret requests live.<br>Overnight updates, agents, badges and viewing history are simulated.</div></section>`;
  if (!d.open) d.showModal();
  d.scrollTop=0;
  d.focus();
  d.removeAttribute("tabindex");
}
function demoControls() {
  modal(
    "Demo",
    btn("Welcome", "welcome()", "full") +
      btn("Day 1 · Discover", "demoDay(1)", "full") +
      btn("Day 2 · Return", "demoDay(2)", "full") +
      btn("Reset demo", "resetDemo()", "bare full link"),
  );
}
function templatePage(name) {
  modal(
    name,
    `<p>This section is outside the prototype. You can explore homes for sale or try the investor tools.</p>${btn("Explore homes", "chooseMode('Buy')", "primary full")}`,
  );
}
function projects() {
  modal(
    "New projects",
    `<p>Explore off-plan homes in Dubai. This preview includes only completed apartments.</p>${btn("View off-plan · 0 properties", "apply({...q,completion:'Off-plan'})", "full primary")}`,
  );
}
function demoDay(n) {
  const returning=s.day===2 && n===2;
  if (mode() === "Rent") s.intent = "Buy";
  s.demo = false;
  s.day = n;
  contextId = pending = preview = undo = null;
  h = mode() === "Buy" ? s.mine : (s.Invest ??= historyData());
  h.q =
    (returning && h.base) ||
    (n===2 && h.saved) ||
    h.last ||
    h.saved ||
    (n === 2
      ? {
          ...fresh,
          places: "Dubai Marina",
          property: "Apartment",
          max: 2300000,
          ...(mode() === "Invest"
            ? { sort: "Space per dirham" }
            : { k: "Prefer open" }),
        }
      : fresh);
  if (n === 2 && !(returning && h.base)) {
    h.base = { ...h.q };
    const ids = privateRows.filter((r) => !reason(r, h.q)).map((r) => r.id);
    const signature = JSON.stringify(h.base);
    if (h.signature !== signature) {
      h.returnIDs = ids
        .sort((a, b) => +h.saves.includes(b) - +h.saves.includes(a))
        .slice(0, 9);
      h.signature = signature;
      h.read = [];
    }
  }
  go();
}
function returnRows() {
  return privateRows.map((r) => {
    const i = h.returnIDs?.indexOf(r.id) ?? -1;
    if (i < 0) return {...r, demoHours:r.rank%4===0 ? 2+r.rank%19 : 0};
    const event = [1, 0, 0, 2, 1, 0, 2, 0, 1][i];
    const drop = Math.max(5000,Math.round(r.p * 0.025 / 5000)*5000);
    const reduced=event===1 && r.p-drop>= (h.base?.min||0) && r.p>drop;
    return {...r, old:r.p, p:reduced?r.p-drop:r.p, event:event===1&&!reduced?2:event};
  });
}
function reviewUpdate(id){
  if(get(id)?.event==null || h.read.includes(id))return;
  h.read.push(id);
  render();
  if(d.open && d.classList.contains("propertyPage")) {
    const control=d.querySelector(".detailReview");
    if(control){control.textContent="✓ Reviewed";control.disabled=true;}
  }
}
function returnCard() {
  const rows = matches(),
    all = rows.filter(r=>r.event!=null), changes=all.filter(r=>!h.read.includes(r.id));
  const hiddenUpdates=(h.returnIDs||[]).filter(id=>h.hidden[id]&&!h.read.includes(id)).length;
  const investing = mode() === "Invest";
  return (
    searchHeader() +
    `<section class="aiPanel returnPanel">
 <div class="returnTitle"><div class=eyebrow>${searchSpark} UPDATES TO REVIEW</div>${btn("✦ My preferences", "edit(true)", "bare link")}</div>
 <h2>${"Your "+locationLabel(q)+(investing?" investments":" search")}</h2>
 <div class=metrics>${labels.map((label, i) => btn(`<strong>${changes.filter((r) => r.event === i).length}</strong>${label}`, `go('list',${i})`)).join("")}</div>
 ${changes.length?"":'<small class=reviewHint>'+(hiddenUpdates?"No visible updates left.":all.length?"You’ve reviewed every update.":"No updates for this search.")+'</small>'}
 ${hiddenUpdates?btn("Hidden updates · "+hiddenUpdates,"go('hidden')","bare historyLink"):""}
 ${changes.length?btn("Review "+changes.length+(changes.length===1?" update":" updates"),"go('list',4)","primary full"):""}
 ${all.length>changes.length?btn("See all updates · "+all.length,"go('list',3)","bare historyLink"):""}
 </section>
 ${btn("All results · " + rows.length + " properties　›", "go('list')", "bare resultLink")}
 ${hiddenShortcut()}${rows.slice(0, 3).map(card).join("")}${btn("See all properties", "go('list')", "full")}`
  );
}
function rate(r) {
  return Math.round(r.p / r.m);
}
function rentLabel(x){
  return x.modelRent ? money(x.modelRent)+" assumed rent" : "area median rent";
}
function grossYield(r,x=q){
  return 100*(x.modelRent||r.market?.rent||0)/r.p;
}
function investLine(r){
  if(!r.market)return "Comparable sales unavailable";
  const gap=Math.round(100*(rate(r)/r.market.sqm-1));
  return gap ? Math.abs(gap)+"% "+(gap>0?"above":"below")+" median sale price/m²" : "Near median sale price/m²";
}
function growthLabel(m){
  return (m.yoy>0?"+":"")+m.yoy.toFixed(1)+"%";
}
function growthPanel(m){
  if(!Number.isFinite(m.yoy))return "";
  return `<div class="growth"><b>Year-over-year appreciation · ${growthLabel(m)}</b>
  <p>Median sale price per m² · 1 Jan – 19 Dec</p>
  <div>2025 <strong>${money(m.prior_sqm)}</strong> ${m.prior_count.toLocaleString()} sales</div>
  <div>2026 <strong>${money(m.recent_sqm)}</strong> ${m.recent_count.toLocaleString()} sales</div>
  <small>Based on similar homes in this area. The mix of sales can change each year. Individual returns may differ.</small></div>`;
}
function historyPanel(r){
  const m=r.market;
  if(!m)return "";
  return `<section class=market><h3>${r.area} · ${bedLabel(r.b)}</h3>${growthPanel(m)}
  <p>Median annual rent <b>${money(m.rent)}</b><br><small>${m.rentals.toLocaleString()} contracts · 24 Jun – 20 Dec 2026</small></p>
  <p>Median sale <b>${money(m.sale)}</b> · ${money(m.sqm)}/m²<br><small>${m.sales.toLocaleString()} sales · 1 Jan – 21 Dec 2026</small></p>
  <b>${grossYield(r).toFixed(2)}% estimated gross yield</b>
  <p>${money(q.modelRent||m.rent)} ${q.modelRent?"custom annual rent":"median annual rent"} ÷ ${money(r.p)} asking price</p>
  <small>Dubai Land Department records for this area and bedroom count. Actual rent is unknown. Excludes fees, vacancy and financing.</small></section>`;
}
function fit(r, compact = false) {
  const good = [],
    check = [];
  if (reason(r, q)) check.push(reason(r, q));
  else {
    if (mode() === "Invest") {
      if (grossYield(r)) good.push(grossYield(r).toFixed(1)+"% est. gross yield");
      if (Number.isFinite(r.market?.yoy)) {
        const trend = r.market.yoy < 0 ? check : good;
        trend.push(growthLabel(r.market)+" area price/m² YoY");
      } else check.push(investLine(r));
    }
    if (!compact && q.beds)
      good.push(r.b === 2 && q.extra ? "Larger two-bed" : bedLabel(r.b));
    if (q.max)
      good.push(
        q.max === r.p ? "At budget" : money(q.max - r.p) + " under budget",
      );
    if (!compact && q.min && !q.max) good.push("Within price range");
    if (!compact && q.size) good.push(Math.round(r.m) + " m²");
    if (q.k !== "Any") {
      if (r.k === "Unknown") check.push("Kitchen layout isn’t listed");
      else if (r.k === "Closed") check.push("Closed kitchen");
      else good.push("Open kitchen");
    }
    if (q.date || q.vacant) {
      if (r.occupancy === "Vacant") good.push("Listed as vacant");
      else
        check.push(
          r.occupancy === "Tenanted"
            ? "Currently tenanted"
            : "Move-in date isn’t listed",
        );
    }

    if (!compact && !good.length && !check.length && (q.property || q.completion))
      good.push([q.completion, q.property].filter(Boolean).join(" "));
  }
  return (
    (good.length ? `<span class=matches>✓ ${good.join(" · ")}</span>` : "") +
    (check.length ? `<span class=clarify>ⓘ ${check.join(" · ")}</span>` : "")
  );
}
function badges(r) {
  const viewed = h.viewed?.[r.id],
    mins = Math.max(0, Math.floor((Date.now() - viewed) / 60000));
  const time =
    mins < 1
      ? "just now"
      : mins < 60
        ? mins + " min ago"
        : mins < 1440
          ? Math.floor(mins / 60) + (mins<120?" hour ago":" hours ago")
          : Math.floor(mins / 1440) + (mins < 2880 ? " day ago" : " days ago");
  return `<div class=stamps>${r.rank % 3 === 1 ? '<span title="Sample verification badge">Verified</span>' : ""}<span>${viewed ? "Last viewed: " + time : r.demoHours ? "Last viewed: "+r.demoHours+" hours ago" : ["1 hour ago", "4 hours ago", "2 days ago", "1 week ago", "1 month ago"][Math.min(4, Math.floor(r.rank / 22))]}</span></div>`;
}
function heart(id) {
  const saved = h.saves.includes(id);
  return `<button aria-label="${saved ? "Unsave" : "Save"} home" class="heart ${saved ? "link" : ""}" onclick="toggle('${id}');if(d.classList.contains('propertyPage')&&d.open) detail('${id}')">${icon("Activity")}</button>`;
}
function card(r) {
  const id = r.id,
    hint = evidenceCard(r,q);
  return `<article><div class=cardPhoto>${gallery(r)}<button class=askHome aria-label="Ask AI about ${r.name}" onclick="listingAI('${id}')">${searchSpark}</button></div><div class=pad>
 ${r.event != null ? `<span class=tag>${["New listing","Price drop","Updated"][r.event]}${r.old !== r.p ? " · was " + money(r.old) : ""}</span>` : ""}
 <div class=row><strong class=grow>${money(r.p)}${mode() === "Rent" ? "/year" : ""}</strong>
 <button class="hideHome bare" aria-label="Hide listing" onclick="hide('${id}')"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 2l20 20M9 5q8-2 13 7l-3 4M5 7l-3 5q6 10 15 6M10 10a3 3 0 0 0 4 4"/></svg></button>${heart(id)}</div>
 <button class=address onclick="detail('${id}')"><b>${r.name}</b> | ${r.area||"Dubai Marina"}</button>
 <div class=spec>Apartment · ${facts(r)}</div>
 ${hint}
 ${contacts(id)}
 ${r.event != null ? btn(h.read.includes(id) ? "✓ Reviewed" : "Mark reviewed", h.read.includes(id) ? "" : `reviewUpdate('${id}')`, "bare full") : ""}</div></article>`;
}
function showSheet(title,body){
  const sheet=document.createElement("dialog");
  sheet.className="infoSheet";
  sheet.setAttribute("aria-label",title);
  sheet.innerHTML='<header><b>'+esc(title)+'</b><button aria-label="Close '+esc(title)+'">×</button></header><div class="sheetCopy">'+body+'</div>';
  document.body.append(sheet);
  sheet.querySelector("button").onclick=()=>sheet.close();
  sheet.onclick=event=>{if(event.target===sheet && event.clientY<sheet.getBoundingClientRect().top)sheet.close()};
  sheet.onclose=()=>sheet.remove();
  sheet.showModal();
  return sheet;
}
function aboutHome(r){
  const copy=(r.description||facts(r)).trim();
  const tags=[...new Set([...(r.evidence||[]),...Object.keys(r.related||{})].map(v=>v.toLowerCase()))].slice(0,3);
  return '<section class="aboutHome"><h3>Description</h3><div class="homeTags">'+tags.map(v=>'<span>'+esc(v)+'</span>').join("")+'</div><p>'+esc(copy)+'</p>'+
    (r.description?btn("See full description","fullCopy("+JSON.stringify(r.id)+")","moreCopy"):"")+
    (r.description?'<small>Generated for this prototype</small>':"")+'</section>';
}
function fullCopy(id){
  showSheet("Description",'<p>'+esc(get(id).description)+'</p><small>Generated for this prototype</small>');
}
function payment(price,down=20,rate=4,years=25){
  const loan=price*(1-down/100), monthly=rate/1200;
  return Math.round(monthly?loan*monthly/(1-(1+monthly)**(-12*years)):loan/(12*years));
}
function estimateHome(id,mortgage){
  const price=get(id).p;
  const inputs=mortgage?[["Down payment (%)",20,100],["Annual interest (%)",4,30],["Years",25,40]]:[["Down payment (%)",20,100],["Transfer fees (%)",4,100],["Other fees (AED)",0,price]];
  const sheet=showSheet(mortgage?"Mortgage estimate":"Upfront costs",
    '<p>Illustration for '+money(price)+'. Adjust the assumptions below.</p>'+
    inputs.map(([label,value,max],i)=>'<label>'+label+'<input type="number" min="'+(mortgage&&i===2?1:0)+'" max="'+max+'" step="'+(mortgage&&i===2?1:"any")+'" required value="'+value+'"></label>').join("")+
    '<strong></strong><small>'+(mortgage?"Fixed rate, principal and interest only. Excludes insurance and fees.":"Includes only your deposit and the fees entered. Confirm actual costs with your lender and agent.")+'</small>');
  const fields=[...sheet.querySelectorAll("input")];
  sheet.oninput=()=>{
    const [a,b,c]=fields.map(el=>el.valueAsNumber);
    sheet.querySelector("strong").textContent=fields.every(el=>el.validity.valid)?
      (mortgage?money(payment(price,a,b,c))+" per month":money(Math.round(price*(a+b)/100+c))+" upfront"):"Check the amounts above.";
  };
  sheet.oninput();
}
function homeActions(r){
  const id=JSON.stringify(r.id);
  const items=[
    ["Upfront<br>costs",icon("tag"),"estimateHome("+id+",false)"],
    ["Mortgage estimate<br>"+money(payment(r.p))+"/mo",icon("building"),"estimateHome("+id+",true)"],
    ["View on<br>map",icon("map"),"mapArea="+JSON.stringify(r.area||"Dubai Marina")+";go('map')"]
  ];
  return '<div class="homeActions">'+items.map(([label,symbol,action])=>btn("<i>"+symbol+"</i><span>"+label+"</span>",action)).join("")+'</div>';
}
function detail(id) {
  const r = get(id);
  (h.viewed ??= {})[id] = Date.now();
  h.views = [id, ...h.views.filter((x) => x !== id)];

  render();
  const invest = mode() === "Invest";
  d.className = "propertyPage";
  d.innerHTML = `<div class=propertyNav>${btn(icon("back"), "d.close()")}${heart(id)}${btn("✦ Ask AI", `listingAI('${id}')`)}</div>
 <div class=propertyScroll>${gallery(r, true)}
 <section class="homeIntro"><h2>${money(r.p)}</h2><b>${r.name}</b><p>${r.area||"Dubai Marina"}, Dubai<br>Apartment · ${facts(r)}</p>
 ${r.event===1?'<p class="dropNote">Down '+money(r.old-r.p)+' from '+money(r.old)+'</p>':""}
 ${r.event!=null?btn(h.read.includes(id)?"✓ Reviewed":"Mark reviewed",`reviewUpdate('${id}')`,"full soft detailReview"):""}
 ${homeActions(r)}</section>
 <section class=aiPanel onclick="if(!event.target.closest(\x27button\x27))listingAI(\x27${id}\x27)"><div class=eyebrow>${searchSpark} ${invest ? "INVESTMENT BRIEF" : "YOUR AI SUMMARY"}</div>
 <ul><li>${chosen(q).some(f=>finding(r,f)?.weight===3)?esc(insightText(chosen(q).map(f=>finding(r,f)).filter(v=>v?.weight===3))):fit(r) || bedLabel(r.b) + " across " + Math.round(r.m) + " m² in "+r.area}</li>
 <li>${invest ? money(rate(r)) + "/m² asking. Check actual rent, service charges and vacancy before estimating returns." : r.occupancy === "Tenanted" ? "A tenancy could delay move-in. Confirm lease expiry." : "Check possession, views and the floor plan before committing."}</li></ul>
 ${btn(invest ? "✦ Model rental yield" : "✦ Ask about this apartment", invest ? `listingAI('${id}');ask('Estimate gross yield')` : `listingAI('${id}')`, "full")}</section>
 ${invest?historyPanel(r):""}
 <section class="specRows"><h3>Property details</h3>${[
   ["Property type", "Apartment"],
   ["Bedrooms", r.b||"Studio"],
   ["Bathrooms", r.baths ?? "Check with agent"],
   ["Size", Math.round(r.m) + " m²"],
   ["Kitchen", r.k],
   ["Occupancy", r.occupancy || "Unknown"],
 ]
   .map(([a, b]) => `<p class=row>${a}<b>${b}</b></p>`)
   .join("")}${btn("Compare homes", "compare("+JSON.stringify(id)+")","moreCopy")}</section>
 ${aboutHome(r)}</div>
 <div class=agentDock><b>${agents[(r.rank || 0) % agents.length]}</b> · Sample agent${contacts(id)}</div>`;
  if (!d.open) d.showModal();
  restoreGalleries(d);
}
function hide(id) {
  const r = get(id);
  const options = ["Too expensive", "Too small", "Avoid " + r.name];
  if (r.occupancy === "Tenanted") options.unshift("Currently tenanted");
  if (r.k === "Closed") options.unshift("Closed kitchen");
  if (mode() === "Invest") options.unshift("High price per m²");
  modal(
    "Hide this listing",
    `<p>${r.name} · ${money(r.p)}</p><div class=aiPanel><div class=eyebrow>${searchSpark} SUGGESTED REASONS</div>
 ${options.map((t) => btn(t, `document.querySelector('#whyHide').value=${JSON.stringify(t)}`, "soft")).join("")}
 <textarea id=whyHide rows=2 maxlength=180 placeholder="Or tell us why this home doesn’t work"></textarea></div>
 ${btn("Hide listing", `reject('${id}')`, "primary full")}`,
  );
}
function reject(id) {
  const reasonText = $("#whyHide").value.trim() || "Not for me",
    r = get(id);
  const byRule = /per m²/.test(reasonText)
    ? [(x) => rate(x) >= rate(r), money(rate(r)) + "/m² or higher"]
    : /expensive|budget|pricey/i.test(reasonText)
      ? [(x) => x.p >= r.p, money(r.p) + " or more"]
      : /small|space|larger/i.test(reasonText)
        ? [(x) => x.m <= r.m, "up to " + r.m.toFixed(1) + " m²"]
        : /tenan|occupied/i.test(reasonText)
          ? [(x) => x.occupancy === "Tenanted", "listed as tenanted"]
          : /closed kitchen/i.test(reasonText)
            ? [(x) => x.k === "Closed", "closed kitchen"]
            : /building|tower/i.test(reasonText) ||
                reasonText === "Avoid " + r.name
              ? [(x) => x.name === r.name, r.name]
              : null;
  const similar = byRule
    ? items
        .filter((x) => !h.hidden[x.id] && x.id !== id && byRule[0](x))
        .map((x) => x.id)
    : [];
  h.hidden[id] = reasonText;
  h.batch = { ids: similar, text: reasonText, original: id };
  (h.hideGroups ??= []).unshift({ ids: [id], reason: reasonText });
  render();
  modal(
    "Listing hidden",
    `<div class=aiPanel><div class=eyebrow>${searchSpark} REFINE MY SEARCH</div>
 ${
   similar.length
     ? `<p>Also hide ${similar.length} other homes · ${byRule[1]}?</p>${btn("Hide all matching homes", "hideBatch()", "primary full")}`
     : byRule
       ? "<p>No other listings match that reason.</p>"
       : "<p>I can’t verify that reason across listings. Refine your preferences to narrow the search.</p>" +
         btn("My preferences", "edit(true)", "full")
 }</div>
 ${btn("Only this listing", "d.close()", "full")}
 ${btn("Undo", `restoreHomes(["${id}"])`, "bare link")}${btn("View hidden homes", "go('hidden')", "bare")}`,
  );
}
function hideBatch() {
  for (const id of h.batch.ids) h.hidden[id] = h.batch.text;
  h.hideGroups[0].ids.push(...h.batch.ids);
  d.close();
  render();
  modal(
    "Homes hidden",
    btn("Restore this group", "restoreHomes(h.hideGroups[0].ids)", "full") +
      btn("View hidden homes", "go('hidden')", "full"),
  );
}
function restoreHomes(ids) {
  const restored = new Set(ids);
  for (const id of ids) delete h.hidden[id];
  h.hideGroups = (h.hideGroups || [])
    .map((g) => ({ ...g, ids: g.ids.filter((id) => !restored.has(id)) }))
    .filter((g) => g.ids.length);
  d.close();
  render();
}
function hiddenHomes() {
  const groups = h.hideGroups || [];
  const count = Object.keys(h.hidden).length;
  return `<h2>Hidden homes · ${count}</h2>${count ? "<p>Expand a group to review individual homes.</p>" : "<p>Homes you hide will appear here, grouped by the reason you gave.</p>"}${groups
    .map(
      (g, i) => `<section class=hiddenGroup>
 <div><b>${esc(g.reason)}</b>${btn(g.ids.length > 1 ? "Restore group" : "Restore", `restoreHomes(h.hideGroups[${i}].ids)`, "bare link")}</div>
 <details><summary>${g.ids.length} ${g.ids.length === 1 ? "home" : "homes"}</summary>
 ${g.ids.map((id) => `<div>${btn(get(id).name + " · " + money(get(id).p), `detail('${id}')`, "bare")}${btn("Restore", `restoreHomes(['${id}'])`, "bare link")}</div>`).join("")}</details></section>`,
    )
    .join("")}
 ${btn("Back to results", "go('list')", "full")}`;
}
function refineChat() {
  contextId = pending = null;
  chat();
  $("#reply").focus();
}
function enhance(i) {
  const choices = [];
  function offer(text, patch) {
    const x = { ...q, ...patch };
    if (Object.keys(patch).every((k) => q[k] === x[k])) return;
    const n = matches(x).length;
    if (n)
      choices.push(
        btn(
          text + " · " + n,
          `apply({...q,...${JSON.stringify(patch)}})`,
          "soft",
        ),
      );
  }
  if (mode() === "Invest" && !q.yieldFloor)
    offer("7% gross · " + rentLabel(q), {
      yieldFloor: 7,
    });
  if (
    !q.vacant &&
    !/tenanted|vacant/i.test(q.note) &&
    matches().some((r) => r.occupancy === "Tenanted")
  )
    offer("Exclude tenanted homes", { vacant: true });
  if (q.beds === 2 && !q.extra)
    offer("Include 3 beds within budget", { beds: "2–3" });
  if (!q.beds && !q.extra) offer("Focus on 3 beds", { beds: 3 });
  if (q.beds === 3 && !q.extra)
    offer("Include 2 beds over 140 m²", { extra: 140 });
  if (!q.size && !q.extra) offer("At least 125 m²", { size: 125 });
  if (!q.max && q.min < 2300000) offer("Up to AED 2.3M", { max: 2300000 });
  if (q.max && items.some((r) => r.p > q.max && r.p <= q.max * 1.1))
    offer("Widen budget by 10%", { max: Math.round(q.max * 1.1) });
  if ((!q.beds || mode() === "Invest") && q.sort === "Best match")
    offer("Lower price per m² first", { sort: "Space per dirham" });
  const start = choices.length ? Math.floor(i / 8) % choices.length : 0;
  return `<section class="aiPanel enhance"><button class="eyebrow bare" onclick="refineChat()">${searchSpark} Enhance your search　›</button>
 ${choices.slice(start).concat(choices.slice(0, start)).slice(0, 2).join("") || btn("Explore other preferences", "edit(true)", "bare")}</section>`;
}
function dateField(action) {
  const now = new Date();
  const iso = (m, end = false) => {
    const x = new Date(now.getFullYear(), now.getMonth() + m, 1, 12);
    x.setDate(
      end
        ? 0
        : Math.min(
            now.getDate(),
            new Date(x.getFullYear(), x.getMonth() + 1, 0).getDate(),
          ),
    );
    return x.toISOString().slice(0, 10);
  };
  const dates = {
    "": "Flexible",
    [iso(1, true)]: "By the end of this month",
    [iso(1)]: "Within a month",
    [iso(3)]: "Within 3 months",
    [iso(6)]: "Within 6 months",
  };
  if (draft.date && !dates[draft.date])
    dates[draft.date] = new Date(draft.date + "T12:00").toLocaleDateString(
      "en-GB",
      { dateStyle: "medium" },
    );
  return `<label>Move in<select onchange="draft.date=this.value;${action}">${Object.entries(
    dates,
  )
    .map(
      ([v, t]) =>
        `<option value="${v}" ${draft.date === v ? "selected" : ""}>${t}</option>`,
    )
    .join("")}</select></label>`;
}
function investFields(action) {
  return `<section class=aiPanel><div class=eyebrow>${searchSpark} GROSS YIELD SCENARIO</div>
 <label>Annual rent override (AED)<input type=number min=1 placeholder="Use area medians" value="${draft.modelRent||""}" oninput="draft.modelRent=Math.max(0,+this.value);${action}"></label>
 <label>Minimum gross yield (%)<input type=number min=0 step=0.1 placeholder="Any" value="${draft.yieldFloor || ""}" oninput="draft.yieldFloor=Math.max(0,+this.value);${action}"></label>
 <small>Uses median annual rent by area and bedroom count divided by asking price. An override applies to all homes. Excludes vacancy and fees. This is a scenario, not a forecast.</small></section>`;
}
function changeFeature(i,priority){
  const name=features[i][0];
  const selected=new Set(draft.interests||[]), required=new Set(draft.required||[]);
  if(priority==="remove")selected.delete(name);
  else selected.add(name);
  if(priority==="required")required.add(name);else required.delete(name);
  draft.interests=[...selected];
  draft.required=[...required];
  impact();
  $("#refineHelp").textContent="";
}
function refreshPreferenceChoices(){
  const rows=matches(draft);
  $("#proposed").textContent=[draft.building||draft.places?.split("|").join(", ")||"All areas",draft.beds?bedLabel(draft.beds):"",draft.min?"From "+money(draft.min):"",draft.max?"Up to "+money(draft.max):"",draft.size?draft.size+" m² or more":""].filter(Boolean).join(" · ");
  const selected=chosen(draft);
  $("#priorities").innerHTML=selected.map(f=>{
    const i=features.indexOf(f),hard=draft.required?.includes(f[0]);
    const count=rows.filter(r=>finding(r,f)?.weight===3).length;
    return `<div class=prefLine><div><b>${f[0]}</b><small>${count} of ${rows.length} homes</small></div>
      <select aria-label="${f[0]} priority" onchange="changeFeature(${i},this.value)">
      <option value="preferred" ${hard?"":"selected"}>Nice to have</option><option value="required" ${hard?"selected":""}>Must have</option></select>
      <button type=button class=bare aria-label="Remove ${f[0]}" onclick="changeFeature(${i},'remove')">×</button></div>`;
  }).join("");
  const suggestions=discover(draft,mode()).filter(o=>!poolTypes.includes(o.label)||!selected.some(f=>poolTypes.includes(f[0]))).slice(0,4);
  $("#morePreferences").innerHTML=suggestions.length?"<h3>Also in these homes</h3>"+suggestions.map(o=>btn("+ "+o.label+" · "+o.count,"changeFeature("+features.findIndex(f=>f[0]===o.label)+",'preferred')","soft")).join(""):"";
  $("#onlyRow").hidden=!(draft.only||draft.date||draft.k==="Must have open");
}
function preferences(x) {
  draft = { ...x };
  const invest=mode()==="Invest";
  modal("My preferences",
    `<div class=prefBody>
    <div class=prefScope><span id=proposed></span>${btn("Edit filters","setFlow(draft,mode());filterScreen()","bare link")}</div>
    <form onsubmit="event.preventDefault();refinePref()">${searchSpark}<input id=refineText aria-label="Describe a change" placeholder="${invest?"Try highest yield":"Try an open kitchen"}"><button type=submit>Update</button></form>
    <small id=refineHelp role=status aria-live=polite></small>
    <div id=priorities></div><div id=morePreferences></div>
    ${invest?select("sort","Investment priority",["Best match","Highest yield","Highest appreciation","Lowest price","Space per dirham","Newest"]):""}
    <details class=prefOptions ${draft.k!=="Any"||draft.date||draft.vacant||draft.extra||draft.only?"open":""}><summary>${invest?"Kitchen and occupancy":"Move-in and kitchen"}</summary>
    ${invest?"":dateField("impact()")}${select("k","Kitchen",kitchenTypes)}
    ${draft.beds===3||draft.extra?'<label>Also show two-bed homes above (m²)<input type=number min=0 placeholder="Optional" value="'+(draft.extra||"")+'" oninput="draft.extra=+this.value;impact()"></label>':""}
    <label class=row id=onlyRow>Confirmed matches only<input type=checkbox ${draft.only?"checked":""} onchange="draft.only=+this.checked;impact()"></label>
    <label class=row>Exclude tenanted homes<input type=checkbox ${draft.vacant?"checked":""} onchange="draft.vacant=this.checked;impact()"></label></details>
    ${invest?'<details class=prefOptions '+(draft.modelRent||draft.yieldFloor?'open':'')+'><summary>Rent and yield</summary>'+investFields("impact()")+'</details>':""}
    <details class=prefOptions><summary>Questions for the agent</summary><label>Private note<input placeholder="Is the balcony shaded?" value="${esc(draft.note)}" oninput="draft.note=this.value"></label></details></div>
    <button class="primary full" id=applyPref onclick="if($('#refineText').value.trim()) refinePref();if(!$('#refineText').value.trim()&&!$('#applyPref').disabled)apply(draft)"></button>`,"preferences");
  impact();
}
function refinePref() {
  const text = $("#refineText").value.trim();
  if (!text) { $("#refineHelp").textContent="Tell me what you’d like to change.";$("#refineText").focus();return; }
  const previous = flow;
  setFlow(draft, mode());
  const state = readSearch(text);
  flow = previous;
  if (state.question) {
    $("#refineHelp").textContent = state.question;
    return;
  }
  const keys=changedKeys(draft,state.x);
  const open=/open.{0,14}kitchen|kitchen.{0,12}open/i.test(text);
  if(!keys.length && (open || state.known)){
    $("#refineText").value="";
    $("#refineHelp").textContent=open && draft.k==="Prefer open"?"You already prefer open kitchens. This affects ranking, so the count stays the same.":"That’s already in your search.";
    return;
  }
  if (!state.known) {
    $("#refineHelp").textContent =
      "Try a price, size, bedroom count or kitchen layout.";
    return;
  }
  const description=describeChange(draft,state.x);
  preferences(state.x);
  $("#refineHelp").textContent=keys.length===1 && draft.k==="Prefer open" && keys[0]==="k"
    ? "Open kitchens are now preferred. This affects ranking, so the count stays the same."
    : "Updated your preferences to include "+description+".";
}
let mapArea="Dubai Marina";
function marinaMap(list) {
  const areasOnMap=[...new Set(list.map(r=>r.area||"Dubai Marina"))];
  if(!areasOnMap.includes(mapArea))mapArea=areasOnMap[0]||"Dubai Marina";
  list=list.filter(r=>(r.area||"Dubai Marina")===mapArea);
  const file=mapArea==="JVC"?"jvc":mapArea==="Arjan"?"arjan":"marina";
  const tabs=areasOnMap.map(a=>btn(a,"mapArea='"+a+"';render()",a===mapArea?"purple":"")).join("");

  const coords = [
    [86, 28],
    [79, 36],
    [70, 44],
    [59, 51],
    [48, 58],
    [39, 65],
    [29, 69],
  ];
  const groups = coords.map(() => []);
  list.forEach((r, i) => groups[i % groups.length].push(r.id));
  h.pins = groups;
  return `<div class=marinaMap style="background-image:url(${file}.png)">${areasOnMap.length>1?'<div class=mapPlaces>'+tabs+'</div>':""}${groups.map((g, i) => (g.length ? `<button style="left:${coords[i][0]}%;top:${coords[i][1]}%" onclick="showPin(${i})">${g.length === 1 ? mil(get(g[0]).p) : g.length + " units"}</button>` : "")).join("")}
 <small>Illustrative pins · © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a></small></div>`;
}
function showPin(i) {
  modal(
    mapArea,
    h.pins[i]
      .map((id) =>
        btn(get(id).name + " · " + money(get(id).p), `detail('${id}')`, "full"),
      )
      .join(""),
  );
}
function specialAnswer(n) {
  const r = get(contextId);
  let answerText = "";
  const home=r||matches().find(x=>page!=="map"||x.area===mapArea);
  if(/appreciat|price growth|capital growth|year.over.year|yoy/i.test(n)){
    const candidates=r?[r]:matches().filter(x=>page!=="map"||x.area===mapArea);
    const groups=[...new Map(candidates.filter(x=>Number.isFinite(x.market?.yoy)).map(x=>[x.area+x.b,x])).values()].sort((a,b)=>b.market.yoy-a.market.yoy);
    answerText=groups.length ? "DLD median sale price per m², 1 Jan – 19 Dec 2026 vs the same period in 2025. "+groups.map(x=>x.area+" · "+bedLabel(x.b)+" "+growthLabel(x.market)).join(". ")+". These are historical area changes, not a forecast for a specific home." : "No comparable sales for these homes.";
  } else if(/history|historical|median|recent sales/i.test(n)&&home?.market){
    const m=home.market;
    answerText=`${home.area} · ${bedLabel(home.b)}. DLD median sale ${money(m.sale)} (${m.sales} sales, Jan–Dec 2026). Median annual rent ${money(m.rent)} (${m.rentals} contracts, Jun–Dec 2026).`;
  } else if (/yield|return on|rental income/i.test(n)) {
    const custom=Number(n.replaceAll(",","").match(/\b\d{5,6}\b/)?.[0])||q.modelRent;
    const rent=custom||home?.market?.rent;
    answerText=home&&rent ? `${home.name} · ${money(home.p)}. Using ${custom?"assumed annual rent":"median annual rent for "+home.area+" · "+bedLabel(home.b)} of ${money(rent)}, estimated gross yield is ${(rent*100/home.p).toFixed(2)}%. Try “yield at 130000”. Verify actual rent, fees and vacancy.` : "Select a home with comparable rents or enter an annual rent.";
  } else if (
    r &&
    /price per|service charge|fees|tenan|rent|occupan|investment/i.test(n)
  ) {
    answerText = `${money(rate(r))}/m². ${investLine(r)}. ${r.o}. Ask for a lease, service charge statement and recent rent receipts.`;
  } else if (
    r &&
    /view|balcony|parking|beach|metro|pool|school|pet|gym|floor plan/i.test(n)
  ) {
    answerText =
      "I can’t confirm that from the available details for " +
      r.name +
      ". Ask the agent for a recent walkthrough and the floor plan before deciding.";
  } else if (!r && page === "map") {
    const prices = matches().filter(x=>(x.area||"Dubai Marina")===mapArea).map((x) => x.p);
    answerText = /cost|prices?|budget/i.test(n)
      ? prices.length
        ? `Matching asking prices range from ${money(Math.min(...prices))} to ${money(Math.max(...prices))}.`
        : "No matches. Adjust the filters to compare asking prices."
      : mapArea!=="Dubai Marina" ? (mapArea==="JVC"?"JVC has neighbourhood parks and Circle Mall. Check bus connections and peak-hour access to Al Khail Road.":"Arjan is near Dubai Miracle Garden. Check the walk to a bus stop and travel times along Umm Suqeim Street.")+" Pins are illustrative."
      : /metro|tram|commute|transport/i.test(n)
        ? "Check routes to DMCC or Sobha Realty metro stations and Dubai Tram. Confirm walking time from the tower entrance. Pins are illustrative."
        : /beach|walk/i.test(n)
          ? "Marina Walk follows the waterfront. For the beach, check the pedestrian crossing to JBR from each building."
          : "Dubai Marina is a high-rise waterfront neighbourhood with a promenade, tram stops and access to JBR. Compare traffic, evening noise and walkability by tower. Ask about transit or prices.";
  }
  if (!answerText) return false;
  h.thread.push(n, answerText);
  h.draft = "";
  preview = null;
  chat(true);
  return true;
}
