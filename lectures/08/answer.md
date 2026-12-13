# Lecture 08 answers

## Exercise

- STEP 1–3 decisions (pass / fail):
  - STEP 1 — **Pass.** The gate ran 30 unit tests successfully, reported no configuration changes from the baseline, and passed all three live regression cases. It recorded the MLflow run `step1-reference`.
  - STEP 2 — **Fail as intended.** The gate failed all three live regression cases with exit code `1`. Its run was named `no-citations`, and the ordinary deterministic test suite still reported `30 passed`, demonstrating that unit tests did not detect this live-model regression.
  - STEP 3 — **Pass after a retry.** A first restoration run failed one case because the model emitted `pp. 51-52`, a citation format not recognized by the supplied checker. On retry, run `restored-retry` passed all three cases. The agent file was restored, and `git diff app/agent.py` was empty.
- Why STEP 2 failed, based on the runs and traces:
  - Removing the citation instruction changed `instructions_sha` from `28311a20723b` to `189ff346c6ad`.
  - `search_materials` still succeeded for every case and no search error was returned. Each trace completed the normal model/tool/model sequence, and the retrieved evidence still contained the expected lectures and pages.
  - The failure occurred during answer generation rather than retrieval: the model provided lecture names but did not emit the supplied lecture-and-page citation format. All three cases therefore failed both `Citation` and `Expected lecture`, while `Search` and `No search error` remained successful.
- Key STEP 1 measurements:
  - `pass_rate`: `1.00`
  - `citation_rate`: `1.00`
  - `requests_per_question`: `2.33`
  - Mean latency: `2.7 s`
  - Median latency: `3.1 s`
  - Maximum latency: `3.2 s`
  - Unit tests: `30 passed`
- Notes or questions:
  - The STEP 2 run recorded `0.00` pass and citation rates, compared with `1.00` in STEP 1. Search remained active and returned evidence, so MLflow traces and run fingerprints isolate the regression to the instructions change.

## Homework

- Level (Basic / Implementation / Advanced): **Implementation**
- What you did:
  - Added a deterministic `cited_pages_retrieved` check to `check_answer` in [app/gate.py](../../app/gate.py).
  - Extracted cited lecture/page pairs from answer text, including comma-separated page lists such as `Lecture 2 · PDF p.51, p.52`.
  - Used the primary citation page for linked translations, rather than treating a translated-page number as an additional invented citation.
  - Registered `Cited pages retrieved` in `CHECK_NAMES` and documented the rule in [lec08_gate.json](../../data/eval/lec08_gate.json).
  - Added focused unit tests for the provided `p.52` and `p.99` examples, page lists, and linked citations.
- Results:
  - The `p.52` example returned `cited_pages_retrieved: True`.
  - The `p.99` example returned `cited_pages_retrieved: False`.
  - The focused gate test file passed with `10 passed`.
  - The full unit suite passed with `31 passed`.
  - The full gate named `new-rule` passed all three regression cases with `pass_rate: 1.00` and `citation_rate: 1.00`.
  - Each live case passed `Citation`, `Search`, `No search error`, `Expected lecture`, and `Cited pages retrieved`.
- Notes or questions:
  - This rule catches a page number that was cited but was not in the retrieved evidence without invoking another model call.
