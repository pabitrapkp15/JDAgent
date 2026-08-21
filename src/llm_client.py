"""Centralized, non-streaming LLM client for the JD Agent (Azure OpenAI v1)."""

import os

from dotenv import find_dotenv, load_dotenv
from openai import OpenAI


load_dotenv(find_dotenv())


def call_claude(system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
    """Return the model's text response for one system and user prompt pair."""
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing AZURE_OPENAI_API_KEY. Check your .env file.")

    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    if not endpoint:
        raise RuntimeError("Missing AZURE_OPENAI_ENDPOINT. Check your .env file.")

    deployment_name = os.environ.get("AZURE_OPENAI_DEPLOYMENT")
    if not deployment_name:
        raise RuntimeError("Missing AZURE_OPENAI_DEPLOYMENT. Check your .env file.")

    try:
        client = OpenAI(api_key=api_key, base_url=endpoint)
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as error:
        print(f"[llm_client error] {error}")
        raise
