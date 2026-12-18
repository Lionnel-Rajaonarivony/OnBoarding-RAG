# Technology choices, going live, and costs

What the prototype is built on and why, the options for running it in production, and what each option would cost. Prepared on 2026-12-08.

**Token figures** come from this project's own measurements: `data/logs/usage.jsonl` and `scripts/token_benchmark.py`, run on 2026-11-20.

**Prices** are list prices in US dollars, and they change often:
- **Claude:** checked against Anthropic's published rates (last updated 2026-11-03).
- **Other providers:** taken from third-party price trackers that partly disagree with each other. They are marked *indicative*, so confirm them on each provider's pricing page before budgeting.

---

## 1. Summary

- **Volume per question:** about 2,000 input and 260 output tokens per answered question at today's answer length.
  - At the 1,000–1,200-word length now set in the prompt, about 2,100 in and 1,550 out (estimated).
  - Embedding the whole knowledge base is a one-off of about 1.2 million tokens.
- **Hosted model cost:** at 100 questions a day, it ranges from about **$1 a month** for the cheapest small models to about **$240 a month** for the most capable ones with long answers.
- **Infrastructure:**
  - a small cloud server and database cost about as much as a mid-range model;
  - a dedicated GPU server costs **$300–$2,700 a month**, whatever the traffic.
- **Speed:** a hosted model would also fix the main weakness of the prototype. A long answer takes 4–5 minutes on the laptop today, and should take seconds on a hosted model (to be measured in a pilot).
- **Recommendation:**
  - **Model:** keep the retrieval stack and replace only the local LLM with a hosted model (option A). Choose the model by running the existing evaluation set on two or three candidates. A mid-range model is the likely fit.
  - **Platform:** run it through the cloud platform the company already uses, so that billing, security review and data-processing terms are already in place.

---

## 2. What the prototype uses, and why

| Layer | Prototype choice | Why it was chosen | Limit for production |
|---|---|---|---|
| Language | Python 3 | Best ecosystem for AI and data work: Ollama client, PDF and HTML parsing, FastAPI. | None. |
| Answer model (LLM) | `llama3.1:8b` via Ollama, on the laptop | Free, runs offline, and nothing leaves the machine. Good enough to prove the approach. | **Slow:** about 5 tokens/s, because 14 of its 33 layers run on the CPU of a 4 GB GPU, so a long answer takes minutes. **Quality:** it sometimes forgets citations or a rule. **Capacity:** one question at a time. |
| Query planner | Same LLM, JSON output | Rewrites follow-up questions and splits multi-part ones into search queries. | Adds about 8 s locally. Cheap on a hosted model. |
| Embedding model | `nomic-embed-text` (768 dimensions) via Ollama | Free and local. Good retrieval quality on the evaluation set (97% of questions find the right source). | None at this scale. Queries run on the CPU in about 30 ms. |
| Vector store and search | PostgreSQL 17 + pgvector (HNSW index) + full-text search | One database for vectors, text and metadata. Standard SQL, easy to back up and to host on any cloud. Hybrid search (meaning plus rare keywords) finds identifiers that vector search alone misses. | None at this scale (4,870 passages). pgvector handles millions of rows. |
| Ingestion | Custom loaders: MadCap Flare help sites, PDFs, web pages, YouTube captions. Incremental (content hash). | Official Datamine sources only, re-run in seconds when nothing changed. | Needs a schedule (for example nightly) and monitoring in production. |
| Product configuration | One TOML file per product | A new product means a config file, not code: Centric, Fusion, Reconcilor and SABLE were added this way after CCLAS. | None. |
| API | FastAPI, streamed answers (Server-Sent Events) | Typed, self-documented (`/docs`), streams text as it is written. | Has no login: it accepts connections only from this computer by default. Production needs single sign-on. |
| Web interface | Plain HTML, CSS and JavaScript using the Datamine graphic charter | No build step, no framework to maintain. | None for a pilot. |
| Measurement | Evaluation set (43 questions), token log, per-stage timings | Every change is measured before it is kept. | The evaluation covers CCLAS only. Questions for the other products should be added before choosing a production model. |

The model calls are isolated in three files: [generator.py](../src/rag/generator.py), [query_planner.py](../src/rag/query_planner.py) and [embeddings.py](../src/rag/embeddings.py). Changing the model is therefore a small code change, and retrieval, prompts, API and interface stay as they are.

---

## 3. What going live requires

| Need | Prototype today | Production |
|---|---|---|
| Answer time | 1–5 minutes | Seconds to start, under a minute to finish |
| Users at once | 1 (the others wait in a queue) | Tens |
| Availability | When the laptop is on | Business hours at least, ideally always |
| Access | This computer only, no login | Company single sign-on (for example Microsoft Entra ID) |
| Data | Nothing leaves the laptop | A hosted model sends questions and passages to the provider. The passages come from public Datamine documentation. The questions may contain customer names, so data-processing terms and retention must be agreed. |
| Knowledge updates | Manual `ingest.py` | Scheduled ingestion with an alert on failure |
| Monitoring | Log file | Request logs, error alerts, token spend per month, user feedback |
| Quality control | Evaluation set run by hand | Same, plus questions for every product, run before each model or prompt change |

---

## 4. Production options

### Option A: hosted model API (recommended)
Keep everything except the LLM. The planner and the answer call a hosted model, and the database, retrieval, API and interface move to a small cloud server.

- **Possible providers:**
  - Anthropic (Claude), directly or through Microsoft Foundry, Amazon Bedrock or Google Vertex AI;
  - OpenAI, directly or through Azure;
  - Google (Gemini);
  - Mistral.
- **Pros:**
  - much better answers and rule-following than an 8B model;
  - answers in seconds;
  - many users at once;
  - pay per use, close to nothing when idle;
  - the lowest operational effort.
- **Cons:**
  - questions and passages leave the company, under the provider's data terms;
  - cost grows with usage;
  - dependence on a provider (limited, because the model calls are isolated in three files).
- **Embeddings:** keep `nomic-embed-text` on the server's CPU (no re-embedding), or switch to a hosted embedding API. Re-embedding the whole knowledge base would cost under $0.20.

### Option B: open model on a rented cloud GPU
Run a larger open model (for example a 24–70B model) on a cloud GPU with an inference server such as vLLM or Ollama.

- **Pros:** data stays in the company's cloud account, and the price is fixed whatever the volume.
- **Cons:**
  - you pay for the GPU 24 hours a day, even when nobody asks anything;
  - someone must maintain the model server (updates, scaling, failures);
  - open models of a size that fits one GPU are usually weaker than the leading hosted models.
- **When it makes sense:** a policy that forbids sending questions to an external AI provider, or a very large volume (thousands of long answers a day).

### Option C: same stack on an in-house GPU machine
Keep the prototype as it is and run it on a server or workstation with a 24 GB or larger GPU instead of the laptop.

- **Pros:**
  - no code change;
  - nothing leaves the company;
  - `llama3.1:8b` would fit entirely on the GPU and answer many times faster than on the laptop.
- **Cons:**
  - the answer quality stays at the 8B model's level;
  - one-off hardware purchase;
  - someone must run and back up the machine;
  - availability depends on that machine.
- **When it makes sense:** a quick internal pilot with strict data constraints.

### Comparison

| | A: hosted API | B: cloud GPU | C: in-house GPU |
|---|---|---|---|
| Answer quality | Best available | Good (open models) | Today's level (8B) |
| Answer time | Seconds | Seconds | Tens of seconds |
| Data leaves the company | Yes (provider terms) | No (company cloud account) | No |
| Monthly cost at 100 questions/day | About $30–$300 in total | About $350–$2,800 | Electricity and support |
| Cost when nobody uses it | Infrastructure only (about $30–$90) | Full GPU price | None |
| Operational effort | Low | High | Medium |
| Code changes | 3 model-call files | Configuration only (OpenAI-compatible server) | None |

### Other components
| Component | Keep | Alternatives if needed |
|---|---|---|
| Vector store | PostgreSQL + pgvector, on a managed PostgreSQL service | Dedicated vector databases (for example Qdrant, Pinecone, Azure AI Search) only matter at millions of passages |
| Embeddings | `nomic-embed-text` | Hosted embedding APIs (OpenAI, Voyage, Cohere, Google) |
| Reranking | Not used today | A reranking model would sometimes recover the best passage when it ranks 7th. Measure with the evaluation set before adding it. |
| Hosting | Not decided | A container service (Azure Container Apps or App Service, AWS App Runner or ECS, Google Cloud Run) |
| Login | Not implemented | Single sign-on through the company identity provider |

---

## 5. Costs

### 5.1 Tokens per question (measured)
From 12 benchmark questions across the four products (2026-11-20). Counts use the local models' tokenizers. Another model's tokenizer can count the same text 10–25% differently, so the costs below allow for that by being rounded up, not down.

| Per answered question | Profile A: answers as measured (~200 words) | Profile B: answers as now configured (1,000–1,200 words, estimated) |
|---|---|---|
| Input tokens (planner + answer prompt) | 2,024 | about 2,100 |
| Output tokens (planner + answer) | 264 | about 1,550 |
| Query embedding tokens | 69 | 69 |

A question refused by the relevance check costs about 320 tokens, because no answer is written.

Profile B is an upper estimate. When the documentation has little to say, the model writes less, as in the 143-word answer measured on 2026-11-27.

### 5.2 List prices (US$ per million tokens)

**Confirmed** (Anthropic's published rates, updated 2026-11-03; the same rates apply through Microsoft Foundry, while Amazon Bedrock and Google Vertex AI publish their own prices):

| Model | Input | Output | Notes |
|---|---|---|---|
| Claude Haiku 5.5 | 0.10 | 0.50 | Smallest and fastest (prompts up to 100,000 tokens) |
| Claude Sonnet 5.5 | 2.00 | 10.00 | Mid-range |
| Claude Opus 5.5 | 4.00 | 20.00 | High capability |
| Claude Fable 5.2 | 8.00 | 40.00 | Most capable |

**Indicative** (third-party trackers, late 2026, partly conflicting; confirm before use):

| Model | Input | Output | Notes |
|---|---|---|---|
| Google Gemini Flash (3.6–3.8) | 0.75, then 1.50 | 3.75, then 7.50 | The introductory rate is reported to end on 2026-12-31. The costs below use the 2027 rate. |
| Google Gemini 3.1 Pro | 2.00 | 12.00 | Prompts up to 200,000 tokens |
| Mistral Small 4 | 0.15 | 0.60 | One source lists 0.10 / 0.30 |
| Mistral Medium 3.5 | 1.50 | 7.50 | |
| OpenAI | 0.10 to 8.00 | 0.50 to 40.00 | Sources disagree on which models are current. Check OpenAI's pricing page. |

**Embeddings** (indicative): OpenAI text-embedding-3-small about $0.02, Voyage 4 lite $0.02 to Voyage 4 $0.06, Cohere Embed v4 about $0.10–0.12 per million tokens.

**Discounts:**
- **Batch processing:** about half price. It doesn't help live answers, but it applies to running the evaluation set.
- **Prompt caching:** reading a cached prompt prefix costs about a tenth of the normal input price. Only the fixed part of our prompts can be cached: the rules, about 550–800 tokens. Some models have a minimum cacheable length of 512–4,096 tokens, so the saving may be nil. Expect at most 20–35% off input costs.

### 5.3 Model cost per month
Days of 30 days. "Q/day" means answered questions per day. The costs include the planner and the answer.

**Profile A: answers as measured (2,024 in / 264 out per question)**

| Model | Per question | 100 Q/day | 500 Q/day | 2,000 Q/day |
|---|---|---|---|---|
| Claude Haiku 5.5 | $0.0003 | $1 | $5 | $20 |
| Mistral Small 4* | $0.0005 | $1 | $7 | $28 |
| Gemini Flash* (2027 rate) | $0.005 | $15 | $75 | $301 |
| Mistral Medium 3.5* | $0.005 | $15 | $75 | $301 |
| Claude Sonnet 5.5 | $0.007 | $20 | $100 | $401 |
| Gemini 3.1 Pro* | $0.007 | $22 | $108 | $433 |
| Claude Opus 5.5 | $0.013 | $40 | $201 | $803 |
| Claude Fable 5.2 | $0.027 | $80 | $401 | $1,605 |

**Profile B: answers as now configured (about 2,100 in / 1,550 out per question)**

| Model | Per question | 100 Q/day | 500 Q/day | 2,000 Q/day |
|---|---|---|---|---|
| Claude Haiku 5.5 | $0.001 | $3 | $15 | $59 |
| Mistral Small 4* | $0.001 | $4 | $19 | $75 |
| Gemini Flash* (2027 rate) | $0.015 | $44 | $222 | $887 |
| Mistral Medium 3.5* | $0.015 | $44 | $222 | $887 |
| Claude Sonnet 5.5 | $0.020 | $59 | $296 | $1,182 |
| Gemini 3.1 Pro* | $0.023 | $68 | $342 | $1,368 |
| Claude Opus 5.5 | $0.039 | $118 | $591 | $2,364 |
| Claude Fable 5.2 | $0.079 | $236 | $1,182 | $4,728 |

\* Indicative price.

**What drives the bill:**
- **Answer length:** output tokens cost 5 to 8 times more than input tokens. Going from 200-word to 1,000-word answers multiplies the bill by about 3 on mid-range models.
- **Model tier:** each step up (small, mid-range, high, most capable) roughly doubles the price, and from small to mid-range it's about 20 times.
- **The planner:** at about 270 input and 45 output tokens, it costs about 5–15% of a question. It could run on a smaller model than the answer.

### 5.4 Embeddings and ingestion
- **Questions:** about 69 embedding tokens each, so about 0.2 million tokens a month at 100 questions a day. That's under $0.01 a month on any hosted embedding API, or free when `nomic-embed-text` runs on the server's CPU.
- **Whole knowledge base:** about 1.2 million tokens (CCLAS 944k, Reconcilor 130k, SABLE 64k, Fusion 47k, Centric 13k). That's $0.02–$0.14 to embed once on a hosted API. Later ingestions embed only changed pages.

### 5.5 Infrastructure (approximate; confirm in the cloud provider's calculator)
The amounts below are rough list prices from Azure's pricing structure: an always-on server and database of the smallest suitable sizes. They were not re-checked for this document. AWS and Google Cloud are in the same range.

| Item | Small (pilot) | Comfortable |
|---|---|---|
| App server (API + interface + CPU embeddings, 2 GB RAM or more) | about $15–$30 / month | about $55–$100 / month |
| Managed PostgreSQL with pgvector (passages need under 1 GB) | about $15–$35 / month (burstable) | about $130–$160 / month (general purpose) |
| Logs, backups, secrets | a few dollars | about $10–$30 / month |
| **Infrastructure total** | **about $30–$70 / month** | **about $200–$290 / month** |

**GPU servers for option B** (pay for every hour, used or not):

| GPU | Typical use | Price per hour | Per month, always on |
|---|---|---|---|
| NVIDIA L4, 24 GB (specialist GPU clouds) | 8B model fully on GPU, or a ~24–32B model compressed to 4 bits | $0.44–$0.80 | about $320–$585 |
| NVIDIA A100, 80 GB (Azure NC A100 v4, on demand) | ~70B models | $3.67 | about $2,680 |
| Same, Azure spot (can be interrupted at any time) | Not suitable for a live service | about $1.15 | about $840 |
| Same, Azure 3-year reservation | Committed use | about $1.36 | about $990 |

Azure's own L4 price could not be confirmed.

### 5.6 Total monthly cost at 100 answered questions a day

| Setup | Model | Infrastructure | Total |
|---|---|---|---|
| A, small model (Claude Haiku 5.5), long answers | about $3 | $30–$70 | **about $35–$75** |
| A, mid-range model (Claude Sonnet 5.5), long answers | about $59 | $30–$70 | **about $90–$130** |
| A, mid-range model (Claude Sonnet 5.5), long answers, 2,000 Q/day | about $1,182 | $200–$290 | **about $1,400–$1,500** |
| A, most capable model (Claude Fable 5.2), long answers | about $236 | $30–$70 | **about $270–$310** |
| B, L4 GPU with an open model | — | $320–$585 + $30–$70 | **about $350–$650** |
| B, A100 GPU with a ~70B open model | — | $2,680 + $30–$70 | **about $2,700–$2,750** |

People's time isn't included: running the evaluation, monitoring, updating sources. It is lowest for option A.

---

## 6. Recommendation and next steps

1. **Data decision.** Confirm with IT and security whether questions may be sent to an external AI provider, and on which terms (region, retention, no training on the data). If not, option C (short term) or option B.
2. **Extend the evaluation.** Add questions for Centric, Fusion, Reconcilor, SABLE and comparisons to `eval/questions.json`.
3. **Compare two or three models on it.** Pick candidates from different tiers or providers, for example one small and one mid-range. A full evaluation run costs well under $5 per model. Keep the cheapest model that matches the best one on:
   - finding the right source;
   - citation quality;
   - refusing off-topic questions.
4. **Decide the answer length.** It is the biggest cost lever after the model tier. A one-paragraph answer with "where to read more" links may serve beginners as well as 1,000 words.
5. **Pilot:**
   - managed PostgreSQL, a container for the API and interface, and single sign-on;
   - scheduled ingestion;
   - a monthly spend alert;
   - a "was this helpful?" button;
   - measure real answer time and cost per question with the token log.
6. **Re-run the cost report** with real traffic and the chosen model's prices:
   ```powershell
   .\.venv\Scripts\python.exe -I scripts\token_report.py --questions-per-day 100 --price-in 2 --price-out 10 --price-embed 0.02
   ```

---

## Sources
**Claude prices:** Anthropic's published rates, as bundled with the Claude API reference (updated 2026-11-03). Cross-checked with:
- [licenseware.io](https://licenseware.io/claude-api-cost/)
- [bearly.ai](https://bearly.ai/guides/claude-api-pricing)
- [pecollective.com](https://pecollective.com/tools/anthropic-api-pricing/)

**OpenAI (indicative):**
- [cloudzero.com](https://www.cloudzero.com/blog/openai-pricing/)
- [bearly.ai](https://bearly.ai/guides/openai-api-pricing)
- [aipricecompare.org](https://aipricecompare.org/api/openai-api-pricing.html)

**Gemini (indicative):**
- [cloudzero.com](https://www.cloudzero.com/blog/gemini-pricing/)
- [morphllm.com](https://www.morphllm.com/gemini-api-pricing)
- [llmwaves.com](https://www.llmwaves.com/blog/gemini-api-pricing)
- [benchlm.ai](https://benchlm.ai/google/api-pricing)

**Mistral (indicative):**
- [cloudzero.com](https://www.cloudzero.com/blog/mistral-api-pricing/)
- [major.build](https://www.major.build/blog/mistral-api-pricing)
- [benchlm.ai](https://benchlm.ai/mistral/api-pricing)

**Embeddings (indicative):**
- [embeddingcost.com](https://embeddingcost.com/openai)
- [devtoollab.com](https://devtoollab.com/blog/best-embedding-models-apis)
- [aitokenprice.com](https://aitokenprice.com/embedding-pricing)

**GPUs:**
- [Thunder Compute, Azure A100](https://www.thundercompute.com/blog/azure-nc-a100-vs-thunder-compute)
- [Thunder Compute, A100 pricing](https://www.thundercompute.com/blog/nvidia-a100-pricing)
- [cloudzero.com, GPU pricing](https://www.cloudzero.com/blog/cloud-gpu-pricing-comparison/)

**Azure hosting** (the pages list the tiers; check prices with the region selected):
- [PostgreSQL Flexible Server](https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/)
- [App Service](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/)

**Token measurements:** [PROGRESS.md](../PROGRESS.md) section 15, `data/logs/usage.jsonl`.
