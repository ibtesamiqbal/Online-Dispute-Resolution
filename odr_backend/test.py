import os
import requests, json

# Load from your .env (do not hardcode tokens)
API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN") or ""
MODEL = os.getenv("GEN_MODEL") or "tiiuae/falcon-7b-instruct"

prompt = "Explain the concept of intellectual property in simple terms."

url = f"https://api-inference.huggingface.co/models/{MODEL}"
headers = {"Authorization": f"Bearer {API_TOKEN}"}
payload = {"inputs": prompt, "parameters": {"max_new_tokens": 100}}

response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=300)

print("HTTP Status Code:", response.status_code)
print("Response Text:", response.text)

try:
    output = response.json()
    if isinstance(output, list) and output:
        print("Generated text:\n", output[0].get("generated_text"))
    else:
        print("No generated text returned:", output)
except ValueError:
    print("Response is not valid JSON:", response.text)
