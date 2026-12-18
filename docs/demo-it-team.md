# Demo to the IT team: speaker notes

Talking points for presenting the Datamine product assistant to the IT team. Plan about **35 minutes**: 20 of presentation and demo, 15 of questions.

What to say is in normal text. What to *do* or *show* is marked **Do:**. The goal of the meeting is in section 9: get IT's input on the decisions needed to go live.

---

## 0. Before the demo (the day before, then 30 minutes before)

**The day before**
- [ ] **Shorten the answers for the demo.**
  - **Why:** the prompt currently asks for 1,000–1,200 words. On this laptop that's 4–5 minutes per answer, which is too long to watch live.
  - **How:** in [src/rag/prompt.py](../src/rag/prompt.py), change "Aim for about 1000 to 1200 words" to "Aim for about 250 to 400 words". At that length an answer takes about 1–1.5 minutes.
  - **Mention it in the meeting:** answer length is a setting (see section 6).
- [ ] **Run every demo question once** (section 3). Keep the downloaded `.md` answers in a folder as a backup.
- [ ] Have these documents open in tabs, in case of detailed questions:
  - [docs/technology-choices-and-costs.md](technology-choices-and-costs.md)
  - [docs/api-contract.md](api-contract.md)
  - [docs/glossary.md](glossary.md)

**30 minutes before**
- [ ] **Close GPU-heavy apps:** video calls with camera, games, many browser tabs with video.
  - **Why:** the model needs almost all of the 4 GB of GPU memory. If it doesn't get it, answers slow down.
- [ ] **Check that PostgreSQL and Ollama are running.**
- [ ] **Start the server:**
  ```powershell
  .\.venv\Scripts\python.exe -I scripts\serve.py
  ```
  - It loads the models at start: wait for "models loaded" in the log.
  - Open <http://127.0.0.1:8888>. The indicator at the top right should be green.
- [ ] **Run `ollama ps`.** `llama3.1:8b` should show `43%/57% CPU/GPU`, and `nomic-embed-text` should show `100% CPU`.
- [ ] **Ask one warm-up question** (any starter question). The first answer is always a little slower.
- [ ] **Screen share:** browser at 125% zoom, "Retrieval details" off, and a new conversation.

---

## 1. Opening (2 min)

"Thanks for your time. I'll show you a prototype that helps new Datamine employees learn our products. It answers questions only from Datamine's official material: the online help, brochures, release notes and our YouTube videos. It always shows where the answer comes from.

There are three things I'd like from this meeting:
- show you what it does;
- explain how it's built, and how it handles data and security;
- discuss with you what it would take to run it for real users, because several of those decisions are yours."

---

## 2. The problem and the idea (2 min)

"New employees have to learn several products: CCLAS, Centric, Fusion, Reconcilor and SABLE. The information exists, but it's spread over thousands of help pages, PDFs and videos. Finding the right page takes time, and asking a colleague takes their time.

A general chatbot isn't the answer. It doesn't know our products well, it invents plausible details, and it can't say where an answer came from.

So we use a technique called **RAG, retrieval-augmented generation**. It works like an open-book exam:
1. we first **search** our own documentation for the passages that match the question;
2. we give **only those passages** to the AI model;
3. we tell it to answer **only from them, with numbered citations**.

If the documentation doesn't contain the answer, it says so instead of guessing."

---

## 3. Live demo (8–10 min)

### 3.1 A normal question with sources
**Do:** product **CCLAS**, then ask "What is the CCLAS Historical Database (CHD) used for?"

While it works (about 1 minute):
- "The status line shows where it is: searching, then writing."
- "The text appears as it's written, so you can start reading straight away."
- "On this laptop it takes about a minute. That's the laptop, not the design: I'll come back to it."

**When it's done**, point at:
- **the `[1]`, `[2]` markers:** "every statement is linked to a passage";
- **the source list:** "click one and you're on the exact help page, PDF page, or video moment, with the timestamp";
- **the caption** "Answered in … · N tokens": "we measure the cost of every question; useful for choosing a production model".

**Do:** open **Retrieval details**. "This shows what the search found: the passages, their scores, and the queries it ran. It's what we use to check and tune quality."

### 3.2 A question it should refuse
**Do:** ask "What is the capital of France?"

"It refuses, and quickly. Before calling the AI model, we check how close the best passage is to the question. If nothing in our documentation is close enough, it says so, without writing anything. That keeps it on our products and avoids invented answers."

**Optional:** ask "How much does a Fusion licence cost?" "Prices aren't in the documentation, so it says it doesn't know."

### 3.3 Another product
**Do:** product **Reconcilor**, then ask "How do I create a stockpile in Reconcilor?"

"Same approach for a different product: steps from the user guide, with links. Adding a product means writing a small configuration file that says where its documentation is. That's how Centric, Fusion, Reconcilor and SABLE were added after CCLAS."

### 3.4 Comparing products, plus a follow-up
**Do:** ask "What is the difference between CCLAS and Fusion?" (any product selected).

- "It detected two products in the question and searched each one's documentation separately. Each source is labelled with its product."
- "It's told never to attribute a feature of one product to the other. If one product has no relevant material, it says so."

**Do:** follow-up question: "How do they differ for QAQC?"

"It understood 'they' from the previous question. That's a rewriting step before the search."

### 3.5 Export
**Do:** click **Download .md** on an answer.

"Any answer can be saved, with its sources, to share or keep in notes."

**If an answer is slow or wrong:** stay calm and use it. "This is a small 8-billion-parameter model on a laptop GPU. This is exactly why we need to talk about production." If something breaks, open a saved `.md` answer instead.

---

## 4. How it's built (4 min, for IT)

**Do:** show this diagram (or the one in the [README](../README.md)).

```
 Official sources                 Ingestion (offline)                  Storage
 ─────────────────                ───────────────────                  ───────
 docs.dataminesoftware.com  ──►   load ─► split into passages   ──►   PostgreSQL 17
 brochures (PDF)                       ─► embeddings (meaning         + pgvector
 release notes, web pages                 as 768 numbers)               (4,870 passages)
 YouTube captions                      skips unchanged pages

 Question ─► rewrite into search queries (LLM) ─► hybrid search (meaning + rare keywords)
          ─► relevance check ─► prompt with the 6 best passages ─► answer with citations (LLM)
```

"Everything runs on this laptop today. **Nothing leaves the machine.**

| Part | Technology |
|---|---|
| Language | Python |
| AI models | Ollama, a local model server, running two open models: `llama3.1:8b` writes the answers and `nomic-embed-text` turns text into vectors for the search |
| Database | PostgreSQL with the pgvector extension, which stores the text and the vectors together, so it's one ordinary database to host and back up |
| API | FastAPI, documented automatically at `/docs`, with answers streamed as they're written |
| Interface | Plain HTML and JavaScript with the Datamine graphic charter, no framework |

The AI model is called in only three files, so it can be swapped for a hosted model without touching the rest."

**Do (optional):** open <http://127.0.0.1:8888/docs> to show the API.

---

## 5. Security and data (3 min)

"What I know you'll want to hear about:
- **Network:** the server listens only on this computer (127.0.0.1). It has no login yet, so it's not exposed to the network.
- **Data:**
  - the knowledge base is built only from Datamine's own public, official material;
  - no customer data is stored;
  - questions are logged locally with their token counts for cost tracking.
- **Secrets:** the database password is in a local `.env` file, which is excluded from git.
- **File access:** the only local files the server will serve are the PDFs listed in the product configuration. Path tricks are rejected.
- **Prompt injection:** the model is told to treat the documentation passages as plain text and to ignore any instructions in them. The sources are official, which keeps that risk low.
- **Crawling:** the ingestion respects the websites' rules (robots.txt and rate limits)."

---

## 6. Results and honest limits (2 min)

"We measure quality with a fixed set of 43 CCLAS questions, re-run after every change:
- the right source is among the passages given to the model for **97%** of questions;
- off-topic questions refused: **6 out of 6**;
- valid questions wrongly refused: **0 out of 37**;
- answers with valid citations: **36 out of 37**.

The limits:
- **Speed on this laptop.** About 1 minute for a short answer, several minutes for a long one, because the model doesn't fully fit in the 4 GB GPU. I already tuned it: it's about 30% faster than two weeks ago, with the same model.
- **Small model.** It sometimes forgets a citation, or doesn't follow a rule perfectly.
- **One question at a time.** Others wait in a queue.
- **Text only.** Screenshots in the documentation aren't read.
- **Uneven coverage:** the public Fusion help is mainly installation and administration."

---

## 7. Going live: the options (3 min)

**Do:** show section 4 of [technology-choices-and-costs.md](technology-choices-and-costs.md#4-production-options).

"There are three ways to take this further.

| Option | In short | Monthly cost at 100 questions/day |
|---|---|---|
| **A. Hosted AI model** (my recommendation) | Keep everything we built and replace only the local model with a hosted one, from Anthropic, OpenAI, Google or Mistral, ideally through the cloud platform we already use. Better answers, in seconds, for many users at once. | about **$35–$310**, depending on the model tier and answer length |
| **B. Open model on a rented cloud GPU** | Data stays in our cloud account, but we pay for the GPU every hour, used or not, and someone has to maintain it. | about **$350–$2,750** |
| **C. Same setup on an in-house GPU machine** | No code change and nothing leaves the company, but the answer quality stays at today's level. | hardware purchase plus support |

The AI usage itself is cheap at our volume. A question uses about 2,000 input tokens, and between 260 and about 1,550 output tokens depending on answer length. The cost driver is **which model** and **how long the answers are**, more than the number of users.

The way to choose the model is to run our 43 test questions on two or three candidates. That costs under $5 per model. Then we keep the cheapest one that matches the best on quality."

---

## 8. What we need from IT (2 min)

"To go from prototype to pilot, these are the decisions and the help I need:
1. **Data policy:** may employee questions and documentation passages be sent to an external AI provider? On which terms (region, data retention, no training on our data)? This decides between option A and options B or C.
2. **Cloud platform and account:** where should it run? Which AI services do we already have contracts with?
3. **Hosting:**
   - a small container or app service for the API and the interface;
   - a managed PostgreSQL that supports the pgvector extension.
4. **Login:** single sign-on, for example an app registration in Microsoft Entra ID.
5. **Secrets:** where to keep the AI provider key and the database password, for example a key vault.
6. **Network:**
   - outbound access to docs.dataminesoftware.com, dataminesoftware.com and YouTube for the nightly documentation refresh;
   - outbound access to the AI provider.
7. **Monitoring and budget:** logs, error alerts, and a monthly spend alert with a named budget owner."

---

## 9. Close (1 min)

"To sum up:
- the prototype works and answers from our own sources with citations;
- it refuses what it doesn't know;
- it's measured;
- its main limit is the laptop.

The next step I propose is a small pilot on our cloud with a hosted model, chosen by testing two or three candidates. I'd like to agree today on who decides the data policy and the platform. Questions?"

---

## 10. Likely questions and answers

**"Does our data go to OpenAI, Anthropic or anyone else today?"**
No. Everything runs on this laptop: the models, the database and the server. A hosted model would send each question plus about 6 documentation passages to the provider, under the terms we agree with them.

**"Is the model trained on our documents?"**
No. The model isn't changed at all. We look up the relevant passages at question time and paste them into the prompt. Updating the knowledge means re-reading the documentation, not retraining anything.

**"Why not just use ChatGPT or Copilot?"**
- They don't know our internal product details well.
- They can't reliably limit themselves to official sources.
- They don't refuse when the material doesn't cover a question.

Here every answer is checked against our own documentation and cites it.

**"What if it gives a wrong answer?"**
- Every statement has a citation, so the reader can check the source in one click.
- Questions that don't match our documentation are refused before the model is called.
- We measure quality on a fixed question set before every change.

It can still make mistakes, which is why it's positioned as a learning aid with sources, not as an authority.

**"Who can access it?"**
Today only this computer. There's no login. Production would add single sign-on.

**"How is the documentation kept up to date?"**
Ingestion only re-processes pages that changed: a run with no changes takes seconds. In production, we'd schedule it nightly with an alert if it fails.

**"Can it handle many users?"**
- **On the laptop:** no, one answer at a time.
- **With a hosted model:** yes. The model provider handles the load, and our server only does the search, which takes about 0.2 seconds.

**"What does it cost to run?"**
- **AI usage:** about $1 to $240 a month at 100 questions a day, depending on the model and answer length.
- **Servers:** about $30–$70 a month for a pilot.

Details are in [technology-choices-and-costs.md](technology-choices-and-costs.md).

**"Why PostgreSQL rather than a vector database product?"**
- We have about 5,000 passages, and pgvector handles millions.
- One standard database for text, vectors and metadata is simpler to host, secure and back up than an extra product.

**"Which licences apply to the models?"**
`llama3.1:8b` is under Meta's Llama 3.1 community licence, and `nomic-embed-text` is open source. That licence has conditions for commercial use, so it should be reviewed by legal before production on option C. With a hosted model (option A), the provider's commercial terms apply instead.

**"What about prompt injection or someone misusing it?"**
- The sources are official Datamine material only.
- The model is told to ignore instructions inside passages.
- It refuses off-topic questions.

In production, single sign-on would limit access to employees, and logs would allow review.

**"How much work is it to move to a hosted model?"**
The model calls are in three files ([generator.py](../src/rag/generator.py), [query_planner.py](../src/rag/query_planner.py), [embeddings.py](../src/rag/embeddings.py)). The search, the database, the API and the interface stay as they are. Most of the effort is in the hosting, login and monitoring, which is IT's area.

**"Can it answer from internal documents too (Confluence, SharePoint, tickets)?"**
Technically yes: a new loader per source type. But it changes the data classification, so it's a decision for after the pilot.

---

## 11. If something goes wrong during the demo

| Problem | What to do |
|---|---|
| The indicator is red or the page doesn't load | PostgreSQL or the server is down. Restart `scripts\serve.py`, and check that Ollama is running. |
| An answer is very slow (several minutes) | Check `ollama ps`: if the GPU share has dropped, another app is using the GPU. Meanwhile, show a saved `.md` answer. |
| "Answer not generated: the assistant failed" | Ollama or PostgreSQL stopped. Restart them and ask again. |
| A good question is refused | Rephrase it as a full question. Bare names like "clsBOProduct" score low on meaning. |
| The answer is wrong or skips citations | Say so openly: "this is the small local model's limit, which is why we're discussing a stronger hosted model." Open the retrieval details to show that the right passages were found. |

---

## 12. Numbers to remember

| | |
|---|---|
| Products | 5: CCLAS, Centric, Fusion, Reconcilor, SABLE |
| Passages in the knowledge base | 4,870 (CCLAS 3,383 · Reconcilor 733 · SABLE 410 · Fusion 243 · Centric 101) |
| Knowledge base size in tokens | 1.2 million, embedded once |
| Right source found | 97% of test questions |
| Off-topic refused / valid wrongly refused | 6 of 6 / 0 of 37 |
| Tokens per question | about 2,000 in, 260–1,550 out |
| Answer time on the laptop | about 1 minute (short answer), several minutes (long answer) |
| Search time | about 0.2 seconds |
| Pilot cost, hosted model | about $35–$310 a month at 100 questions a day, servers included |
| Laptop | 4 GB Quadro T1000, 32 GB RAM |
