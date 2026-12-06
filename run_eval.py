import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load GEMINI_API_KEY from .env if present (does not overwrite existing system env vars)
load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it to a .env file or set it as an environment variable."
    )

MODEL_NAME = "gemini-3.5-flash-lite"
INPUT_FILE = Path("data") / "abstracts.json"
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

ALLOWED_CONFLICT_TYPES = [
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
]

# JSON Schema to guarantee valid JSON with the exact required keys
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "conflicting_claim": {
            "type": "string",
            "description": "The main claim on which the two papers disagree.",
        },
        "conflict_type": {
            "type": "string",
            "enum": ALLOWED_CONFLICT_TYPES,
            "description": "One of the six allowed scientific conflict categories.",
        },
        "explanation": {
            "type": "string",
            "description": "Two to four sentences explaining the disagreement.",
        },
    },
    "required": ["conflicting_claim", "conflict_type", "explanation"],
}

client = genai.Client()


def build_zero_shot_prompt(pair: dict) -> str:
    return f"""Compare the two scientific paper abstracts below and identify the scientific conflict between them.

Paper A ({pair["paper_a_title"]}):
\"\"\"{pair["paper_a_text"]}\"\"\"

Paper B ({pair["paper_b_title"]}):
\"\"\"{pair["paper_b_text"]}\"\"\"

Return a JSON object with:
- "conflicting_claim": the main claim on which the papers disagree
- "conflict_type": one of {ALLOWED_CONFLICT_TYPES}
- "explanation": two to four sentences explaining the disagreement
"""


def build_structured_few_shot_prompt(pair: dict) -> str:
    return f"""You are a scientific literature analyst tasked with identifying and classifying conflicts between two research papers.

Allowed conflict_type categories and definitions:
- "contradictory_results": The studies report opposing findings for the same question.
- "methodological_disagreement": Differences in methods, data, or experimental setups lead to different conclusions.
- "replication_failure": A later study cannot reproduce a result reported by an earlier study.
- "definition_scope_mismatch": The apparent conflict may come from different definitions, populations, or conditions.
- "effect_size_disagreement": Both studies find an effect in the same direction but estimate very different magnitudes.
- "outdated_information": A claim from an earlier paper is challenged by more recent evidence.

Worked Example:
Paper A: "We test Drug X in a clinical trial of 200 patients and find that it reduces blood pressure by 15 mmHg compared to placebo."
Paper B: "We repeat the clinical trial of Drug X using the same dosage and protocol across 1,000 patients and find no statistically significant reduction in blood pressure compared to placebo."
Output JSON:
{{
  "conflicting_claim": "Drug X significantly reduces blood pressure compared to placebo.",
  "conflict_type": "replication_failure",
  "explanation": "Paper A reports a 15 mmHg reduction in blood pressure from Drug X in a 200-patient trial. Paper B repeats the same dosage and protocol in a larger 1,000-patient trial and fails to reproduce any statistically significant benefit. Because Paper B directly re-tests Paper A's setup and cannot replicate the finding, this is a replication failure."
}}

Now analyze the following two papers carefully:
Step 1: Identify Paper A's core claim and method from its abstract.
Step 2: Identify Paper B's core claim and method from its abstract.
Step 3: Determine how and why they disagree, using ONLY information supported by the two abstracts.
Step 4: Output a JSON object with the keys "conflicting_claim", "conflict_type", and "explanation" (two to four sentences).

Paper A ({pair["paper_a_title"]}):
\"\"\"{pair["paper_a_text"]}\"\"\"

Paper B ({pair["paper_b_title"]}):
\"\"\"{pair["paper_b_text"]}\"\"\"
"""


STRATEGIES = {
    "zero_shot": build_zero_shot_prompt,
    "structured_few_shot": build_structured_few_shot_prompt,
}


def run_prompt(prompt: str) -> dict:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.0,
            response_mime_type="application/json",
            response_json_schema=RESPONSE_SCHEMA,
        ),
    )
    return json.loads(response.text)


def main() -> None:
    pairs = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    all_results = []

    for pair in pairs:
        pair_id = pair["pair_id"]
        for strategy_name, prompt_fn in STRATEGIES.items():
            print(f"Running {pair_id} | {strategy_name}...")
            prompt = prompt_fn(pair)
            output = run_prompt(prompt)

            record = {
                "pair_id": pair_id,
                "strategy": strategy_name,
                "model": MODEL_NAME,
                "output": output,
            }
            all_results.append(record)

            out_path = OUTPUT_DIR / f"{pair_id}_{strategy_name}.json"
            out_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
            print(f"  -> conflict_type: {output['conflict_type']}")

    summary_path = OUTPUT_DIR / "all_results.json"
    summary_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    print(f"\nDone! Saved {len(all_results)} outputs to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()