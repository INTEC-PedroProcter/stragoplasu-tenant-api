from dataclasses import dataclass


@dataclass(frozen=True)
class CreateUserCommand:
    first_names: str
    last_names: str
    email: str
    password: str
