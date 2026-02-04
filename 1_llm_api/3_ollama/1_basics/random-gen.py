from ollama import chat
from ollama import ChatResponse
from pprint import pprint


response: ChatResponse = chat(
    model="mistral",
    messages=[
        {
            "role": "system",
            "content": "You are an AI assistant.",
        },
        {
            "role": "user",
            "content": "Who is Donald Trump?.",
        },
    ],
)

print("--- Response text: ---")
print(response.message.content)