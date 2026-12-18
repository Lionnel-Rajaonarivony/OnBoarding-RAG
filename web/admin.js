"use strict";
/* Admin panel: manages the products and their sources through /api/admin (src/rag/admin.py). */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const TYPE = { pdf: "PDF", flare: "Doc site", web_page: "Web page", youtube_playlist: "YouTube" };
const TYPE_HELP = {
  pdf: "A document from your computer, such as a guide, a brochure or release notes.",
  flare: "A MadCap Flare help site, like those of docs.dataminesoftware.com. All its pages are read.",
  web_page: "One page only. The pages it links to are not read.",
  youtube_playlist: "The captions of every video of the playlist are read.",
};
const KINDS = {
  pdf: [["docs", "Documentation"], ["brochure", "Brochure"], ["release_notes", "Release notes"]],
  web_page: [["web", "Web page"], ["release_notes", "Release notes"]],
};
// job status -> [status of the badge (charter §3.5), word]
const JOB = {
  queued: ["waiting", "Queued"], running: ["progress", "Indexing"], done: ["done", "Indexed"],
  warning: ["waiting", "Incomplete"], failed: ["problem", "Failed"], cancelled: ["none", "Stopped"],
  interrupted: ["problem", "Interrupted"],
};

let products = [];
let timer = null;
let loadToken = 0;

// ----------------------------------------------------------------- helpers
function el(tag, attrs = {}, ...children) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "onclick") n.addEventListener("click", v);
    else if (v === true) n.setAttribute(k, "");
    else if (v !== false && v != null) n.setAttribute(k, v);
  }
  n.append(...children.filter(c => c != null));       // text is added as text, never as HTML
  return n;
}
const icon = name => el("span", { class: `icon i-${name}`, "aria-hidden": "true" });
const iconButton = (name, label, onclick, disabled) =>
  el("button", { type: "button", class: "icon-btn", title: label, onclick, disabled },
    icon(name), el("span", { class: "sr-only" }, label));
const plural = (n, word) => `${n.toLocaleString("en-US")} ${word}${n === 1 ? "" : "s"}`;
const day = iso => new Date(iso).toLocaleDateString("sv-SE");        // yyyy-MM-dd in local time (charter §12.4)
const alertBox = (kind, text) => el("p", { class: `alert alert-${kind}` }, text);
const showPageAlert = (kind, text) => $("#page-alert").replaceChildren(...(text ? [alertBox(kind, text)] : []));

class ApiError extends Error { constructor(message, status) { super(message); this.status = status; } }

async function api(path, { method = "GET", json, file } = {}) {
  const type = file ? "application/pdf" : json === undefined ? null : "application/json";
  let r;
  try {
    r = await fetch(`/api/admin${path}`, {
      method, body: file ?? (json === undefined ? undefined : JSON.stringify(json)),
      headers: type ? { "Content-Type": type } : {},
    });
  } catch {
    throw new ApiError("The server is not reachable. Check that it is running, then try again.", 0);
  }
  if (!r.ok) {
    const d = (await r.json().catch(() => ({}))).detail;
    if (r.status === 401 && path !== "/login") showLogin();
    throw new ApiError(typeof d === "string" ? d
      : `Not done: the server answered ${r.status}. Check the values and try again.`, r.status);
  }
  return r.status === 204 ? null : r.json();
}
const productPath = p => `/products/${encodeURIComponent(p.name)}`;
const sourcePath = (p, s) => `${productPath(p)}/sources/${s.id}`;

// ----------------------------------------------------------------- sign in
async function start() {
  try {
    const s = await api("/session");
    if (s.signed_in) return await load();
    showLogin();
    if (!s.configured) {
      $("#login-form .form-alerts").replaceChildren(alertBox("warning",
        "Admin panel locked: no password is set. Add ADMIN_PASSWORD (at least 8 characters) to the server's .env file, then restart the server."));
      $$("#password, #login-form button").forEach(x => { x.disabled = true; });
    }
  } catch (e) { showPageAlert("danger", e.message); }
}

function showLogin() {
  clearTimeout(timer);
  loadToken++;
  $$("dialog[open]").forEach(d => d.close());
  $("#products").replaceChildren();
  showPageAlert();
  $("#login").hidden = false;
  $("#new-product").hidden = $("#sign-out").hidden = true;
  $("#password").focus();
}

$("#login-form").addEventListener("submit", async e => {
  e.preventDefault();
  const alerts = $(".form-alerts", e.target), button = $("button", e.target);
  button.disabled = true;
  try {
    await api("/login", { method: "POST", json: { password: $("#password").value } });
    alerts.replaceChildren();
    $("#password").value = "";
    await load();
  } catch (err) {
    alerts.replaceChildren(alertBox("danger", err.message));
    $("#password").select();
  } finally { button.disabled = false; }
});
$("#sign-out").addEventListener("click", async () => {
  try { await api("/logout", { method: "POST" }); showLogin(); } catch (e) { showPageAlert("danger", e.message); }
});

// ----------------------------------------------------------------- product list
const isActive = s => !!s.job && (s.job.status === "queued" || s.job.status === "running");

async function load() {
  clearTimeout(timer);
  const token = ++loadToken;
  let list;
  try {
    list = await api("/products");
  } catch (e) {
    if (token === loadToken && e.status !== 401) {
      showPageAlert("danger", e.message);
      timer = setTimeout(load, 10000);
    }
    return;
  }
  if (token !== loadToken) return;
  products = list;
  $("#login").hidden = true;
  $("#new-product").hidden = $("#sign-out").hidden = false;
  render();
  if (products.some(p => p.sources.some(isActive))) timer = setTimeout(load, 2000);
}

function render() {
  // a refresh must not close the details that are open, nor lose the keyboard focus
  const open = new Set($$("#products details[open]").map(d => d.dataset.id));
  const focus = document.activeElement?.dataset?.focus;
  const root = $("#products");
  if (!products.length) {
    root.replaceChildren(el("section", { class: "content-card" }, el("div", { class: "empty-state" }, icon("journal-plus"),
      el("h2", {}, "No products yet"), el("p", {}, "Create a product, then add the documents the assistant will read."))));
    return;
  }
  root.replaceChildren(...products.map(productCard));
  $$("#products details").forEach(d => { d.open = open.has(d.dataset.id); });
  if (focus) $(`[data-focus="${CSS.escape(focus)}"]`)?.focus({ preventScroll: true });
}

function productCard(p) {
  const passages = p.sources.reduce((n, s) => n + s.passages, 0);
  const head = el("div", { class: "card-toolbar product-head" },
    el("h2", {}, p.name),
    el("span", { class: "record-count" }, `${plural(p.sources.length, "source")}, ${plural(passages, "passage")}`),
    p.aliases.length ? el("span", { class: "caption" }, `Also called ${p.aliases.join(", ")}`) : null,
    el("div", { class: "product-actions" },
      p.sources.length > 1 ? el("button", { type: "button", class: "btn btn-light btn-sm",
        disabled: p.sources.every(isActive), onclick: () => updateAll(p) }, "Update all") : null,
      el("button", { type: "button", class: "btn btn-light btn-sm", onclick: () => openSource(p) }, icon("plus-lg"), "Add source"),
      iconButton("pencil-square", `Edit ${p.name}`, () => openProduct(p)),
      iconButton("trash3", `Delete ${p.name}`, () => removeProduct(p), p.sources.some(isActive))));
  if (!p.sources.length) {
    return el("section", { class: "content-card", "aria-label": p.name }, head,
      el("div", { class: "empty-state" }, icon("journal-plus"), el("h3", {}, "No sources yet"),
        el("p", {}, `The assistant cannot answer questions about ${p.name} until you add one.`)));
  }
  const th = (text, cls) => el("th", { scope: "col", class: cls }, text);
  return el("section", { class: "content-card", "aria-label": p.name }, head,
    el("div", { class: "table-wrap" }, el("table", { class: "table" },
      el("thead", {}, el("tr", {}, th("Source"), th("Type"), th("Documents", "num"), th("Passages", "num"), th("Status"),
        th(el("span", { class: "sr-only" }, "Actions")))),
      el("tbody", {}, ...p.sources.map(s => sourceRow(p, s))))));
}

function sourceRow(p, s) {
  const active = isActive(s);
  const where = s.is_file ? s.location.split("/").pop() : s.location.replace(/^https?:\/\/(www\.)?/, "");
  const button = { type: "button", class: "btn btn-light btn-sm", "data-focus": `${p.name}/${s.id}` };
  const update = active
    ? el("button", { ...button, disabled: s.job.stopping,
        onclick: () => act(() => api(`/jobs/${s.job.id}/cancel`, { method: "POST" })) }, s.job.stopping ? "Stopping…" : "Stop")
    : el("button", { ...button,
        title: s.is_file ? "Read the file again and index what changed" : "Download the source again and index what changed",
        onclick: () => act(() => api(`${sourcePath(p, s)}/ingest`, { method: "POST" })) }, "Update");
  return el("tr", {},
    el("td", { class: "cell-title" }, el("strong", {}, s.title || where),
      el("a", { href: s.url, target: "_blank", rel: "noopener", class: "caption" }, where)),
    el("td", {}, el("span", { class: "type-badge" }, TYPE[s.type] || s.type)),
    el("td", { class: "num", "data-label": "Documents" }, s.documents.toLocaleString("en-US")),
    el("td", { class: "num", "data-label": "Passages" }, s.passages.toLocaleString("en-US")),
    el("td", { class: "cell-status" }, ...statusCell(p, s)),
    el("td", {}, el("div", { class: "row-actions" }, update,
      iconButton("eye", `View what is indexed from ${s.title}`, () => openDocs(p, s), !s.documents),
      iconButton("pencil-square", `Edit ${s.title}`, () => openSource(p, s), active),
      iconButton("trash3", `Delete ${s.title}`, () => removeSource(p, s), active))));
}

function statusCell(p, s) {
  const j = s.job;
  const badge = (status, word) => el("span", { class: "status-badge", "data-status": status }, icon("status"), word);
  const caption = text => el("p", { class: "caption" }, text);
  if (!j) return s.documents ? [badge("done", "Indexed"), caption(`Last change: ${day(s.updated_at)}`)] : [badge("none", "Not indexed")];
  const out = [badge(...JOB[j.status])];
  if (j.status === "queued") out.push(caption("Starts when the current indexing is finished."));
  else if (j.status === "running") {
    const g = j.progress;
    if (g && g.total) {
      const bar = el("span");
      bar.style.width = `${Math.round(100 * g.done / g.total)}%`;
      out.push(caption(`Reading ${g.done.toLocaleString("en-US")} of ${g.total.toLocaleString("en-US")}…`),
               el("div", { class: "progress-bar" }, bar));
    } else out.push(caption("Reading the source…"));
  } else {
    out.push(caption(`${day(j.finished_at)} · ${j.message}`));
    if (j.problems.length) {
      out.push(el("details", { "data-id": `${p.name}/${s.id}` }, el("summary", {}, "Show details"),
        el("ul", {}, ...j.problems.map(t => el("li", {}, t)))));
    }
  }
  return out;
}

/** Run a change, say what was done, then show the new state. */
async function act(fn, success) {
  try {
    await fn();
    showPageAlert("success", success);
  } catch (e) {
    if (e.status === 401) return;
    showPageAlert("danger", e.message);
  }
  await load();
}

function updateAll(p) {
  act(async () => {
    for (const s of p.sources.filter(x => !isActive(x))) await api(`${sourcePath(p, s)}/ingest`, { method: "POST" });
  });
}

// ----------------------------------------------------------------- popups
$$("[data-close]").forEach(b => b.addEventListener("click", () => b.closest("dialog").close()));

function confirmDelete(title, text) {
  const d = $("#confirm");
  $("h2", d).textContent = title;
  $(".dialog-body", d).textContent = text;
  d.returnValue = "";
  d.showModal();
  return new Promise(done => d.addEventListener("close", () => done(d.returnValue === "delete"), { once: true }));
}

async function removeSource(p, s) {
  const file = s.location.startsWith("data/uploads/") ? " and its file" : "";
  if (await confirmDelete("Delete source?", `Delete “${s.title}” from ${p.name}? Its ${plural(s.documents, "indexed document")}${file} will be deleted, and the assistant will no longer use them.`)) {
    act(() => api(sourcePath(p, s), { method: "DELETE" }), `Source ${s.title} deleted.`);
  }
}

async function removeProduct(p) {
  const docs = p.sources.reduce((n, s) => n + s.documents, 0);
  if (await confirmDelete("Delete product?", `Delete ${p.name} with its ${plural(p.sources.length, "source")} and ${plural(docs, "indexed document")}? The assistant will no longer answer questions about it.`)) {
    act(() => api(productPath(p), { method: "DELETE" }), `Product ${p.name} deleted.`);
  }
}

/** Open a form popup. `save` sends it and returns what to say; an error keeps the popup open with
    what was typed. */
function openForm(dialog, save) {
  const form = $("form", dialog), alerts = $(".form-alerts", dialog), submit = $("[type=submit]", dialog);
  alerts.replaceChildren();
  form.oninput = () => alerts.replaceChildren();       // the message is about the values sent before
  form.onsubmit = async e => {
    e.preventDefault();
    const label = submit.textContent;
    submit.disabled = true;
    submit.textContent = "Saving…";
    try {
      const said = await save();
      dialog.close();
      showPageAlert("success", said);
      load();
    } catch (err) {
      alerts.replaceChildren(alertBox("danger", err.message));
      alerts.scrollIntoView({ block: "nearest" });
    } finally {
      submit.disabled = false;
      submit.textContent = label;
    }
  };
  dialog.showModal();
}

function openProduct(p) {
  const d = $("#product-dialog"), f = $("form", d).elements;
  $("h2", d).textContent = p ? `Edit ${p.name}` : "New product";
  f.name.value = p ? p.name : "";
  f.name.disabled = !!p;                     // the name is part of every indexed document's key
  f.aliases.value = p ? p.aliases.join(", ") : "";
  openForm(d, async () => {
    const aliases = f.aliases.value.split(",").map(x => x.trim()).filter(Boolean);
    if (p) {
      await api(productPath(p), { method: "PATCH", json: { aliases } });
      return `Product ${p.name} saved.`;
    }
    const name = f.name.value.trim();
    await api("/products", { method: "POST", json: { name, aliases } });
    return `Product ${name} created. Add its first source.`;
  });
}
$("#new-product").addEventListener("click", () => openProduct());

function openSource(p, s) {
  const d = $("#source-dialog"), form = $("form", d), f = form.elements;
  form.reset();
  $(".more", d).open = false;
  $("h2", d).textContent = s ? `Edit ${s.title}` : `Add a source to ${p.name}`;
  $("[type=submit]", d).textContent = s ? "Save" : "Add and index";
  let kindsOf = null;
  const refresh = () => {                    // show the fields of the chosen type
    const type = s ? s.type : f.type.value, settings = type in KINDS;
    const show = {
      add: !s, file: type === "pdf" && (!s || s.is_file), url: !s && type !== "pdf", kind: settings, more: settings,
      "pdf-more": type === "pdf", "web-more": type === "web_page",
    };
    $$("[data-only]", d).forEach(x => { x.hidden = !show[x.dataset.only]; });
    f.url.required = show.url;
    $("#s-type-help").textContent = TYPE_HELP[type];
    $("#s-file-label").textContent = s ? "Replace the file" : "File *";
    $("#s-title-help").textContent = settings ? "Shown to users when an answer cites this source."
      : "A label for this panel. Answers cite the title of each page or video.";
    $(".import-name", d).textContent = f.file.files[0]?.name || (s ? "Choose a new version" : "Choose a PDF file");
    if (settings && kindsOf !== type) f.source_type.replaceChildren(...KINDS[type].map(([v, t]) => el("option", { value: v }, t)));
    kindsOf = type;
  };
  f.type.onchange = refresh;
  f.file.onchange = () => {
    const file = f.file.files[0];
    if (file && !f.title.value) f.title.value = file.name.replace(/\.pdf$/i, "").replace(/_+/g, " ");
    refresh();
  };
  refresh();
  if (s) {
    f.title.value = s.title;
    if (s.type in KINDS) f.source_type.value = s.source_type;
    f.skip_pages.value = s.skip_pages;
    f.columns.checked = s.columns;
    f.selector.value = s.selector;
  }
  openForm(d, async () => {
    const type = s ? s.type : f.type.value, title = f.title.value.trim(), file = f.file.files[0];
    const options = type === "pdf" ? { source_type: f.source_type.value, skip_pages: f.skip_pages.value, columns: f.columns.checked }
      : type === "web_page" ? { source_type: f.source_type.value, selector: f.selector.value } : {};
    const query = extra => new URLSearchParams({ title, ...extra, ...options });
    if (!s && type === "pdf") {
      if (!file) throw new ApiError("Source not added: no file is chosen. Choose a PDF file.");
      await api(`${productPath(p)}/files?${query({ filename: file.name })}`, { method: "POST", file });
    } else if (!s) {
      await api(`${productPath(p)}/sources`, { method: "POST", json: { type, title, url: f.url.value, ...options } });
    } else if (file) {
      await api(`${sourcePath(p, s)}/file?${query()}`, { method: "PUT", file });
    } else {
      await api(sourcePath(p, s), { method: "PATCH", json: { title, ...options } });
    }
    return s ? `Source ${title} saved.` : `Source ${title} added. The assistant uses it as soon as it is indexed.`;
  });
}

// ----------------------------------------------------------------- indexed documents
let docs = null;                             // {p, s, q, page} shown in the popup

function openDocs(p, s) {
  docs = { p, s, q: "", page: 1 };
  $("#docs-title").textContent = s.title;
  $("#docs-search").reset();
  $("#docs-list").replaceChildren();
  $("#docs-dialog").showModal();
  loadDocs();
}

async function loadDocs() {
  const mine = docs, list = $("#docs-list");
  try {
    const r = await api(`${sourcePath(mine.p, mine.s)}/documents?${new URLSearchParams({ q: mine.q, page: mine.page })}`);
    if (mine !== docs) return;
    const pages = Math.max(1, Math.ceil(r.total / r.page_size)), first = (r.page - 1) * r.page_size + 1;
    list.replaceChildren(...(r.documents.length ? r.documents.map(docItem)
      : [el("div", { class: "empty-state" }, el("h3", {}, mine.q ? "No documents match your search." : "No documents yet"))]));
    $("#docs-count").textContent = r.documents.length
      ? `Showing ${first}-${first + r.documents.length - 1} of ${r.total.toLocaleString("en-US")}` : "";
    $("#docs-page").textContent = `Page ${r.page} of ${pages}`;
    $("#docs-prev").disabled = r.page <= 1;
    $("#docs-next").disabled = r.page >= pages;
    $(".docs-body").scrollTop = 0;
  } catch (e) { if (mine === docs) list.replaceChildren(alertBox("danger", e.message)); }
}

/** One indexed document; opening it loads its passages, as the assistant reads them. */
function docItem(x) {
  const body = el("div", { class: "doc-body" });
  const d = el("details", { class: "doc" },
    el("summary", {}, icon("chevron-right"),
      el("span", { class: "doc-name" }, x.title, x.section ? el("span", { class: "caption" }, x.section) : null),
      el("span", { class: "caption nowrap" }, plural(x.passages, "passage"))), body);
  d.addEventListener("toggle", async () => {
    if (!d.open || body.childNodes.length) return;
    body.append(el("a", { href: x.url, target: "_blank", rel: "noopener", class: "caption" }, "Open the original"));
    try {
      const passages = await api(`/passages?${new URLSearchParams({ key: x.key })}`);
      body.append(...passages.map(t => el("div", { class: "passage" }, t)));
    } catch (e) { body.append(alertBox("danger", e.message)); }
  });
  return d;
}

$("#docs-search").addEventListener("submit", e => {
  e.preventDefault();
  docs = { ...docs, q: e.target.elements.q.value.trim(), page: 1 };
  loadDocs();
});
$("#docs-prev").addEventListener("click", () => { docs = { ...docs, page: docs.page - 1 }; loadDocs(); });
$("#docs-next").addEventListener("click", () => { docs = { ...docs, page: docs.page + 1 }; loadDocs(); });

start();
