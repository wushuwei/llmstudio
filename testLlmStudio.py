from openai import OpenAI

# Point the client to your local server
client = OpenAI(base_url="http://192.168.2.64:1234/v1", api_key="not-needed")

# Send a simple test prompt
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",  # replace with your model name if required
    messages=[{"role": "user", "content": "Hello, where is the capital of canada?"}],
)

print(response.choices[0].message.content)