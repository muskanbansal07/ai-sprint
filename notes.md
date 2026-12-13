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

