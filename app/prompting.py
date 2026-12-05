from pathlib import Path

SYSTEM_PROMPT_FILE = Path(__file__).parent / "prompts" / "system.txt"


def build_prompt(customer_system_prompt: str, history: list[dict], user_message: str) -> str:
    prompt = SYSTEM_PROMPT_FILE.read_text()
    prompt += "\nCustomer instructions: " + customer_system_prompt + "\n"
    for turn in history:
        prompt += "\n" + turn["role"].capitalize() + ": " + turn["content"]
    prompt += "\nUser: " + user_message + "\nAssistant:"
    return prompt
