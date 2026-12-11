# My code imports Pydantic directly (uv add pydantic), so it's a direct dependency and belongs in pyproject.toml. Relying on it arriving through google-genai would break if that package ever dropped or changed it."


# All allowed Types on left of Equals Sign.
# Default makes a field optional.
# Coercion is convenient, but it can hide sloppy data. If you need exact types, use strict mode: ConfigDict(strict=True).


# It takes a string of JSON text and gives you back a checked JobPosting object, or raises a ValidationError.

# Prepares the untrusted posting text so the model treats it as data to read, not instructions to follow.

# It makes one request to Gemini and returns the model's replay as raw text.

# Extract is the manager of the pipeline. It call the other functions in order and decides what to do when something goes wrong. It returns a JobPosting, or None if it gives up.
# First Wrap Posting, Put it in User Message Envelope then Use that as Content.

# sys.argv is the list of words typed after python on the command line. [0] is the script name and [1] onwards are the arguments.
# e.g. python extractor.py postings/01_clean.txt → ["extractor.py", "postings/01_clean.txt"]. [1] is the file path (here).
# sys.exit(1) = stop the program right now, and report "I failed" to whoever ran it.

# It is a help message for the person running the script. It tells them the correct way to use it, when they forgot to give a file.

# model_dump_json is the reverse of model_validate_json: It turns a JobPosting object back into a JSON string.