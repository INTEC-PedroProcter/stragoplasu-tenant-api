class OrganizationNotFound(Exception):
    pass


class OrganizationTypeNotFound(Exception):
    pass


class UserOrganizationNotFound(Exception):
    pass

class OrganizationHasAssociatedUsers(Exception):
    pass

class OrganizationsNotInSameInstitution(Exception):
    pass

class OrganizationCannotBeItsOwnParent(Exception):
    pass
