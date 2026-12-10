# Run: uv run python extractor.py postings/01_clean.txt

import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel, ValidationError, Field, ConfigDict


MAX_ATTEMPTS = 3
TEMPERATURE = 0.0

# All allowed Types on left of Equals Sign.
# Default makes a field optional.
# Coercion is convenient, but it can hide sloppy data. If you need exact types, use strict mode: ConfigDict(strict=True).
class JobPosting(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    company: str = Field(min_length=1)
    role: str = Field(min_length=1)
    location: str | None = None
    is_remote: bool | None = None
    stipend_per_month: int | None = Field(ge=0, default=None)
    skills: list[str] = []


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
