import os
import json
from pathlib import Path
from openai import OpenAI

# Initialize client using environment variable for security
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_is_insights(text: str) -> dict:
    """
    Extracts structured Information Systems and Business Transformation
    indicators from unstructured text using schema-constrained JSON output.
    """
    system_prompt = """
    You are an Information Systems research assistant.
    Extract structured data from the provided text into valid JSON with these exact keys:
    - organization_or_study: string
    - sector: string
    - ai_adoption_stage: one of (Exploratory | Pilot | Scaling | Mature)
    - key_enablers: list of strings
    - governance_risks: list of strings
    - business_value_metrics: list of strings
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ],
        temperature=0.2
    )
    return json.loads(response.choices[0].message.content)

def run_pipeline(input_dir="data/sample_reports", output_file="outputs/results.json"):
    results = []
    input_path = Path(input_dir)

    if not input_path.exists():
        print(f"Input directory '{input_dir}' not found.")
        return

    for file_path in sorted(input_path.glob("*.txt")):
        content = file_path.read_text(encoding="utf-8")
        insight = extract_is_insights(content)
        insight["source_file"] = file_path.name
        results.append(insight)
        print(f"Processed: {file_path.name}")

    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    Path(output_file).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved structured research output to {output_file}")

if __name__ == "__main__":
    run_pipeline()
