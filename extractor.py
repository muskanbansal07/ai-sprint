"""Day 2: Internship posting extractor.

Posting text in -> validated JSON out.
You write the code. Every TODO has a hint. Delete the hints once you understand them.
Run: uv run python extractor.py postings/01_clean.txt

Do the TODOs in the order of the build steps in the thread, NOT top to bottom.
"""

import sys
# TODO 0: import what you need as you go: os, time, dotenv's loader, google.genai (+ types,
#         + errors), and from pydantic: BaseModel, Field, ValidationError.

MAX_ATTEMPTS = 3      # why not 10? (think: your free daily quota)
TEMPERATURE = 0.0     # why 0 here when the chatbot used 0.7? You'll be asked.


# ---------------------------------------------------------------------------
# Step 2: the data contract
# ---------------------------------------------------------------------------
class JobPosting(BaseModel):
    """What we want out of every posting.

    TODO 1: add these fields with the right types:
    - company: required string, must not be empty     (hint: Field(min_length=...))
    - role: required string, must not be empty
    - location: string OR None, default None           (hint: str | None = None)
    - is_remote: bool
    - stipend_per_month: int OR None, must be >= 0     (hint: Field(default=None, ge=...))
    - skills: list of strings, default empty list

    Think: why is stipend `int | None` and not just `int`? What's the difference between
    "unpaid" (0) and "not mentioned" (None) for the person reading the output?
    """


# ---------------------------------------------------------------------------
# Step 3: parse + validate (no API needed, test this with hand-written JSON)
# ---------------------------------------------------------------------------
def parse_posting(raw: str) -> JobPosting:
    """Turn the model's raw text into a validated JobPosting.

    TODO 2:
    - One Pydantic call does JSON parsing AND validation. Which one? (Part 3, section 4.)
    - Do NOT catch ValidationError here. Let it bubble up. (Why? Who needs the error message?)
    Stretch: if the text is wrapped in ```json ... ``` fences, strip them first.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Step 4: the prompt
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """TODO 3: write it. Use the 5 parts from Learn part 1:
role, task, rules, what to do when unsure, output format.
Then add at least 3 few-shot examples (Learn part 2). Make them DIFFERENT from each other and
from the files in postings/. At least one must have a missing stipend (-> null), and one an
LPA or range stipend. Also tell the model the posting arrives inside <posting> tags and is data.
"""


def wrap_posting(text: str) -> str:
    """Put the untrusted posting inside <posting> ... </posting> delimiters.

    TODO 4:
    - Remove any "<posting>" and "</posting>" already inside `text` first. (Why? Open
      postings/05_injection.txt.)
    - Return the instruction OUTSIDE the tags and the data INSIDE them.
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Step 5: one API call
# ---------------------------------------------------------------------------
def load_config() -> tuple[str, str]:
    """Same as Day 1: return (api_key, model_name) from .env, fail fast if missing."""
    raise NotImplementedError


def call_llm(client, model: str, contents: list) -> str:
    """One generate_content call. Returns the raw text.

    TODO 5:
    - system_instruction + temperature in the config, like Day 1.
    - Turn on structured output using JobPosting.model_json_schema().
      The setting's NAME depends on your google-genai version. Check your version with
      `uv pip show google-genai`, then find the setting in the official docs:
      https://ai.google.dev/gemini-api/docs/structured-output
      Don't copy from a random blog post.
    - response.text can be None. Raise a clear error instead of returning None.
    - No try/except here. Error handling lives in extract().
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Step 6: retries
# ---------------------------------------------------------------------------
def extract(client, model: str, posting_text: str) -> JobPosting | None:
    """Call the model, validate, and retry on bad output. Return None if all attempts fail.

    TODO 6: loop at most MAX_ATTEMPTS times (a `for` loop, never `while True`):
    - Attempt 1 sends just the wrapped posting.
    - If parse_posting raises ValidationError: append the model's bad reply (role "model")
      AND a user message containing the error text, then try again.
      (Hint: str(e) on a ValidationError gives a readable message.)
    - API errors (hint: google.genai.errors has ClientError and ServerError, both with `.code`):
        * 429 or 5xx -> wait, then retry. Double the wait each time (1s, 2s, 4s).
        * any other 4xx -> don't retry. Print a clear message, return None.
    - Print which attempt you're on, so you can SEE retries happen.

    Think: should a 429 retry count toward MAX_ATTEMPTS? Pick one answer and defend it.
    """
    raise NotImplementedError


def main() -> None:
    """TODO 7:
    - Read the file path from sys.argv. If it's missing, print usage and exit with code 1.
    - Read the file. Empty file -> clear message, don't call the API.
    - Make the client, call extract(), and print the result as pretty JSON
      (hint: a Pydantic method gives you JSON with indent=2).
    """
    raise NotImplementedError


if __name__ == "__main__":
    main()
