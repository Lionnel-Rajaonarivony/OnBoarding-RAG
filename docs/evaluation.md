# Evaluation

Retrieval quality and answer behaviour are measured on a fixed question set, so every change can be judged with numbers instead of impressions.

## Question set (`eval/questions.json`)
Each entry has an id, a category, the question, and **expected sources**: substrings of a chunk's source URL or path, or `brochure` / `brochure:pN`. Follow-up questions carry a `history`, and off-topic ones are marked `"out_of_scope": true`.

```json
{"id": "mob-03", "category": "follow-up",
 "history": ["How do I track samples with the CCLAS EL Mobile app?"],
 "question": "And how do I connect it to CCLAS EL first?",
 "expected": ["Setting-the-Connection-to-CCLAS-EL"]}
```

| Category | n | Examples |
|---|---|---|
| beginner | 6 | What is CCLAS EL? Are there training videos? |
| brochure | 3 | Customer results (Iluka, Rio Tinto) |
| how-to | 7 | Change password, register samples, revenue report |
| configuration | 4 | Staff, roles, pricing schedules, instrument connections |
| mobile-portal / follow-up | 3 | Mobile app, client web portal, follow-up question |
| versions-compliance | 3 | Release 3.0.6, system requirements, ISO 17025 |
| identifier | 3 | `GROUPPRICE_PRICE`, `clsBOProduct`, SamTrack script hooks |
| video-only | 5 | CHD, staff training, robotics, advisory services, general manager |
| video+docs | 3 | Consumables, calibrations, lab maintenance |
| out-of-scope | 6 | Licence price, AssayNet, Studio RM, capital of France, Datamine CEO, Fusion drillholes |

The script warns if an expected pattern matches no chunk in the database, which catches typos and pages that disappeared.

## Metrics
| Metric | Meaning |
|---|---|
| **hit@6** | an expected source is among the 6 passages given to the model |
| **MRR** | mean of 1/rank of the first expected passage (0 if absent) |
| **raw / planned** | retrieval with the raw question alone, or with the query planner |
| **gate** | on-topic questions wrongly stopped, and off-topic questions stopped, by `MIN_SCORE` |
| **refused** (full) | the answer is the refusal (from the gate or the model) |
| **valid citation** (full) | the answer contains `[n]` with n in 1..6 |
| **cites expected** (full) | at least one cited passage is an expected source |

## Running
```powershell
.\.venv\Scripts\python.exe -I scripts\evaluate.py                    # retrieval only (planner runs), ~10 min
.\.venv\Scripts\python.exe -I scripts\evaluate.py --no-hybrid        # vector-only baseline
.\.venv\Scripts\python.exe -I scripts\evaluate.py --full             # + answers, ~1 h on the dev laptop
.\.venv\Scripts\python.exe -I scripts\evaluate.py --full --only vid-05,cfg-03
```
Each run writes `eval/results/<timestamp>-{retrieval|full}-{hybrid|vector}.json`, plus a `.md` report that lists queries, passages (score, via, expected) and answers per question.

## Tuning without the LLM: `replay_retrieval.py`
The planner is the slow part of a retrieval run. `scripts/replay_retrieval.py <run.json>` reuses the queries saved in a run and replays them through retrieval variants defined in its `VARIANTS` table. Embeddings are cached and no LLM is called, so it takes about a minute. The output is hit@6 and MRR per variant, plus a per-question rank table showing exactly which questions each change helps or hurts.

Workflow used in this project:
1. run `evaluate.py` once;
2. add variants to `replay_retrieval.py` and compare them;
3. adopt only a variant that wins without regressions, and note the evidence in `config.py`;
4. confirm with a new `evaluate.py` run, ideally on questions that were not used for the tuning.

Two examples:
- **Adopted:** the keyword floor `KEYWORD_MIN_SIM = 0.70` reduced noise chunks from 26 to 9 and raised raw hit@6 from 93% to 100%. It was then confirmed on the new video questions.
- **Rejected:** keyword weight 0.5, which lost the identifier hits, and own-question priority, which found one more question but lowered MRR.

## Results history
| Stage | Raw hit@6 | Planned hit@6 | OOS refused | Wrong refusals | Notes |
|---|---|---|---|---|---|
| Vector only (34 q) | 90% | 93% | 5/5 | 0/29 | misses: release notes, ISO 17025, `clsBOProduct` |
| Hybrid (34 q) | 93% | 100% | 5/5 | 1/29 | keyword noise caused the mob-02 refusal |
| Hybrid + floor (replay, 34 q) | 100% | 100% | – | – | |
| + videos (43 q) | 97% | 97% | 6/6 | 0/11 (targeted full run) | video-only questions 5/5 at rank 1 |
| Final full run (43 q, 2026-11-13) | 97% | 97% | 6/6 | 0/37 | valid citations 36/37, expected source cited 35/37, 95 s per answer |

The latest full run is in `eval/results/` (newest `*-full-hybrid.md`), and [PROGRESS.md](../PROGRESS.md) has the narrative.

## Known failure patterns
- **Model behaviour** (llama3.1:8b): naming documents instead of `[n]` markers, skipping the year caveat for videos, occasionally adding uncited sentences.
- **Ranking:** a correct page just outside the top 6 (mob-02 "Can clients register jobs online?"). A reranker is the planned fix.
- **Planner drift:** "Who are the typical users?" becomes "user profiles", which retrieves staff-account pages.
- **Bare identifier queries:** "clsBOProduct" alone scores 0.65 on vectors and is refused, and its exact keyword match is dropped by the 0.70 floor. Candidate fix: let a match on a very rare word (document frequency ≤ 5) bypass the floor and the gate, then re-evaluate.
- **Thin gate margin:** an off-topic question scores 0.699 against a threshold of 0.71.

## Adding questions
Add an entry with a new id and an honest list of expected sources. Look up the real pages first, for example with `ask.py "<question>" --no-llm --debug` or an SQL `text ~* 'pattern'` query. Then re-run. Questions that the system currently fails are the most useful ones to keep.
