
import requests


# ==========================================
# 1. OLLAMA CONFIGURATION
# ==========================================

OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL_NAME = "qwen2.5:3b"


# ==========================================
# 2. SEND MESSAGE TO OLLAMA
# ==========================================

def ask_ollama(prompt, system_prompt=None):
    """
    Send a prompt to the local Ollama model
    and return its generated response.
    """

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to Ollama.")
        print("Please make sure Ollama is running.")
        return None

    except requests.exceptions.Timeout:
        print("Error: Ollama request timed out.")
        return None

    except requests.exceptions.RequestException as error:
        print("Ollama API error:", error)
        return None

    except (KeyError, ValueError):
        print("Error: Unexpected response from Ollama.")
        return None


# ==========================================
# 3. TEST OLLAMA CONNECTION
# ==========================================

if __name__ == "__main__":

    print("========================================")
    print("       OLLAMA CONNECTION TEST")
    print("========================================")

    print("Model:", MODEL_NAME)
    print("Sending prompt to Ollama...")

    prompt = """
    Explain what an AI Job Hunting Agent does.

    Give me 3 main functions using simple language.
    """

    response = ask_ollama(prompt)

    if response:
        print("\nAI Response:")
        print("----------------------------------------")
        print(response)
        print("----------------------------------------")
        print("Ollama integration successful!")
    else:
        print("\nOllama integration failed.")
