"use strict";
/* Datamine Learning Assistant: talks to the API in src/rag/api.py.
   POST /api/ask/stream returns Server-Sent Events: status, retrieval, token, done, error. */

const $ = (sel, root = document) => root.querySelector(sel);
const els = {
  thread: $("#thread"), welcome: $("#welcome"), starters: $("#starters"),
  form: $("#composer"), question: $("#question"), send: $("#send"), stop: $("#stop"),
  product: $("#product"), debug: $("#debug"), newChat: $("#new-chat"), health: $("#health"),
};

const HISTORY_TURNS = 4;                     // earlier turns sent for follow-up questions
const HISTORY_ANSWER_CHARS = 2000;           // of each earlier answer (long answers would exceed the API limit)
const STARTERS = {
  CCLAS: [
    "I'm new to CCLAS. Where should I start learning?",
    "What is CCLAS EL and what does it do?",
    "How do I register samples by sample type?",
    "What is the CCLAS Historical Database (CHD) used for?",
    "Are there training videos I can watch?",
    "What is new in CCLAS EL 3.0.6?",
  ],
  Centric: [
    "What is Centric and who uses it?",
    "What are the key features of Centric Mobile?",
    "What is new in Centric 2.22?",
    "How do I upgrade Centric to 2.22?",
    "Which systems can Centric integrate with?",
    "How does Datamine support production reconciliation?",
  ],
  Fusion: [
    "What is Fusion and what is Fusion Administrator?",
    "What are the system requirements for Fusion XI?",
    "How do I install Fusion XI?",
    "How do I create a user in Fusion?",
    "How do I create sample standards for QAQC?",
    "What is new in Fusion XI Service Pack 2.0?",
  ],
  Reconcilor: [
    "What is Reconcilor?",
    "What are reconciliation metrics and comparison values?",
    "How do I import data into Reconcilor?",
    "How do I create a stockpile in Reconcilor?",
    "What dashboards are available in Reconcilor?",
    "What is new in the latest Reconcilor release?",
  ],
  all: [
    "What is the difference between CCLAS and Fusion?",
    "Can CCLAS send assay results to Fusion?",
    "Compare QAQC in CCLAS and Fusion",
    "How do Centric and Fusion handle user management?",
    "Which Datamine products manage laboratory samples?",
    "What is Centric used for compared with CCLAS?",
  ],
  default: ["What is this product used for?", "Where can I get help or training?"],
};
const ALL = "all";                 // product value meaning "every product"
const productLabel = p => (p === ALL ? "all Datamine products" : p);
const listProducts = ps => (ps.length < 2 ? ps.join("") : `${ps.slice(0, -1).join(", ")} and ${ps[ps.length - 1]}`);
// stage -> [status of the badge (charter §3.5), badge word, explanation]
const STAGES = {
  queued: ["waiting", "Queued", "The assistant is answering another question. Yours starts next."],
  planning: ["progress", "In progress", "Understanding the question and searching the material…"],
  checking: ["progress", "In progress", "Checking the material…"],
  generating: ["progress", "In progress", "Writing the answer…"],
};
const TYPE_LABEL = { docs: "Docs", video: "Video", brochure: "Brochure", release_notes: "Release notes", web: "Web page" };
const CARET = "\uE000";            // private-use character: never in real text

let history = [];                            // [{question, answer}]
let controller = null;                       // AbortController of the running request

// ------------------------------------------------------------------ storage
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
};

// ----------------------------------------------------------------- helpers
function escapeHtml(s) {
  return s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/** Minimal, safe markdown: input is escaped first, then a few patterns are formatted. */
function renderMarkdown(text, nHits) {
  const inline = s => escapeHtml(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\[(\d+)\]/g, (m, n) => (+n >= 1 && +n <= nHits)
      ? `<button type="button" class="cite" data-n="${n}" title="Show source ${n}">${n}</button>` : m);
  const out = [];
  let list = null;                           // {tag, items}
  const flush = () => { if (list) { out.push(`<${list.tag}>${list.items.join("")}</${list.tag}>`); list = null; } };
  let para = [];
  const flushPara = () => { if (para.length) { out.push(`<p>${para.map(inline).join("<br>")}</p>`); para = []; } };
  for (const raw of text.split("\n")) {
    const line = raw.trimEnd();
    const bullet = line.match(/^\s*[*\-•]\s+(.*)$/);
    const numbered = line.match(/^\s*\d+[.)]\s+(.*)$/);
    const heading = line.match(/^\s*#{1,4}\s+(.*)$/);
    if (bullet || numbered) {
      flushPara();
      const tag = bullet ? "ul" : "ol";
      if (!list || list.tag !== tag) { flush(); list = { tag, items: [] }; }
      list.items.push(`<li>${inline((bullet || numbered)[1])}</li>`);
    } else if (heading) {
      flushPara(); flush(); out.push(`<h4>${inline(heading[1])}</h4>`);
    } else if (!line.trim()) {
      flushPara(); flush();
    } else {
      flush(); para.push(line);
    }
  }
  flushPara(); flush();
  return out.join("");
}

function fmtSeconds(s) { return s < 60 ? `${Math.round(s)} s` : `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`; }

function scrollToBottom() { els.thread.scrollTop = els.thread.scrollHeight; }
function nearBottom() { return els.thread.scrollHeight - els.thread.scrollTop - els.thread.clientHeight < 120; }

// --------------------------------------------------------------- rendering
function addUserMessage(text) {
  const node = $("#tpl-user").content.firstElementChild.cloneNode(true);
  $(".bubble", node).textContent = text;
  els.thread.appendChild(node);
}

function addAssistantMessage() {
  const node = $("#tpl-assistant").content.firstElementChild.cloneNode(true);
  els.thread.appendChild(node);
  const t0 = performance.now();
  const timer = setInterval(() => { $(".elapsed", node).textContent = fmtSeconds((performance.now() - t0) / 1000); }, 500);
  return {
    node, hits: [], text: "", products: [], missing: [], multi: false,
    stopTimer() { clearInterval(timer); return (performance.now() - t0) / 1000; },
  };
}

function setStatus(msg, stage) {
  const [status, word, text] = STAGES[stage] || ["progress", "In progress", stage];
  $(".status-badge", msg.node).dataset.status = status;
  $(".status-word", msg.node).textContent = word;
  $(".status-text", msg.node).textContent = text;
}

/** A charter message box (§8.9): kind = info | warning | danger | success. */
function addNote(msg, kind, text) {
  const p = document.createElement("p");
  p.className = `alert alert-${kind}`;
  p.textContent = text;
  $(".notes", msg.node).appendChild(p);
}

function renderAnswer(msg, streaming) {
  const follow = nearBottom();
  // A private-use character marks the end of the text, so the caret lands inside the last paragraph.
  const html = renderMarkdown(msg.text + (streaming ? CARET : ""), msg.hits.length);
  $(".answer", msg.node).innerHTML = html.replace(CARET, '<span class="caret" aria-hidden="true"></span>');
  if (follow) scrollToBottom();
}

function typeBadge(hit) {
  return `<span class="type-badge">${escapeHtml(TYPE_LABEL[hit.source_type] || hit.source_type)}</span>`;
}

// shown only when an answer draws on several products
function productBadge(msg, hit) {
  return msg.multi && hit.product ? `<span class="product-badge">${escapeHtml(hit.product)}</span>` : "";
}

function sourceItem(msg, hit) {
  const li = document.createElement("li");
  li.dataset.n = hit.n;
  li.innerHTML = `<span class="cite">${hit.n}</span>${productBadge(msg, hit)}${typeBadge(hit)}`;
  const a = document.createElement("a");
  a.href = hit.url; a.target = "_blank"; a.rel = "noopener";
  a.textContent = hit.label;
  li.appendChild(a);
  return li;
}

function renderSources(msg, cited) {
  const list = $(".source-list", msg.node);
  list.innerHTML = "";
  const shown = cited.length ? msg.hits.filter(h => cited.includes(h.n)) : [];
  shown.forEach(h => list.appendChild(sourceItem(msg, h)));
  const section = $(".sources", msg.node);
  section.hidden = !shown.length;
}

function renderDetails(msg, r) {
  const body = $(".details-body", msg.node);
  const queries = r.queries.map(q => `<li>${escapeHtml(q)}</li>`).join("");
  const gateOk = r.sufficient ? "above the threshold: answered" : "below the threshold: not answered";
  const products = r.products || [];
  const perProduct = products.length > 1
    ? `<dt>Per product</dt><dd>${products.map(p => {
        const s = (r.product_scores || {})[p] ?? 0;
        return `${escapeHtml(p)} ${s.toFixed(3)}${s >= r.min_score ? "" : " (no relevant material)"}`;
      }).join("<br>")}</dd>`
    : "";
  body.innerHTML = `
    <dl class="kv">
      <dt>Understood as</dt><dd>${escapeHtml(r.standalone)}</dd>
      <dt>Products</dt><dd>${escapeHtml(listProducts(products)) || "None"}</dd>
      <dt>Search queries</dt><dd><ol>${queries}</ol></dd>
      <dt>Best match</dt><dd>${r.gate_score.toFixed(3)} (threshold ${r.min_score}; ${gateOk})</dd>
      ${perProduct}
    </dl>`;
  for (const h of r.hits) {
    const div = document.createElement("div");
    div.className = "hit";
    div.innerHTML = `
      <div class="hit-head">
        <span class="cite">${h.n}</span>
        ${productBadge(msg, h)}${typeBadge(h)}
        <span class="score-bar" title="cosine similarity ${h.score}"><span style="width:${Math.max(0, Math.min(1, h.score)) * 100}%"></span></span>
        <code>${h.score.toFixed(3)}</code><code>${escapeHtml(h.via)}</code>
      </div>
      <div><a href="${escapeHtml(h.url)}" target="_blank" rel="noopener">${escapeHtml(h.label)}</a></div>
      <p class="hit-text">${escapeHtml(h.text)}</p>`;
    body.appendChild(div);
  }
  const det = $(".details", msg.node);
  det.hidden = false;
  det.open = els.debug.checked;
}

const STAGE_LABEL = { embed_documents: "Document embeddings", embed_query: "Query embeddings",
                      planner: "Query planner", answer: "Answer" };

/** Tokens per stage, added to the details panel when the answer is complete. */
function renderUsage(msg, u) {
  if (!u || !u.stages) return;
  const fmt = n => n.toLocaleString("en-US");
  const rows = Object.entries(u.stages).map(([name, s]) =>
    `${escapeHtml(STAGE_LABEL[name] || name)}: ${fmt(s.input_tokens)} in` +
    (s.output_tokens ? ` / ${fmt(s.output_tokens)} out` : "") +
    ` <span class="caption">(${escapeHtml(s.model)}, ${s.calls} call${s.calls > 1 ? "s" : ""})</span>`);
  rows.push(`<strong>Total: ${fmt(u.total_tokens)}</strong> (${fmt(u.input_tokens)} in, ${fmt(u.output_tokens)} out)`);
  const kv = $(".details-body .kv", msg.node);
  if (kv) kv.insertAdjacentHTML("beforeend", `<dt>Tokens</dt><dd>${rows.join("<br>")}</dd>`);
}

// ----------------------------------------------------------------- network
async function* sseEvents(response) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
    let i;
    while ((i = buf.indexOf("\n\n")) >= 0) {
      const block = buf.slice(0, i); buf = buf.slice(i + 2);
      let event = "message", data = "";
      for (const line of block.split("\n")) {
        if (line.startsWith("event:")) event = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (data) yield { event, data: JSON.parse(data) };
    }
  }
}

async function ask(question) {
  els.welcome.hidden = true;
  addUserMessage(question);
  const msg = addAssistantMessage();
  scrollToBottom();
  setBusy(true);
  controller = new AbortController();
  let finished = false;
  try {
    const res = await fetch("/api/ask/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, product: els.product.value, history: history.slice(-HISTORY_TURNS) }),
      signal: controller.signal,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(`Question not sent: ${typeof err.detail === "string" ? err.detail
        : `the server answered ${res.status}`}. Check the question and try again.`);
    }
    for await (const { event, data } of sseEvents(res)) {
      if (event === "status") setStatus(msg, data.stage);
      else if (event === "retrieval") {
        msg.hits = data.hits;
        msg.products = data.products || [];
        msg.missing = data.missing || [];
        msg.multi = msg.products.length > 1;
        renderDetails(msg, data);
        if (!data.sufficient) setStatus(msg, "checking");
      } else if (event === "token") {
        msg.text += data.text;
        renderAnswer(msg, true);
      } else if (event === "done") {
        finished = true;
        msg.text = data.answer;
        const secs = msg.stopTimer();
        renderAnswer(msg, false);
        renderSources(msg, data.cited);
        if (data.refused) {
          msg.node.classList.add("refused");
          addNote(msg, "warning", (data.refused_by_gate
            ? "No answer generated: nothing in the material matches this question closely enough."
            : "No answer given: the retrieved passages do not cover this question.")
            + " Rephrase it with product terms, or ask about a related topic.");
        } else if (!data.cited.length) {
          addNote(msg, "info", "This answer cites no passage. Check it against the retrieval details.");
        }
        if (!data.refused && msg.missing.length) {
          addNote(msg, "info", `No relevant material found for ${listProducts(msg.missing)}: the answer covers ${listProducts(msg.products.filter(p => !msg.missing.includes(p)))} only.`);
        }
        const answeredFrom = msg.products.filter(p => !msg.missing.includes(p));
        if (!data.refused && answeredFrom.length && (msg.multi || answeredFrom[0] !== els.product.value)) {
          $(".notes", msg.node).insertAdjacentHTML("beforeend",
            `<p class="caption">Answered from ${escapeHtml(listProducts(answeredFrom))} material.</p>`);
        }
        $(".status", msg.node).hidden = true;
        const tokens = data.usage && data.usage.total_tokens ? ` · ${data.usage.total_tokens.toLocaleString("en-US")} tokens` : "";
        $(".notes", msg.node).insertAdjacentHTML("beforeend", `<p class="caption">Answered in ${fmtSeconds(secs)}${tokens}.</p>`);
        renderUsage(msg, data.usage);
        addDownloadButton(msg, question, data);
        // the server reads only the start of earlier answers (the planner uses 300 characters)
        history.push({ question, answer: data.answer.slice(0, HISTORY_ANSWER_CHARS) });
      } else if (event === "error") {
        throw new Error(data.message);
      }
    }
    if (!finished) throw new Error("Answer incomplete: the connection to the server closed. Check that the server is running, then ask again.");
  } catch (e) {
    msg.stopTimer();
    $(".status", msg.node).hidden = true;
    if (e.name === "AbortError") {
      renderAnswer(msg, false);
      addNote(msg, "info", "Answer stopped. Ask again to get a complete answer.");
    } else {
      msg.node.classList.add("error");
      renderAnswer(msg, false);
      addNote(msg, "danger", e.message);
    }
  } finally {
    controller = null;
    setBusy(false);
    els.question.focus();
  }
}

// ----------------------------------------------------------- Markdown export
const mdText = s => s.replace(/([\\[\]])/g, "\\$1");          // brackets would break link syntax
const absoluteUrl = u => new URL(u, location.origin).href;     // /api/source-file?... -> full URL

/** The answer as a standalone Markdown document: question, answer, notes, cited sources. */
function answerMarkdown(msg, question, data) {
  const products = msg.products.filter(p => !msg.missing.includes(p));
  const date = new Date().toISOString().slice(0, 10);
  const lines = [
    `# ${question}`,
    "",
    `*${products.length ? `Product${products.length > 1 ? "s" : ""}: ${listProducts(products)} · ` : ""}` +
      `${date} · Datamine Learning Assistant (answers from official Datamine material)*`,
    "",
    data.answer.trim(),
    "",
  ];
  const notes = [...msg.node.querySelectorAll(".notes .alert")].map(n => n.textContent.trim());
  if (notes.length) lines.push(...notes.map(n => `> ${n}`), "");
  const cited = msg.hits.filter(h => data.cited.includes(h.n));
  if (cited.length) {
    lines.push("## Sources", "");
    for (const h of cited) {
      const tags = [msg.multi ? h.product : "", TYPE_LABEL[h.source_type] || h.source_type].filter(Boolean).join(", ");
      lines.push(`[${h.n}] [${mdText(h.label)}](<${absoluteUrl(h.url)}>) (${tags})  `);
    }
    lines.push("");
  } else if (!data.refused) {
    lines.push("*No source was cited in this answer.*", "");
  }
  lines.push("---", "*Generated by a language model from the cited passages. Check important details in the sources.*", "");
  return lines.join("\n");
}

function slug(text) {
  return text.toLowerCase().normalize("NFKD").replace(/[^\w\s-]/g, "").trim()
    .replace(/[\s_-]+/g, "-").slice(0, 60).replace(/-+$/, "") || "answer";
}

function addDownloadButton(msg, question, data) {
  const bar = document.createElement("div");
  bar.className = "msg-actions";
  const b = document.createElement("button");
  b.type = "button"; b.className = "btn btn-light btn-sm";
  b.textContent = "Download .md";
  b.title = "Save this question, answer and its sources as a Markdown file";
  b.addEventListener("click", () => {
    const blob = new Blob([answerMarkdown(msg, question, data)], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${slug(question)}.md`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  bar.appendChild(b);
  $(".card-body", msg.node).appendChild(bar);
}

function setBusy(busy) {
  els.send.disabled = busy;
  els.stop.hidden = !busy;
  els.send.hidden = busy;
}

async function checkHealth() {
  const h = els.health;
  try {
    const r = await fetch("/api/health");
    if (!r.ok) throw new Error();
    const d = await r.json();
    const total = d.chunks.reduce((n, c) => n + c.chunks, 0);
    setHealth(d.llm_busy ? "waiting" : "done", d.llm_busy ? "Busy: answering a question" : "Ready",
              `${d.llm_model} · ${total.toLocaleString("en-US")} passages indexed`);
  } catch {
    setHealth("problem", "Offline", "The API is not reachable. Start it with scripts/serve.py.");
  }
}

function setHealth(status, text, title) {
  const h = els.health, icon = $(".icon", h);
  if (h.dataset.status === status && $(".health-text", h).textContent === text) return;   // no repeat announcements
  h.dataset.status = status;
  icon.className = "icon " + { done: "i-check-circle-fill", waiting: "i-hourglass-split", problem: "i-x-circle-fill" }[status];
  $(".health-text", h).textContent = text;
  h.title = title;
}

async function loadProducts() {
  try {
    const list = await (await fetch("/api/products")).json();
    els.product.innerHTML = "";
    for (const p of list) {
      const o = document.createElement("option");
      o.value = p.product; o.textContent = p.product;
      els.product.appendChild(o);
    }
    if (list.length > 1) {
      const o = document.createElement("option");
      o.value = ALL; o.textContent = "All products";
      els.product.appendChild(o);
    }
    const saved = store.get("product");
    if (saved && (saved === ALL || list.some(p => p.product === saved))) els.product.value = saved;
  } catch {
    els.product.innerHTML = "<option>CCLAS</option>";
  }
  onProductChange();
}

function onProductChange() {
  const p = els.product.value || "CCLAS";
  store.set("product", p);
  document.querySelectorAll(".product-name").forEach(n => { n.textContent = productLabel(p); });
  els.starters.innerHTML = "";
  for (const q of STARTERS[p] || STARTERS.default) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "btn btn-light";
    b.innerHTML = `<span>${escapeHtml(q)}</span><span class="icon i-chevron-right" aria-hidden="true"></span>`;
    b.addEventListener("click", () => submit(q));
    els.starters.appendChild(b);
  }
}

function newConversation() {
  if (controller) controller.abort();
  history = [];
  els.thread.querySelectorAll(".msg").forEach(n => n.remove());
  els.welcome.hidden = false;
  els.question.focus();
}

function submit(text) {
  const q = (text ?? els.question.value).trim();
  if (!q || controller) return;
  els.question.value = "";
  autosize();
  ask(q);
}

function autosize() {
  els.question.style.height = "auto";
  els.question.style.height = Math.min(els.question.scrollHeight, 180) + "px";
}

// ------------------------------------------------------------------ events
els.form.addEventListener("submit", e => { e.preventDefault(); submit(); });
els.question.addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); submit(); }
});
els.question.addEventListener("input", autosize);
els.stop.addEventListener("click", () => controller && controller.abort());
els.newChat.addEventListener("click", newConversation);
els.product.addEventListener("change", () => { onProductChange(); newConversation(); });
els.debug.checked = store.get("debug") === "1";
els.debug.addEventListener("change", () => {
  store.set("debug", els.debug.checked ? "1" : "0");
  document.querySelectorAll(".details:not([hidden])").forEach(d => { d.open = els.debug.checked; });
});
els.thread.addEventListener("click", e => {             // [n] -> highlight the source
  const btn = e.target.closest(".cite");
  if (!btn) return;
  const msg = btn.closest(".msg");
  const li = msg.querySelector(`.source-list li[data-n="${btn.dataset.n}"]`);
  if (li) {
    li.scrollIntoView({ behavior: "smooth", block: "nearest" });
    li.classList.add("flash"); setTimeout(() => li.classList.remove("flash"), 1200);
  } else {                                               // cited while streaming: open details
    const det = msg.querySelector(".details");
    det.open = true;
    det.querySelectorAll(".hit")[btn.dataset.n - 1]?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
});

loadProducts();
checkHealth();
setInterval(checkHealth, 15000);
els.question.focus();
