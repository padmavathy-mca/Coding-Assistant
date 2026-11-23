from typing import TypedDict


class DevPilotState(TypedDict):

    user_request: str
    language: str

    plan: str
    code: str

    review: str
    is_approved: bool

    retry_count: int
    max_retries: int