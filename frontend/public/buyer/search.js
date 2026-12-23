// Search edits a draft. Suggestions, filters and the final CTA use the same criteria.
const areas = {
  "Dubai Marina": ["dubai marina", "marina dubai", "marina"],
  JLT: ["jlt", "jumeirah lake towers", "jumeirah lakes towers"],
  JBR: ["jbr", "jumeirah beach residence"],
  "Dubai Hills Estate": ["dubai hills estate", "dubai hills"],
  "Downtown Dubai": ["downtown dubai", "downtown"],
  "Palm Jumeirah": ["palm jumeirah"],
  "Business Bay": ["business bay"],
  JVC: ["jvc", "jumeirah village circle"],
  Arjan:["arjan"],
  Ajman:["ajman"],
  Dubai: ["dubai"],
};
const numberWords = { one: 1, two: 2, three: 3, four: 4, five: 5 };
const kitchenTypes = ["Any", "Prefer open", "Must have open", "Avoid closed"];
const terms = (x) => (x.places || "").split("|").filter(Boolean);
const locationLabel = (x) =>
  esc(x.building || terms(x).join(", ") || "Dubai");
const norm = (t) =>
  t
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
let flow;
const submittedText = new WeakMap();

function placeIndex(intent) {
  return [
    ...Object.entries(areas),
    ...new Set(inventory(intent).map((r) => r.name)),
  ].map((v) => (Array.isArray(v) ? v : [v, [norm(v)]]));
}
function addPlace(x, name) {
  x.places = [...new Set([...terms(x), name])].join("|");
}
function readSearch(raw) {
  const text = raw.trim();
  const typed = text.match(/\b(buy|rent|invest)(?:ing)?\b/i);
  const intent = typed
    ? modes.find((m) => m.toLowerCase() === typed[1].toLowerCase())
    : flow.intent;
  const base = { ...flow.base };
  if ((intent === "Rent") !== (flow.intent === "Rent")) base.min = base.max = 0;
  let rest = " " + norm(text).replace(/\bmarina views?\b/g,"") + " ";
  const index = placeIndex(intent);
  // Longest matches win so "Dubai Marina" cannot also add the whole city.
  const tokens = index
    .flatMap(([name, aliases]) => aliases.map((a) => [name, a]))
    .sort((a, b) => b[1].length - a[1].length);
  for (const [name, a] of tokens) {
    if (a && rest.includes(" " + a + " ")) {
      addPlace(base, name);
      rest = rest.replaceAll(" " + a + " ", " ");
    }
  }
  const type = text
    .match(/\b(apartment|flat|villa|townhouse|studio)s?\b/i)?.[1]
    .toLowerCase();
  if (type)
    base.property =
      type === "flat" || type==="studio" ? "Apartment" : type[0].toUpperCase() + type.slice(1);
  const parsed = interpret(text, base, null, intent);
  const x = parsed.x || { ...base };
  const hasArea =
    base.places !== flow.base.places ||
    terms(base).some((n) => norm(n) === norm(text));
  const bedrooms = text.match(
    /\b(studio|one|two|three|four|five|[1-9])[- ]*(?:bed(?:room)?s?|br)\b/i,
  );
  if (bedrooms && !x.extra) {
    const word = bedrooms[1].toLowerCase();
    x.beds = numberWords[word] || Number(word) || 0;
  }
  if (/\b(?:2|two)\s*(?:or|and|[-–])\s*(?:3|three)\s*(?:bed|br)/i.test(text)) {
    x.beds = "2–3";
    x.extra = 0;
  }
  const preferenceReply = lifestyle(text,base,x,"",intent);
  const preference = !!preferenceReply;
  const known = parsed.hasPrice || !!preferenceReply ||
    parsed.pending ||
    hasArea ||
    typed ||
    type ||
    preference ||
    bedrooms ||
    JSON.stringify(x) !== JSON.stringify(flow.base);
  const needle = norm(text)
    .split(/\s+(?:in|around|within)\s+/)
    .pop();
  const suggestions = needle
    ? index.filter(
        ([name, aliases]) =>
          !terms(flow.base).includes(name) &&
          aliases.some(
            (a) =>
              a.includes(needle) ||
              a.split(" ").some((w) => w.startsWith(needle)),
          ),
      )
    : [];
  const unfinished = !hasArea && suggestions.length && needle !== norm(text);
  return {
    x,
    intent,
    preferenceReply,
    known: known && !unfinished,
    suggestions,
    question: parsed.pending ? parsed.question : "",
  };
}
function countHomes(x, intent) {
  const hidden =
    intent === mode()
      ? h.hidden
      : (intent === "Buy" ? s.mine : s[intent])?.hidden || {};
  return inventory(intent).filter((r) => !reason(r, x, hidden)).length;
}
function totalLabel(x, intent) {
  const n = countHomes(x, intent);
  return (
    n.toLocaleString("en-US") + " " + (n === 1 ? "property" : "properties")
  );
}
function coverage(x) {
  const unsupported = terms(x).filter(
    (a) => areas[a] && !["Dubai Marina", "Dubai","JVC","Arjan"].includes(a),
  );
  return unsupported.length
    ? '<p class="scope">This preview covers Dubai Marina, JVC and Arjan. No inventory for ' +
        esc(unsupported.join(", ")) +
        ".</p>"
    : "";
}
function setFlow(x, intent) {
  flow = { base: { ...fresh, ...x }, intent };
  if (flow.base.building) {
    addPlace(flow.base, flow.base.building);
    flow.base.building = "";
  }
}
function openQuery() {
  contextId = null;
  setFlow(q, mode());
  searchScreen();
}
function openFilters() {
  setFlow(q, mode());
  filterScreen();
}
function showFlow(html) {
  d.className = "find flow";
  d.innerHTML = html;
  if (!d.open) d.showModal();
  d.scrollTop = 0;
  resizeSearch();
}
function searchScreen() {
  showFlow(`<h2>Search</h2><div class="entry"><form onclick="if(!event.target.closest('button,input'))focusRequest()" onsubmit="event.preventDefault();advanceSearch()">
    ${searchSpark}<input id="phrase" autofocus autocomplete="off" enterkeyhint="search" aria-label="Search homes" oninput="refreshSearch()">
    <button type="button" class="erase" aria-label="Clear text" onclick="clearText()">×</button></form>
    <button class="dismiss" aria-label="Close search" onclick="d.close()">×</button></div>
    <div class="segments">${modes.map((m) => btn(m, `switchDraft('${m}')`)).join("")}</div>
    <div id="suggestions"></div><div class="flowActions"><button id="optionalFilters" hidden onclick="reviewFilters()">Filters</button><button id="nextStep" onclick="advanceSearch()" aria-live="polite"></button></div>`);
  refreshSearch();
  $("#phrase").focus({ preventScroll: true });
}
function clearText() {
  $("#phrase").value = "";
  refreshSearch();
  $("#phrase").focus({ preventScroll: true });
}
function switchDraft(intent) {
  if (intent === "Rent") return showSaleNotice();
  if (intent !== flow.intent) {
    if ((intent === "Rent") !== (flow.intent === "Rent"))
      flow.base.min = flow.base.max = 0;
    flow.intent = intent;
  }
  $("#phrase").value = $("#phrase").value.replace(
    /\b(buy|rent|invest)(?:ing)?\b/gi,
    intent,
  );
  refreshSearch();
}
function tags(x, editing) {
  const chips = terms(x).map((name, i) =>
    btn(esc(name) + " ×", `removeTerm('places',${i})`, "areaTag"),
  );
  if (editing || chips.length)
    chips.push(btn("＋ Add area", "addArea()", "addTag"));
  const needs = [];
  for (const [k, v] of Object.entries({
    property: x.property,
    completion: x.completion,
    category: x.category,
    vacant:x.vacant&&"Exclude tenanted",
    yieldFloor:x.yieldFloor&&x.yieldFloor+"% gross · "+rentLabel(x),
    k:
      x.k === "Any"
        ? ""
        : x.k === "Prefer open"
          ? "Open kitchen preferred"
          : x.k + " kitchen",
    beds:
      x.beds &&
      (x.extra ? "3 beds or 2 over " + x.extra + " m²" : bedLabel(x.beds)),
    min: x.min && "From " + money(x.min),
    max: x.max && "Up to " + money(x.max),
    size: x.size && x.size + " m² minimum",
    date: x.date && "Move by " + x.date,
    sort: x.sort!=="Best match" && "Sort · "+x.sort,
  }))
    if (v) needs.push(btn(esc(v) + " ×", `removeTerm('${k}')`, "needTag"));
  return (
    (chips.length ? '<div class="tokens">' + chips.join("") + "</div>" : "") +
    (needs.length ? '<div class="tokens">' + needs.join("") + "</div>" : "") + preferenceControls(x,editing)
  );
}
function removeTerm(k, i) {
  const editing = !!$("#flowCount");
  const x = editing ? draft : flow.preview.x;
  if (k === "places")
    x.places = terms(x)
      .filter((_, j) => j !== i)
      .join("|");
  else {
    x[k] = fresh[k];
    if (k === "beds") x.extra = 0;
  }
  if (editing) {
    flow.base = x;
    filterScreen();
  } else {
    setFlow(x, flow.preview.intent);
    clearText();
  }
}
function addArea() {
  if ($("#flowCount")) {
    setFlow(draft, flow.intent);
    searchScreen();
  } else {
    setFlow(flow.preview.x, flow.preview.intent);
    clearText();
  }
}
function pickPlace(name) {
  const { x, intent } = flow.preview;
  addPlace(x, name);
  setFlow(x, intent);
  clearText();
}
function fillRequest(t) {
  setFlow(flow.preview.x, flow.preview.intent);
  $("#phrase").value = t;
  refreshSearch();
  $("#phrase").focus({ preventScroll: true });
}
function focusRequest() {
  const input = $("#phrase");
  input.focus({ preventScroll: true });
  input.setSelectionRange(input.value.length, input.value.length);
  input.scrollLeft = input.scrollWidth;
}

function promptOptions(text,x,intent){
  return discover(x,intent).slice(0,6);
}
function appendPrompt(index){
  const name=flow.options[index].label;
  flow.base.interests=[...new Set([...(flow.base.interests||[]),name])];
  flow.base.required=[...new Set([...(flow.base.required||[]),name])];
  refreshSearch();
}
function reviewFilters() {
  setFlow(flow.preview.x, flow.preview.intent);
  flow.source=$("#phrase")?.value.trim();
  filterScreen();
}

function hasRequirements(x) {
  return Object.keys(fresh).some((k) => k !== "places" && (["required","interests"].includes(k)?x[k]?.length:x[k] !== fresh[k]));
}
function refreshSearch() {
  const input = $("#phrase"),
    text = input.value.trim();
  const state = (flow.preview = readSearch(text));
  $("#suggestions").scrollTop = 0;
  const { x, intent, suggestions, known } = state;
  const located = !!x.places;
  const needs = hasRequirements(x);
  const missing = !located && needs;
  flow.options = promptOptions(text, x, intent);
  const completing = flow.options.some((o) => o.overlap);
  const unmatched = text && !known && !suggestions.length && !completing;
  const incomplete = completing && !known;
  const partial = text && !known && suggestions.length && !completing;
  input.placeholder = located
    ? "Add an area or tell us more"
    : missing
      ? "Search area or community"
      : "Search an area or describe a home";
  $(".erase").hidden = !text;
  d.querySelectorAll(".segments button").forEach((b) =>
    b.setAttribute("aria-pressed", b.textContent === intent),
  );
  if (intent === "Rent") {
    $("#suggestions").innerHTML = saleNotice;
    $("#optionalFilters").hidden = true;
    $("#nextStep").disabled = false;
    $("#nextStep").textContent = "Go to Buy";
    return;
  }
  const placeRows = suggestions
    .map(([name]) =>
      btn(
        `<span>${esc(name)}<small>${name === "JLT" ? "Jumeirah Lake Towers · Dubai" : name==="Ajman"?"Ajman":areas[name] ? "Dubai" : inventory(flow.intent).find(r=>r.name===name)?.area||"Dubai Marina"}</small></span><b>＋</b>`,
        `pickPlace(${JSON.stringify(name)})`,
        "placeRow",
      ),
    )
    .join("");
  const near = btn("➤　Properties near me", "nearby()", "placeRow");
  const hint = (title, body) =>
    `<div class="idea promptCard"><button type="button" class="focusPrompt" onclick="focusRequest()">${searchSpark}${title}</button>${body}</div>`;
  let body = tags(x, false) + coverage(x);
  if (unmatched)
    body = `<div class="idea">I couldn’t apply “${esc(text)}”.<small>Try “under AED 1.8M” or “2 beds in Dubai Marina”, or review your filters below.</small></div>` + body;
  else if (
    partial ||
    (suggestions.length && terms(x).includes("Dubai") && norm(text) === "dubai")
  )
    body += "<h3>Locations</h3>" + placeRows;
  else {
    const suggestionsHtml = flow.options.length
      ? '<div class="tokens">' +
        flow.options
          .map((o, i) => btn(o.label+(o.count?" · "+o.count:""), "appendPrompt(" + i + ")", "needTag"))
          .join("") +
        "</div>"
      : "";
    if (!text && !needs) {
      const examples = [
        "I’d love a bright 2 bedroom apartment",
        "Show me spacious homes under AED 2M",
        located ? "I’d like a balcony and natural light" : "Find me a home in Dubai Marina with a balcony"
      ];
      body+=hint("What would feel like home?",'<small>Describe it in your own words, or tap an example to edit it.</small><div class="trySearch">'+examples.map(t=>btn(esc(t),"fillRequest("+JSON.stringify(t)+")","exampleQuery")).join("")+"</div>");
    }
    if (suggestionsHtml) body+=hint("What else matters to you?",'<small>Choose a feature to see only homes that mention it.</small>'+suggestionsHtml);
    if(!located) body+='<h3>Explore by area</h3><div class="tokens">'+["JVC","Arjan","Dubai Marina"].map(name=>btn(esc(name)+" +","pickPlace("+JSON.stringify(name)+")","areaTag")).join("")+"</div>"+near;
  }
  if (state.question) body += hint(state.question, "");
  if (state.preferenceReply && /No listing|unavailable|No homes/.test(state.preferenceReply)) {
    body = '<div class="idea">'+esc(state.preferenceReply)+'</div>'+body;

  }
  if (text && !known && !/budget|price|limit|max|aed|under|below/i.test(text) && !state.preferenceReply && !partial && intent !== "Rent") {
    body = '<div class="idea"><button type="button" class="soft" onclick="suggestRanking(this)">Ask AI to rank results</button><small aria-live="polite">Try “more space for my money”</small></div>' + body;
  }
  $("#suggestions").innerHTML = body;
  const action = $("#nextStep");
  action.disabled = !!(partial || incomplete);
  $("#optionalFilters").hidden = false;
  action.textContent = partial ? "Select an area" : unmatched ? "Review filters" : "Show "+totalLabel(x,intent);
}
function advanceSearch() {
  if ($("#nextStep").disabled) return;
  if ($("#phrase").value.trim() && !flow.preview.known && !flow.preview.suggestions.length) {
    setFlow(flow.preview.x,flow.preview.intent);
    return filterScreen();
  }
  const {x,intent}=flow.preview;
  if(intent==="Rent")return chooseMode("Buy");
  if(x.max && x.min>x.max)return reviewFilters();
  setFlow(x,intent);
  draft=x;
  finishSearch();
}
function nearby() {
  const box = $("#suggestions");
  if (!navigator.geolocation)
    return box.insertAdjacentHTML(
      "afterbegin",
      "<p>Location unavailable. Choose an area instead.</p>",
    );
  const inform = (msg) =>
    box.insertAdjacentHTML("afterbegin", '<p class="scope">' + msg + "</p>");
  navigator.geolocation.getCurrentPosition(
    ({ coords }) => {
      if (!box.isConnected) return;
      if (
        Math.hypot(
          (coords.latitude - 25.08) * 111,
          (coords.longitude - 55.14) * 101,
        ) < 4
      )
        pickPlace("Dubai Marina");
      else inform("No nearby areas in this preview. Try Dubai Marina.");
    },
    () => inform("Location unavailable. Enter an area or community instead."),
    { timeout: 7000 },
  );
}
function filterScreen() {
  document.activeElement?.blur();
  draft = { ...flow.base };
  const moneyInput = (key, label) =>
    `<label>${label}<input type="number" inputmode="numeric" min="0" placeholder="Any" value="${draft[key] || ""}" oninput="draft.${key}=Number(this.value);updateCount()"></label>`;
  showFlow(`<div class="filterTitle"><button aria-label="Back to search" onclick="addArea()">${icon("back")}</button><h2>Filters</h2><button aria-label="Close filters" onclick="d.close()">×</button></div>
  <div id="suggestions" class="fields">
   <div id="activeTerms"></div>${coverage(draft)}
   ${btn(searchSpark + "What matters to you?　＋", "addArea()", "idea refine")}
   <h3>${flow.intent === "Rent" ? "Annual rent" : "Price"} · AED</h3>
   <div class="pair">${moneyInput("min", "Minimum")}${moneyInput("max", "Maximum")}</div>
   <h3>Bedrooms</h3><div id="bedOptions">${bedroomOptions()}</div>
   <h3>Completion status</h3>
   <div class="tokens types" id="completionOptions"></div>
   <h3>Category</h3>
   <div class="tokens" id="categoryOptions"></div>
   <h3>Property type</h3>
   <div class="tokens types">${["Apartment", "Villa", "Townhouse"].map((t) => btn(t, "setType('" + t + "')")).join("")}</div>
   <details><summary>More filters<small>Size, kitchen, move-in date and more</small></summary>
    ${moneyInput("size", "Minimum area (m²)")}
    ${select("k", "Kitchen", kitchenTypes)}
    ${flow.intent==="Invest"?investFields("updateCount()"):dateField("updateCount()")}
    <label>Exclude tenanted homes<input type=checkbox ${draft.vacant?"checked":""} onchange="draft.vacant=this.checked;updateCount()"></label>
    <label>Also include two beds above (m²)<input type="number" min="0" value="${draft.extra || ""}" oninput="draft.extra=+this.value;if(draft.extra)draft.beds=3;updateCount()"></label>
    ${select("sort", "Sort by", ["Best match", "Newest", "Lowest price", "Highest price", "Largest area", ...(flow.intent==="Invest"?["Highest yield","Highest appreciation"]:[]), "Space per dirham"])}
    <label>Questions for the agent<input value="${esc(draft.note)}" oninput="draft.note=this.value;updateCount()"></label>
   </details>
   <p class="scope">Preview inventory · Ready apartments in Dubai${flow.intent === "Rent" ? " · Sample rentals" : ""}</p>
  </div>
  <div id="rangeError" role="alert"></div>
  <div class="flowActions">${btn("Reset", "flow.base=fresh;filterScreen()")}<button id="flowCount" aria-live="polite" onclick="finishSearch()"></button></div>`);
  updateCount();
}
function setType(t) {
  draft.property = draft.property === t ? "" : t;
  updateCount();
}
function updateCount() {
  $("#activeTerms").innerHTML = tags(draft, true);
  $("#bedOptions").innerHTML = bedroomOptions();
  $("#categoryOptions").innerHTML = ["", "Commercial"].map(value =>
    `<button aria-pressed="${(draft.category || "") === value}" onclick="draft.category='${value}';updateCount()">${value || "Residential"}</button>`
  ).join("");
  $("#completionOptions").innerHTML = statuses.map(value =>
    `<button aria-pressed="${(draft.completion || "") === value}" onclick="draft.completion='${value}';updateCount()">${value || "Any"} · ${countHomes({...draft,completion:value},flow.intent)}</button>`
  ).join("");
  d.querySelectorAll(".types:not(#completionOptions) button").forEach((b) =>
    b.setAttribute("aria-pressed", b.textContent === draft.property),
  );
  const invalid =
    (draft.max && draft.min > draft.max) ||
    [draft.min, draft.max, draft.size, draft.extra].some((v) => v < 0);
  $("#rangeError").textContent = invalid
    ? "Check the price range and minimum values."
    : "";
  $("#flowCount").disabled = !!invalid;
  $("#flowCount").textContent =
    "Show " + (invalid ? "0 properties" : totalLabel(draft, flow.intent));
}
function finishSearch() {
  if (flow.intent === "Rent") return showSaleNotice();
  const search = { ...draft };
  const source = $("#phrase")?.value.trim() || flow.source;
  if(source) submittedText.set(search, source);
  if (flow.intent !== mode()) chooseMode(flow.intent);
  apply(search);
}

async function suggestRanking(button) {
  const state = flow.preview;
  const status = button.nextElementSibling;
  const message = $("#phrase").value.trim();
  button.disabled = true;
  status.textContent = "Checking with OpenAI…";
  try {
    const response = await fetch("/api/clarify", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message,intent:state.intent}), signal:AbortSignal.timeout(9500)
    });
    const data = await response.json();
    if (!button.isConnected || flow.preview !== state) return;
    if (data.preference && !state.question) {
      const refined = {...state.x};
      status.textContent = lifestyle(message,flow.base,refined,data.preference,state.intent);
      button.textContent = "Review preferences";
      button.onclick = () => {
        if (flow.preview !== state) return;
        setFlow(refined,state.intent);
        filterScreen();
      };
    } else if (["Lowest price","Space per dirham","Newest"].includes(data.sort) && !state.question) {
      const ranked = {...state.x,sort:data.sort};
      status.textContent = "AI suggestion · Only the sort order changes. Review your filters before applying.";
      button.textContent = "Review · " + data.sort;
      button.onclick = () => {
        if (flow.preview !== state) return;
        setFlow(ranked,state.intent);
        draft = ranked;
        filterScreen();
      };
    } else {
      status.textContent = state.question || ({
        filtered:"AI found no supported ranking. Try price, value or newest.",
        limit:"AI request limit reached. Try again in a minute.",
        input:"Check the length and remove contact details."
      })[data.reason] || "AI unavailable. Your regular search still works.";
    }
  } catch {
    status.textContent = "AI unavailable. Your regular search still works.";
  } finally { button.disabled = false; }
}


function preferenceControls(x,editing){
  const rows=eligibleHomes(x,editing?flow.intent:flow.preview.intent);
  return chosen(x).map(f=>{
    const name=f[0], i=features.indexOf(f), hard=x.required?.includes(name);
    const count=rows.filter(r=>finding(r,f)?.weight===3).length;
    const label=hard?"Required":count+" of "+rows.length+" mention this";
    return '<div class="prefLine"><div><b>'+name+'</b><small>'+label+'</small></div>'+
      (count||hard?btn(hard?"Prefer":"Require","changePriority("+i+",false,"+editing+")","needTag"):"")+
      '<button type="button" aria-label="Remove '+name+'" onclick="changePriority('+i+',true,'+editing+')">×</button></div>';
  }).join("")+orderNote(x);
}
function orderNote(x){
  const soft=chosen(x).some(f=>!x.required?.includes(f[0]));
  if(!soft)return "";
  const bySize=x.sort==="Largest area";
  return '<small class="priorityNote">'+(bySize||x.sort==="Best match"?
    "I’ll show the closest matches first"+(bySize?", starting with larger homes":"")+". Tap Require to hide homes that don’t mention a feature.":
    "Sorted by "+esc(x.sort)+". Select Best match to prioritise preferences.")+'</small>';
}
function changePriority(i,remove,editing){
  const name=features[i][0],x=editing?draft:flow.preview.x;
  const strict=new Set(x.required||[]);
  if(remove||strict.has(name))strict.delete(name);else strict.add(name);
  x.required=[...strict];
  if(remove)x.interests=x.interests.filter(n=>n!==name);
  if(editing){setFlow(x,flow.intent);filterScreen();return;}
  if(remove){setFlow(x,flow.preview.intent);clearText();return;}
  flow.base.required=x.required;
  refreshSearch();
}
function searchReceipt(x,rows){
  const prefs=chosen(x), query=submittedText.get(x), n=rows.length;
  if(!query && !prefs.length && x.sort!=="Largest area")return "";
  const required=prefs.filter(f=>x.required?.includes(f[0]));
  const soft=prefs.filter(f=>!required.includes(f));
  const names=fs=>new Intl.ListFormat("en").format(fs.map(f=>featureName(f[0])));
  const lines=[];
  if(!n)lines.push("No homes match yet. Try making one of your requirements optional.");
  else {
    if(required.length) lines.push((n===1?"This home mentions":"All "+n+" listings mention")+" "+names(required)+".");
    if(soft.length){
      const count=rows.filter(r=>soft.every(f=>finding(r,f)?.weight===3)).length;
      const first=soft.length===1 && ["Best match","Largest area"].includes(x.sort) && !rows.some(r=>uncertain(r,x));
      if(count)lines.push(first&&count<n?"I’ve put the "+count+(count===1?" home":" homes")+" with "+names(soft)+" first.":(count===1?"One home mentions":count+" homes mention")+" "+names(soft)+".");
      else lines.push("I couldn’t confirm "+names(soft)+(soft.length>1?" together":"")+" in these homes.");
    }
    if(x.sort==="Largest area")lines.push(soft.length?"Larger homes come first among similar matches.":"I’ve put the largest homes first.");
    if(!lines.length)lines.push("I found "+n+(n===1?" home":" homes")+" for your search.");
  }
  return btn(searchSpark+'<span>'+esc(lines.join(" "))+'</span>'+icon("down"),"preferences(q)","searchReceipt aiSummary");
}
