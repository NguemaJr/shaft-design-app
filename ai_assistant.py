# ai_assistant.py
"""
Simple AI assistant skeleton.
Set OPENAI_API_KEY env var and install openai to enable remote calls.
Logs prompts & responses locally to prompt_log.json and prompt_log.csv.
"""

import json, csv, os
from datetime import datetime
import os

LOG_JSON = "prompt_log.json"
LOG_CSV = "prompt_log.csv"

def ensure_logs():
    if not os.path.exists(LOG_JSON):
        with open(LOG_JSON, "w", encoding='utf-8') as f:
            json.dump([], f, indent=2)
    if not os.path.exists(LOG_CSV):
        with open(LOG_CSV, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp_utc", "prompt", "response_summary"])

def log(prompt, response):
    ensure_logs()
    ts = datetime.utcnow().isoformat()
    with open(LOG_JSON, "r+", encoding='utf-8') as f:
        data = json.load(f)
        data.append({"timestamp": ts, "prompt": prompt, "response": response})
        f.seek(0); json.dump(data, f, indent=2); f.truncate()
    with open(LOG_CSV, "a", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([ts, prompt.replace("\n"," "), response[:300].replace("\n"," ")])

def explain_equation_prompt(equation, variables, audience="3rd-year mechanical engineering student"):
    prompt = f"""Explain the equation to a {audience}:\nEquation: {equation}\nVariables:\n{variables}\nInclude: intuition, short derivation, example."""
    return prompt

# Placeholder call — to enable real calls replace with OpenAI API usage
def call_llm(prompt, use_openai=False, openai_model="gpt-5-thinking-mini"):
    if use_openai:
        try:
            import openai
            openai.api_key = os.getenv("OPENAI_API_KEY")
            response = openai.ChatCompletion.create(
                model=openai_model,
                messages=[{"role":"user","content":prompt}],
                max_tokens=800
            )
            text = response.choices[0].message.content
        except Exception as e:
            text = f"[ERROR calling OpenAI] {e}"
    else:
        # stub response for offline development
        text = f"[STUB] Explanation stub for: {prompt[:200].strip()}..."
    log(prompt, text)
    return text
