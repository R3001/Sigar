from dataclasses import dataclass

@dataclass
class User:

    user_id: int
    username: str | None
    first_name: str

    balance: int

    cigarette_type: str | None
    cigarettes_remaining: int

    total_smoked: int