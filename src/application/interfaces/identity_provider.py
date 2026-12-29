from abc import ABC, abstractmethod
from uuid import UUID


class IdentityProvider(ABC):
    @abstractmethod
    def create_user(
        self, first_name: str, last_name: str, email: str, password: str
    ) -> UUID:
        pass

    @abstractmethod
    def delete_user(self, user_id: str) -> None:
        pass
