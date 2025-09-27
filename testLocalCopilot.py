import os
import subprocess
from pathlib import Path
from openai import OpenAI

# Connect to your LM Studio server
client = OpenAI(
    base_url="http://192.168.2.64:1234/v1",
    api_key="not-needed"
)

SYSTEM_PROMPT = """You are a local developer assistant.
You can:
- Suggest shell commands
- Edit files in the current folder
- Generate or analyze code
When editing files, output in this format:

<edit filename="example.py">
# new file contents here
</edit>

When suggesting commands, output only the command.
"""

class LocalDevAgent:
    def __init__(self, model="local-model"):
        self.model = model
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def ask(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(
            model=self.model,
            messages=self.history,
            temperature=0.3,
        )
        reply = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def run_command(self, command: str) -> str:
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            return result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
        except Exception as e:
            return f"Execution failed: {e}"

    def apply_edit(self, reply: str) -> str:
        """Look for <edit filename="..."> blocks and write them to disk."""
        if "<edit" not in reply:
            return "No edit block found."

        import re
        pattern = r'<edit filename="([^"]+)">\n(.*?)\n</edit>'
        matches = re.findall(pattern, reply, re.DOTALL)

        outputs = []
        for filename, content in matches:
            path = Path(filename)
            path.write_text(content, encoding="utf-8")
            outputs.append(f"Updated {filename} ({len(content.splitlines())} lines)")
        return "\n".join(outputs)


if __name__ == "__main__":
    agent = LocalDevAgent(model="openai/gpt-oss-20")

    print("Local Dev Agent ready. Type 'quit' to exit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() in {"quit", "exit"}:
            break

        reply = agent.ask(user_input)
        print("Agent:", reply)

        # If the reply looks like a command, run it
        if reply.startswith(("ls", "git", "python", "echo", "cat")):
            output = agent.run_command(reply)
            print("Command output:\n", output)

        # If the reply contains an edit block, apply it
        if "<edit" in reply:
            result = agent.apply_edit(reply)
            print(result)