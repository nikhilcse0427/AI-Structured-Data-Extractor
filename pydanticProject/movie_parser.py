import os
import re
from typing import List, Literal

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

load_dotenv()


class Movie(BaseModel):
    movie_title: str = Field(description="Movie title")
    movie_genre: List[str] = Field(description="List of movie genres")
    year: int = Field(description="Release year")
    actors: List[str] = Field(description="List of actors")
    success: Literal["flop", "hit", "blockbuster"] = Field(
        description="Choose only one: flop, hit, blockbuster"
    )
    director: str = Field(description="Movie director")
    rating: float = Field(description="Movie rating out of 5")
    summary: str = Field(description="Brief summary of the movie")


_parser = PydanticOutputParser(pydantic_object=Movie)

_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an expert at converting unstructured movie descriptions into structured JSON.

Return ONLY a JSON object.
Do not include markdown.
Do not include explanations.
Do not include thinking, reasoning, or <think> tags.

{format_instructions}
""",
        ),
        (
            "human",
            "Convert the following movie description into JSON:\n\n{user_text}",
        ),
    ]
)

_model = None


def _get_model() -> ChatGroq:
    global _model
    if _model is None:
        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError(
                "GROQ_API_KEY is missing. Add it to your .env file."
            )
        _model = ChatGroq(
            model="qwen/qwen3-32b",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
            # Qwen3 emits <think>…</think> by default; hide it from the response.
            reasoning_format="hidden",
            reasoning_effort="none",
        )
    return _model


def _extract_json(content: str) -> str:
    """Strip reasoning tags / markdown and pull out the first JSON object."""
    cleaned = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL | re.IGNORECASE)
    cleaned = cleaned.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

    if cleaned.startswith("{") and cleaned.endswith("}"):
        return cleaned

    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        return match.group(0)
    return cleaned


def parse_movie_description(user_text: str) -> Movie:
    final_prompt = _prompt.invoke(
        {
            "format_instructions": _parser.get_format_instructions(),
            "user_text": user_text,
        }
    )
    response = _get_model().invoke(final_prompt)
    content = (
        response.content
        if isinstance(response.content, str)
        else str(response.content)
    )
    return _parser.parse(_extract_json(content))
