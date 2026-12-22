
from google import genai
from google.genai import types

from config import GEMINI_API_KEY

DEFAULT_MODEL = "gemini-3.5-flash-lite"
_client = None


def get_client():
    global _client
    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key not found. Add GEMINI_API_KEY to .env.")
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate_content(prompt, model=DEFAULT_MODEL, temperature=0.7, top_p=0.95, max_output_tokens=1024):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    response = get_client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=float(temperature),
            top_p=float(top_p),
            max_output_tokens=int(max_output_tokens),
        ),
    )
    return (response.text or "").strip()


def improve_prompt(user_prompt):
    instruction = f"""
    You are an expert Prompt Engineer.
    Follow these rules:
    1. Preserve the original user's intention.
    2. Make instructions clear and specific.
    3. Add a suitable role when useful.
    4. Include relevant context when possible.
    5. Specify a useful output format.
    6. Do not invent facts or requirements.
    7. Return only the improved prompt.
    8. Do not answer the original question.
    Original User Prompt:
    {user_prompt}
    """
    try:
        return generate_content(instruction)
    except Exception as error:
        return f"Error improving prompt: {error}"


def evaluate_prompt_response(prompt, response):
    instruction = f"""
    Evaluate the following AI response against the prompt.
    Return concise, practical feedback in this exact structure:
    Overall Score: <0-10>
    Relevance:
    Clarity:
    Completeness:
    Instruction Following:
    Strengths:
    Improvements:

    Prompt:
    {prompt}

    Response:
    {response}
    """
    try:
        return generate_content(instruction, temperature=0.2, top_p=0.9, max_output_tokens=700)
    except Exception as error:
        return f"Error evaluating response: {error}"


if __name__ == "__main__":
    test_prompt = "Explain Machine Learning in simple words."

    improved = improve_prompt(test_prompt)

    print("\nOriginal Prompt:")
    print(test_prompt)

    print("\nImproved Prompt:")
    print(improved)
