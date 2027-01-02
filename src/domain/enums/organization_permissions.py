from enum import StrEnum


class OrganizationPermission(StrEnum):
    CREATE = "organization:create"
    VIEW = "organization:view"
    LIST = "organization:list"
    UPDATE = "organization:update"
    ADD_USER = "organization:add_user"
    REMOVE_USER = "organization:remove_user"
    DELETE = "organization:delete"
