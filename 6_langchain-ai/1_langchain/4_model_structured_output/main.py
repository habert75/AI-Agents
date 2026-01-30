from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from dotenv import load_dotenv

load_dotenv()


# model
llm = ChatOpenAI(model="gpt-5-nano")

# model
llm2 = ChatOllama(
    # model="all-minilm:l6-v2",
    model="mistral:latest",
    temperature=0,
)


class Movie(BaseModel):
    """A movie with details."""

    title: str = Field(..., description="The title of the movie")
    year: int = Field(..., description="The year the movie was released")
    director: str = Field(..., description="The director of the movie")
    rating: float = Field(..., description="The movie's rating out of 10")


llm_with_structure = llm.with_structured_output(Movie)
response = llm_with_structure.invoke("Provide details about the movie Inception")
print("--- GPT-5-nano Response ---")
print(response)

llm2_with_structure = llm2.with_structured_output(Movie)
response = llm2_with_structure.invoke("Provide details about the serie Breaking Bad")
print("--- Ollama Response ---")
print(response.model_dump_json())
