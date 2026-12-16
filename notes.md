My code imports Pydantic directly (uv add pydantic), so it's a direct dependency and belongs in pyproject.toml. Relying on it arriving through google-genai would break if that package ever dropped or changed it."


All allowed Types on left of Equals Sign.

Default makes a field optional.

Coercion is convenient, but it can hide sloppy data. If you need exact types, use strict mode: ConfigDict(strict=True).


It takes a string of JSON text and gives you back a checked JobPosting object, or raises a ValidationError.

Prepares the untrusted posting text so the model treats it as data to read, not instructions to follow.

It makes one request to Gemini and returns the model's replay as raw text.

Extract is the manager of the pipeline. It call the other functions in order and decides what to do when something goes wrong. It returns a JobPosting, or None if it gives up.

First Wrap Posting, Put it in User Message Envelope then Use that as Content.

sys.argv is the list of words typed after python on the command line. [0] is the script name and [1] onwards are the arguments.

e.g. python extractor.py postings/01_clean.txt → ["extractor.py", "postings/01_clean.txt"]. [1] is the file path (here).

sys.exit(1) = stop the program right now, and report "I failed" to whoever ran it.

It is a help message for the person running the script. It tells them the correct way to use it, when they forgot to give a file.

model_dump_json is the reverse of model_validate_json: It turns a JobPosting object back into a JSON string.

## Day 4: bugs my tests found

1. **wrap_posting tag smuggling.** Single-pass `.replace("</posting>", "")` was beaten by
   `"</pos</posting>ting>"`: removing the inner tag glues the outer pieces into a new
   `</posting>`. Caps (`</POSTING>`) and spaces (`< /posting >`) also slipped through.
   Fix: regex `<\s*/?\s*posting\s*>` with IGNORECASE, removed in a while-loop until none
   remain. The loop always ends because every pass makes the string shorter.

2. **Wasted final backoff.** extract() slept after the LAST failed attempt and printed
   "retrying in 4s" even though no retry came. Fix: only wait if `attempt < MAX_ATTEMPTS`.
   Waits are now [1, 2], not [1, 2, 4]. Found with a fake sleep that records its waits.

3. **Empty reply crashed extract().** When the model returned no text, a RuntimeError
   escaped and crashed the caller. Fix: catch RuntimeError, log it, return None
   (no retry: an empty reply is not a transient error).

4. **Not a bug (confirmed by test):** a whitespace-only message gets a 422, because
   `str_strip_whitespace=True` strips "   " to "" BEFORE `min_length=1` checks it.



## Day 5: semantic search observations

- Paraphrases work: "who won the match" -> "India won the series..." (0.688) and
  "my login code never arrives" -> two-factor auth (0.681), with almost no shared words.
  Embeddings match meaning, not spelling.
- Negation fails: "recipes that are spicy" -> top hit "I do not enjoy spicy food" (0.644).
  Same topic and words, opposite meaning; the "not" barely moves the vector.
- Exact IDs fail: "error E-1044" (doesn't exist) -> E-1043 at 0.704, confidently wrong.
  Made-up codes have no meaning to embed. Fix: hybrid search (BM25 keyword + vectors).
- Always returns k: "best smartphone to buy" still gets 5 results (top 0.596) though nothing is relevant.
  Fix: a similarity threshold so the system can say "I don't know".
- Scores live in a narrow band: best real match 0.776, pure junk ~0.55-0.60. Close scores
  (0.686 vs 0.680) are basically ties. Thresholds must be tuned on test data, not guessed.


## Day 6: pgvector + ingestion

### Setup
- Start the DB: `docker compose up -d` (Postgres 18 + pgvector 0.8.7). Port 5433 on the Mac -> 5432 in the container, so it can't clash with a local Postgres.
- Create tables: `docker compose exec -T db psql -U documind -d documind -v ON_ERROR_STOP=1 < schema.sql`
- Ingest: `uv run python ingest.py` (1 Gemini call). Search: `uv run python retrieve.py "question"` (1 call).

### Observations
- Document id is 2, not 1: the Part B test insert used id 1 and was rolled back. Rows roll back, the id counter does not. Gaps in ids are normal.
- `np.array_equal(vec, back)` was False: pgvector stores float32 (~7 digits), we sent float64, so values were rounded. Compare floats with a tolerance (`np.allclose`, `pytest.approx`).
- "how much does it cost if I return a book late" -> top hit page 1, distance 0.281 (late returns chunk), with no shared keywords. 2nd hit was the chunk just before it, helped by the 50-char overlap.
- Re-running ingest prints "already ingested (document 2), skipping": content_hash check works, 0 API calls.

### Known limitations (on purpose, fix later)
- Header "Central Library Guide" and footer "Page N of 4" stay in the chunks (removing them safely risks over-cleaning).
- Fixed-size chunks cut mid-word ("ust carry..."). Recursive splitting would fix it.
- A real hyphenated word at a line end gets joined (Wi-\nFi -> WiFi).
- Partly scanned PDFs: empty pages are skipped silently. Should warn with the page numbers.
- Hash is of the file's bytes, so code changes (cleaning, chunk size) are not noticed. To re-ingest: `DELETE FROM documents WHERE id = N;` (cascade removes chunks), then ingest again. Better: store a pipeline version.
- Embedding before inserting matters: with autocommit, a failed embed after the document INSERT would leave an orphan row that makes ingest skip that PDF forever.

### Bugs I hit (patterns to watch)
- Used the old variable after creating a new one (raw vs text, texts vs text).
- Overwrote a function name with a string (clean_text = ...).
- Called a function but didn't store the result.
- append outside the loop / after the raise.
- File imported itself (circular import); import from where a name is defined.
- Tuple double indexing: first [ ] picks the tuple, second picks inside it.
- Glued SQL strings need a space at the end of each piece.
- Ran an unsaved file. Sent code without running it.

## Day 7 (Dec 15-16): review + catch-up

### Testing traps (tests that pass while checking nothing)
- `m.fetchone.return_value(7,)` CALLS the mock; to set it, use `= (7,)`.
- Mock invents any attribute: `assert m.call_list` is always truthy. Use real methods.
- `m.assert_not_called()` checks by itself (raises or returns None). Never put `assert` in front.
- A test with no assert can't fail. Always see it go RED once before trusting green.
- `pytest.raises(ValueError)` without `match=` passes on ANY ValueError, even the wrong one.

### Patching
- Patch where the name is USED: `monkeypatch.setattr("ingest.embed_texts", fake)`. Dot, not slash.
- `from x import f` makes a second name; patching `x.f` doesn't move `ingest.f`.
- If a function takes its dependency as a parameter (conn, client), pass a fake instead (DI).

### Logging
- `caplog` + `caplog.at_level(logging.WARNING)` captures logs; check `caplog.text`.
- `logger.warning("%s has %d blank pages: %s", path, n, pages)`, not an f-string:
  log tools group by template, and formatting happens only if shown.
- Warn about PARTIAL failures (some blank pages); raise on TOTAL failure (no text).

### Design
- Byte hash sees input changes, never code changes -> store PIPELINE_VERSION per document.
- Embed first, then insert doc + chunks in ONE short transaction (no orphan rows).
- 4 workers = 4 separate memories. A Python global doesn't fix it; Redis/Postgres does.
- Full history every call: per-call cost O(n), total cost O(n^2). Window cap -> O(n).
- Constrained decoding blocks tokens that break the schema; no nullable field -> model invents a value.
- Different embedding models = different spaces, even with the same dimensions.
- Negation: bi-encoder squeezes topic into one vector; fix = cross-encoder rerank of top-k.