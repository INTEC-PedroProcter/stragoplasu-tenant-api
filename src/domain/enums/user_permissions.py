from enum import StrEnum


class UserPermission(StrEnum):
    CREATE = "user:create"
    VIEW = "user:view"
    LIST = "user:list"
    UPDATE = "user:update"
    DELETE = "user:delete"
