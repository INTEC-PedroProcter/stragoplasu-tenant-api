class IdentityProviderError(Exception):
    pass


class IdentityAlreadyExistsError(IdentityProviderError):
    pass


class IdentityNotFoundError(IdentityProviderError):
    pass
