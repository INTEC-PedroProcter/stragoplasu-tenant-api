from enum import StrEnum


class InstitutionPermission(StrEnum):
    CREATE = "institution:create"
    VIEW = "institution:view"
    LIST = "institution:list"
    UPDATE = "institution:update"