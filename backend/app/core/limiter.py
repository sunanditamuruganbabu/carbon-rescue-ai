"""
Shared rate limiter instance.

Pulled out of the coach router so every router can apply rate limits
without creating a circular import or each router instantiating its
own (and therefore non-shared) Limiter.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
