import operator
from typing import Annotated, Literal, TypedDict


class State(TypedDict):
    user_input: str
    route: Literal["kql", "chat", "cribl"]
    output: str
    summary: str
    chat_history: Annotated[list[str], operator.add]
