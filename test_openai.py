import os
from openai import OpenAI

# Load key
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # faster/cheaper model, still very good
        messages=[
            {"role": "system", "content": "You are a helpful assistant for mechanical engineering."},
            {"role": "user", "content": "Hello, can you confirm you are working?"}
        ]
    )
    print("✅ API call successful!")
    print("AI Response:", response.choices[0].message.content)
except Exception as e:
    print("❌ Error:", e)
