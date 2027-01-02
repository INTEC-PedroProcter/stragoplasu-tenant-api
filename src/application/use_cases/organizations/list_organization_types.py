from collections.abc import Callable

from application.interfaces import UnitOfWork
from domain.entities import OrganizationType


class ListOrganizationTypesUseCase:
    def __init__(self, uow_factory: Callable[[], UnitOfWork]):
        self.uow_factory = uow_factory

    def execute(self) -> list[OrganizationType]:
        with self.uow_factory() as uow:
            return uow.organizations.list_types()
