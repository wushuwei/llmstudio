from openai import OpenAI

# Point the client to your local LLM server
client = OpenAI(
    base_url="http://192.168.2.64:1234/v1",  # LM Studio usually exposes /v1
    api_key="not-needed"  # required param, but ignored locally
)

class LocalAgent:
    def __init__(self, model="local-model"):
        self.model = model
        self.history = []  # conversation memory

    def ask(self, user_input: str) -> str:
        # Add user message to history
        self.history.append({"role": "user", "content": user_input})

        # Query the local LLM
        response = client.chat.completions.create(
            model=self.model,
            messages=self.history,
            temperature=0.7,
        )

        # Extract assistant reply
        reply = response.choices[0].message.content
        self.history.append({"role": "assistant", "content": reply})
        return reply


if __name__ == "__main__":
    agent = LocalAgent(model="openai/gpt-oss-20")  # replace with your model name

    print("Local Agent ready. Type 'quit' to exit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() in {"quit", "exit"}:
            break
        reply = agent.ask(user_input)
        print("Agent:", reply)