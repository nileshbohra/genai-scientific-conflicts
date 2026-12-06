# Assignment 1: Detecting Scientific Conflicts with Prompting

This repository contains the gold-label dataset, paper abstracts, full PDFs, and prompting evaluation script for detecting scientific conflicts across three Computer Science paper pairs using the Google Gemini API (`gemini-3.5-flash-lite`).

## Repository Structure

```text
genai-scientific-conflicts/
├── README.md                 # Setup and reproduction instructions
├── requirements.txt          # Python dependencies
├── .env.example              # Template showing the required API key variable name
├── .gitignore                # Excludes .env, .venv/, and __pycache__/
├── run_eval.py               # Runs both prompting strategies and saves JSON outputs
├── data/
│   └── abstracts.json        # Verbatim abstracts for all three paper pairs
├── gold_labels/
│   ├── bohra-pair1.json      # He et al. (2017) vs. Rendle et al. (2020)
│   ├── bohra-pair2.json      # Kaplan et al. (2020) vs. Hoffmann et al. (2022)
│   └── bohra-pair3.json      # Dwivedi & Bresson (2021) vs. Ying et al. (2021)
├── papers/                   # Full PDFs of all six papers (for verification and Assignment 2)
└── outputs/                  # Saved JSON outputs from both prompting strategies
```

## Prerequisites

1. **Python 3.10 or newer**
2. **A Google Gemini API Key** (free tier available):
   - Go to [Google AI Studio](https://aistudio.google.com), sign in with a Google account, open **API Keys**, and create/copy an API key.

## Setup Instructions (Cross-Platform)

### 1. Create and Activate a Virtual Environment

- **Windows (PowerShell):**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux (bash/zsh):**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Your Gemini API Key (`GEMINI_API_KEY`)

The evaluation script (`run_eval.py`) reads your API key from an environment variable named **`GEMINI_API_KEY`**. You can provide it using **either** method below:

- **Option A — Using a `.env` file (recommended, works identically on all OSes):**
  1. Copy `.env.example` to a new file named `.env` in the project root.
  2. Replace `your_gemini_api_key_here` with your real key (no quotes or spaces):
     ```text
     GEMINI_API_KEY=your_actual_api_key
     ```
- **Option B — Setting a terminal environment variable:**
  - **Windows (PowerShell):**
    ```powershell
    $env:GEMINI_API_KEY="your_actual_api_key"
    ```
  - **macOS / Linux:**
    ```bash
    export GEMINI_API_KEY="your_actual_api_key"
    ```

*(Note: `run_eval.py` uses `python-dotenv`, so if `GEMINI_API_KEY` is already set in your system environment, it will be used directly without requiring a `.env` file.)*

## Reproducing the JSON Outputs

Run the evaluation script from the repository root:

```bash
python run_eval.py
```

### What This Script Does
- Reads the fixed abstracts from `data/abstracts.json`.
- Evaluates all three paper pairs using two prompting strategies:
  1. **`zero_shot`**: Direct instruction listing the allowed `conflict_type` labels.
  2. **`structured_few_shot`**: Includes category definitions, one out-of-domain worked example, and step-by-step comparison instructions.
- Enforces valid JSON output using a JSON Schema (`conflicting_claim`, `conflict_type`, `explanation`) with `temperature=0.0` for reproducibility.
- Saves individual outputs (`outputs/<pair_id>_<strategy>.json`) and a combined file (`outputs/all_results.json`).