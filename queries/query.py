import os
from typing import Type, TypeVar

import requests
from dotenv import load_dotenv
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)
load_dotenv()

graphql_url = os.getenv("GRAPHQL_URL")
graphql_token = os.getenv("GRAPHQL_TOKEN")

if not graphql_url or not graphql_token:
    raise ValueError("GRAPHQL_URL y GRAPHQL_TOKEN son obligatorias.")

url = graphql_url

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {graphql_token}"
}


def make_query(query: str, variables: dict[str, str], model: Type[T]) -> T:
    try:
        response = requests.post(
            url,
            headers=headers,
            json={
                "query": query,
                "variables": variables
            })
        response.raise_for_status()
        return model.model_validate(response.json())
    except Exception as e:
        print(f"Error query: {query}")
        print(f"Error variables: {variables}")
        print(f"Error haciendo la consulta: {e}")
        raise
