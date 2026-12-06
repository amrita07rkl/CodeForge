
import os
from dotenv import load_dotenv
from groq import Groq


# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)


def get_client():

    if not API_KEY:
        raise ValueError(
            "GROQ_API_KEY not found. Check your .env file."
        )

    return Groq(api_key=API_KEY)


def test_connection():

    client = get_client()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": (
                    "Reply with exactly: "
                    "CodeForge Groq connection successful!"
                )
            }
        ],
        temperature=0,
        max_completion_tokens=100,
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    try:
        result = test_connection()

        print("\nGroq API Connected Successfully!")
        print("Model:", MODEL)
        print("Response:", result)

    except Exception as error:
        print("\nGroq Connection Failed!")
        print("Error:", error)
