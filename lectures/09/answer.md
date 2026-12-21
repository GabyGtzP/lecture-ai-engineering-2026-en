# Lecture 09 answers

## Environment

- **Environment:** GitHub Codespaces.
- **Application:** `matsuolab/open-quri`, cloned to a temporary directory. I ran its demo API and submitted questions to its streaming `POST /v1/chat` endpoint; I did not start the browser frontend.
- **Runtime:** Python 3.13.5, `uv` 0.13.15. Node.js was v26.15.0 (the repository's `.nvmrc` specifies 24); the frontend was not used.
- **Provider and model:** Gemini, `gemini-3.5-flash-lite`.
- **Index:** `aie-index-gemini.zip`, extracted only into the temporary open-quri clone. Its SQLite index uses `gemini-embedding-001` (768 dimensions) and contains 46 materials, 9 lecture entries, and 9,307 chunks. The archive contained the index but not the associated material files.
- **Prompt used for the ten baseline questions:** `e8bc154203bc`.
- **Credential handling:** The existing `GEMINI_API_KEY` environment variable was used by the process; I did not copy it into a file or commit it.

The index is the Japanese course edition, while this fork contains English exercise files. This difference affected the evaluation and is recorded below rather than treated as if both corpora were identical.

## Questions and ratings

Questions 1–16 and 18–20 were asked in English; Question 17 is a Japanese-language control. Ratings reflect overall usefulness, including factual completeness, evidence, clarity, and response language. The answer summaries below are concise notes, not verbatim model output.

| # | Question | Rating | Brief note |
|---|---|---|---|
| 1 | In Lecture 03, what are the three components that make up an agent? | △ | The response listed “tools, loop, memory,” then also gave “model + loop + tools.” The Japanese index includes memory, while the English exercise describes “model + loop + tools”; the response did not reconcile the two formulations. It answered in Japanese. |
| 2 | How should `make_quiz` choose a term for Lecture 02, and what should it include in its returned value? | △ | It described selecting a glossary term for the requested lecture and returning a question/answer JSON string. Its citation pointed to Lecture 06 homework rather than the Lecture 03 exercise that introduces this example. The response was in Japanese. |
| 3 | For the `save_learning_log` implementation homework, what safeguard is required before a learning record is saved? | △ | Correctly identified user approval and `requires_approval=True`; the answer was in Japanese despite the English question. |
| 4 | How does Graph retrieval expand from its initial search results, and what are its hop and page limits? | △ | It explained seeds, expansion, and hop definitions, but omitted the explicit limits: start from the top 3 pages, explore up to 2 hops, and return up to 10 pages. The answer was in Japanese. |
| 5 | How many pages and documents are in the vector-search database, and how many documents and pages does full context cover? | × | It said the course materials did not contain these figures and gave no citation. The supplied index contains 214 vector-search pages and describes full context as 9 documents / 438 pages. The English Lecture 05 file instead says 8 / 398, so the editions also disagree. |
| 6 | In MCP configuration, what is the difference between using `command` and using `url`? | △ | Correctly distinguished starting a local server from connecting to a remote server, with a Lecture 06 citation. The response was in Japanese. |
| 7 | For the Basic Lecture 06 homework, which tool should be exposed and how can the student verify it works? | △ | Correctly named `get_lecture_summary` and the checks for `git status`, the tool list, a traced question, and tests. The response was in Japanese; shell commands were rendered in math-style delimiters, reducing copy-and-paste usability. |
| 8 | Before adding an external MCP server, what two checks should be made, and which fetch defaults protect internal resources? | △ | Correctly identified checking the provider/source and documented risks, plus the defaults for private IPs and `robots.txt`. The response was in Japanese. |
| 9 | What four conditions does the Lecture 08 quality gate check, and what does it not assess? | △ | Correctly named the citation, search call, successful search result, and expected-lecture citation checks, and said the gate does not assess answer meaning. The response was in Japanese. |
| 10 | Why does the Lecture 08 baseline distinguish Japanese reference measurements, and which measurements should be used for this language? | × | It gave generic advice with no citation rather than the course-specific answer. The English [Lecture 08 exercise file](../08/problem.md) says the Japanese measurements describe the Japanese edition and that this language should use its own STEP 1 run. That detail was not present in the Japanese index used by open-quri, exposing a corpus-coverage gap. |
| 11 | For Lecture 03 Basic homework, what should be changed and what should stay the same when comparing an instruction change? | △ | It correctly said to vary the instructions while holding the model and index constant, but cited Lecture 08 material rather than Lecture 03. It answered in English. |
| 12 | When implementing `save_learning_log` with deferred approval, what must be included in the agent output type, and what should be passed to the follow-up run after approval? | △ | It identified `DeferredToolRequests` and `message_history`, with a relevant Lecture 04 citation. It answered in Japanese. |
| 13 | In Lecture 05 Tree mode, how does a student navigate to a page and retrieve its full text? | × | It did not explain Tree mode and substituted generic Quri preview/full-screen navigation, citing the general Quri guide. It answered in Japanese. |
| 14 | In the Graph exercise, what do seeds and expanded mean, and why are shared-term neighbors not automatically evidence? | △ | It gave the core distinction and correctly noted that graph connections do not prove a page supports an answer. It answered in Japanese. |
| 15 | What does `--no-readability-js` do in the fetch MCP setup, and why is fetch pinned to a specific version? | △ | It described Python-based extraction and reproducibility from pinning the version, with a Lecture 06 citation. It answered in Japanese. |
| 16 | How is an MCP tool name such as `glossary_search_glossary` constructed? | △ | It correctly described joining the server name and tool/function name with an underscore. It answered in Japanese. |
| 17 | 第6回の基礎レベル宿題では、どのツールを公開し、動作確認では何を実行しますか？ | ○ | It named `get_lecture_summary` and covered checking `git status`, listing tools, invoking the tool with a traced question, and running tests. It answered in Japanese, matching the question. |
| 18 | In Lecture 08 Stage 0, what is checked, and what prevents Stage 1 from running? | △ | It correctly said Stage 0 runs tests without an LLM call and identified a missing Gemini secret as a reason Stage 1 may not run, but added an unverified second possibility. It answered in Japanese. |
| 19 | In the Lecture 08 baseline configuration, what do the 12 characters after instructions represent? | △ | It correctly identified a shortened instruction hash and cited Lecture 08 material. It answered in Japanese. |
| 20 | In Lecture 05, how many pages does ordinary vector retrieval return, and what should you inspect in those results before using an agent? | △ | It correctly gave the five-page limit, but did not say what specific evidence to inspect in the returned pages. It answered in Japanese. |

**Rating counts across all 20 questions:** ○ 1, △ 16, × 3.

### Likely sources and failure counts

These issue tags overlap; a single response can have more than one issue.

- **Language mismatch — 17/19 English questions:** Seventeen English questions received Japanese answers; only Questions 10 and 11 received English answers. The Japanese control (Question 17) correctly received a Japanese answer. This is a material usability failure and is not included in the other issue counts.
- **Retrieval or corpus coverage — 3:** Question 5 failed to retrieve figures present in the supplied index; Question 10 concerned English-edition information absent from that Japanese index; Question 13 did not retrieve the Tree-mode instructions and substituted unrelated guide material.
- **Incomplete answer — 2:** Question 4 omitted requested numeric limits, and Question 20 omitted the requested inspection criteria.
- **Source consistency or attribution — 3:** Question 1 exposed differing formulations across the editions; Question 2 cited a different lecture from the exercise; Question 11 answered the comparison correctly but cited Lecture 08 rather than Lecture 03.
- **Presentation — 1:** Question 7's command formatting was not reliably copyable.
- **Unsupported detail — 1:** Question 18 added a possible Stage 0 test-failure explanation without establishing it from the cited materials.

The traces marked 8/10 answers as grounded and included citations for 8/10. The other two were marked as general knowledge and had no citations. These trace classifications are useful diagnostics, not substitutes for checking answers against the source material.

## Change and comparison

- **One change:** In the temporary open-quri clone, I added the sentence specified in STEP 3 to `_ANSWER_RULES`: “Even when the materials support most of the answer, label any step, command, or recommendation that does not appear in the retrieved materials as a general-knowledge supplement.” I restored the original prompt after the comparison; this change is not in the course repository.
- **Question compared:** “For the Basic Lecture 06 homework, which tool should be exposed and how can the student verify it works?”
- **Before:** The response named `get_lecture_summary` and described checking the modified file, listing tools, tracing a relevant question, and running tests. `prompt=e8bc154203bc`.
- **After:** It gave substantially the same procedure. It still answered in Japanese and did not add a general-knowledge-supplement label. It also omitted the example question argument after `--trace`, making that command less complete. `prompt=657aa0594389`.
- **Trace measurements:** Before — 4.6 seconds, 39,588 input / 576 output tokens. After — 8.4 seconds, 54,404 input / 673 output tokens. These single-run measurements are not evidence of a general performance change.
- **Difference:** The prompt hash changed, confirming the new instruction was loaded. The content did not materially improve for this evidence-supported question; the after-version had a minor command-detail regression.

## Implementation level: 20-question evaluation

### Hypothesis and one change

- **Selected failure category:** Answer-language mismatch.
- **Evidence:** In the 20-question baseline, 17 of the 19 English questions received Japanese answers. The remaining English answers were Questions 10 and 11. The Japanese control question received a Japanese answer.
- **Hypothesis:** The short original language instruction is being overridden or underweighted when retrieved course material is Japanese. Making the instruction explicitly subordinate source language to the latest user's language may reduce the mismatch.
- **Single change tested:** In the temporary open-quri clone, I strengthened only `_LANGUAGE_RULE`: it now explicitly required responding entirely in the latest user's language regardless of retrieved-material language, and prohibited switching to Japanese solely because the sources are Japanese. The model, index, API settings, and question wording were held constant. I reverted this temporary change after testing; it is not part of this course repository.

### Paired before/after comparisons

| Case | Before (original prompt `e8bc154203bc`) | After (language-rule change `29d9e45959d1`) | Result |
|---|---|---|---|
| English failure — “In MCP configuration, what is the difference between using `command` and using `url`?” | The answer distinguished starting a local MCP server from connecting to an already-running remote server, cited Lecture 06, but was in Japanese. | It made the same core distinction, cited the Lecture 06 exercise, and was still in Japanese. After trace: 6.4 s, 7,591 input / 352 output tokens. | No language improvement. Content stayed substantially consistent. The original per-question latency/token record was not retained, so no before/after performance delta is claimed. |
| Japanese control — “第6回の基礎レベル宿題では、どのツールを公開し、動作確認では何を実行しますか？” | It named `get_lecture_summary` and described the `git status`, tool-list, traced-question, and test checks. It answered in Japanese. Original trace: 4.8 s, 26,143 input / 492 output tokens. | It again named the tool and included those checks, with a more explicit example traced question and command. It answered in Japanese. After trace: 14.8 s, 21,353 input / 493 output tokens. | The control stayed in the correct language. The time/token differences are from one run per condition and do not establish a performance change. |

The after-runs used `gemini-3.5-flash-lite` and the same official Gemini index as the baseline. Both successful traces declared grounded answers and included citations. Only the system-prompt language rule changed for this comparison. The prompt hash changed as expected, but the English test still failed the selected criterion. The result therefore does not support the hypothesis that this prompt-only clarification is sufficient to fix the language behavior. This is a two-question check, not a statistically meaningful estimate of the change's general effect.

## Homework

- **Level completed:** Implementation, building on the Basic evaluation.
- **Results:** Twenty successful baseline responses were captured with the official Gemini index and original prompt. Across the 20 traces, total model-reported time was 86.2 seconds (4.31 seconds per question on average), with 405,451 input tokens and 6,909 output tokens. These totals describe this small, curated set only. The ratings were ○ 1, △ 16, × 3.
- **Observations:** The clearest systemic issue was language: the application returned Japanese for 17 of 19 English questions. The one-change comparison showed no correction for the English MCP question, while the Japanese control remained in Japanese. Retrieval, source attribution, and incompleteness issues also occurred. In particular, the official Japanese index describes 9 documents / 438 full-context pages, while the English Lecture 05 handout says 8 / 398; a production evaluation should pin the expected corpus version and reconcile these figures before scoring.
- **Service availability:** Gemini returned transient 503 errors during a few attempts. Failed attempts produced no answer trace and were not scored; the affected baseline questions were retried successfully.
- **Questions:** Which English-language index version should be used when the student-facing course materials are English, and should the language preference be supplied explicitly to open-quri in addition to the message text?
