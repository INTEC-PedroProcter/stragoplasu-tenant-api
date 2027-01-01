from enum import StrEnum


class OrganizationPermission(StrEnum):
    CREATE = "organization:create"
    VIEW = "organization:view"
    LIST = "organization:list"
    UPDATE = "organization:update"
