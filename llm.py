import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

def ask_llm(prompt):
    client = genai.Client(http_options=types.HttpOptions(timeout=30_000))
    try:
        return client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=prompt).text
    except (errors.ServerError, httpx.TimeoutException) as error:
        raise TimeoutError("model busy or too slow") from error
    except errors.ClientError as error:
        if error.code == 429:
            raise TimeoutError("rate limit reached") from error
        raise