// 検索ページ(dist/search/index.html)の絞り込み。search-index.json を読み、ブラウザだけで絞り込む。
// 条件は URL のクエリ(?pattern=...&cloud=...)にも反映するので、条件付きのリンクを作れる。
const FIELDS = ["era", "cloud", "genre", "pattern", "component", "product"];
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const res = await fetch("../search-index.json");
const data = await res.json();
const tax = data.taxonomy;
const snaps = data.snapshots;
const eraOf = (s) => data.eras.filter((e) => e.from <= parseInt(s.as_of, 10) && parseInt(s.as_of, 10) <= e.to).map((e) => e.id);
const valuesOf = {
  era: eraOf,
  cloud: (s) => s.cloud_providers,
  genre: (s) => s.genres,
  pattern: (s) => s.patterns,
  component: (s) => s.components,
  product: (s) => s.products,
};
const labelOf = {
  era: (id) => data.eras.find((e) => e.id === id)?.name ?? id,
  cloud: (id) => tax.clouds[id] ?? id,
  genre: (id) => tax.genres[id]?.name ?? id,
  pattern: (id) => tax.patterns[id]?.name ?? id,
  component: (id) => tax.components[id]?.name ?? id,
  product: (id) => tax.products[id]?.name ?? id,
};

function count(field) {
  const c = {};
  for (const s of snaps) for (const v of valuesOf[field](s)) c[v] = (c[v] ?? 0) + 1;
  return c;
}

function option(field, id, n) {
  return `<option value="${esc(id)}">${esc(labelOf[field](id))}(${n})</option>`;
}

// 選択肢: 収録データに出てくるものだけ、件数つきで出す
function fillSelects() {
  const simple = { era: data.eras.map((e) => e.id), cloud: Object.keys(tax.clouds), genre: Object.keys(tax.genres), pattern: Object.keys(tax.patterns) };
  for (const [field, ids] of Object.entries(simple)) {
    const c = count(field);
    $(field).insertAdjacentHTML("beforeend", ids.filter((id) => c[id]).map((id) => option(field, id, c[id])).join(""));
  }
  const cc = count("component");
  const byGroup = {};
  for (const [id, comp] of Object.entries(tax.components)) if (cc[id]) (byGroup[comp.group] ??= []).push(id);
  $("component").insertAdjacentHTML(
    "beforeend",
    Object.entries(tax.component_groups)
      .filter(([g]) => byGroup[g])
      .map(([g, name]) => `<optgroup label="${esc(name)}">${byGroup[g].map((id) => option("component", id, cc[id])).join("")}</optgroup>`)
      .join(""),
  );
  const pc = count("product");
  const byProv = {};
  for (const [id, p] of Object.entries(tax.products)) if (pc[id]) (byProv[p.provider] ??= []).push(id);
  $("product").insertAdjacentHTML(
    "beforeend",
    Object.entries(tax.providers)
      .filter(([p]) => byProv[p])
      .map(([p, name]) => {
        const ids = byProv[p].sort((a, b) => labelOf.product(a).localeCompare(labelOf.product(b)));
        return `<optgroup label="${esc(name)}">${ids.map((id) => option("product", id, pc[id])).join("")}</optgroup>`;
      })
      .join(""),
  );
}

function current() {
  const c = { q: $("q").value.trim().toLowerCase() };
  for (const f of FIELDS) c[f] = $(f).value;
  return c;
}

function matches(s, c) {
  for (const f of FIELDS) if (c[f] && !valuesOf[f](s).includes(c[f])) return false;
  if (c.q) {
    const text = [s.service_name, s.title, s.as_of, ...s.products.map(labelOf.product), ...s.patterns.map(labelOf.pattern)]
      .join(" ")
      .toLowerCase();
    if (!text.includes(c.q)) return false;
  }
  return true;
}

function tags(field, ids, cls) {
  return ids.map((id) => `<button type="button" class="tag ${cls}" data-field="${field}" data-id="${esc(id)}">${esc(labelOf[field](id))}</button>`).join("");
}

function render() {
  const c = current();
  const hit = snaps.filter((s) => matches(s, c));
  const params = new URLSearchParams();
  if (c.q) params.set("q", $("q").value.trim());
  for (const f of FIELDS) if (c[f]) params.set(f, c[f]);
  const qs = params.toString();
  history.replaceState(null, "", qs ? `?${qs}` : location.pathname);

  const p = c.pattern && tax.patterns[c.pattern];
  $("pattern-note").innerHTML = p
    ? `<strong>${esc(p.name)}</strong>: ${esc(p.summary)} ${esc(p.description)}<br><span class="meta">見分け方: ${esc(p.signs)}</span>`
    : "";
  $("pattern-note").hidden = !p;

  const services = new Set(hit.map((s) => s.service)).size;
  $("count").textContent = `${hit.length} 件(${services} サービス) / 全 ${snaps.length} 件`;
  $("results").innerHTML = hit
    .map(
      (s) => `<li class="hit">
  <a href="../${esc(s.url)}"><strong>${esc(s.service_name)}</strong> <span class="year">${esc(s.as_of)}</span> ${esc(s.title)}</a>
  <div class="tags">${tags("cloud", s.cloud_providers, "cloud")}${tags("pattern", s.patterns, "pattern")}${tags("genre", s.genres.filter((g) => tax.genres[g]?.parent), "genre")}</div>
  <details><summary>使っている製品(${s.products.length})</summary><div class="tags">${tags("product", s.products, "product")}</div></details>
</li>`,
    )
    .join("");
}

fillSelects();
const params = new URLSearchParams(location.search);
$("q").value = params.get("q") ?? "";
for (const f of FIELDS) if (params.get(f)) $(f).value = params.get(f);
for (const f of FIELDS) $(f).addEventListener("change", render);
$("q").addEventListener("input", render);
$("reset").addEventListener("click", () => {
  $("q").value = "";
  for (const f of FIELDS) $(f).value = "";
  render();
});
// 結果のタグを押すと、その条件で絞り込む
$("results").addEventListener("click", (ev) => {
  const b = ev.target.closest("button.tag");
  if (!b) return;
  $(b.dataset.field).value = b.dataset.id;
  render();
  window.scrollTo({ top: 0, behavior: "smooth" });
});
render();
