from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Password hashing
bcrypt = Bcrypt()

# Rate limiting
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per minute"]
)