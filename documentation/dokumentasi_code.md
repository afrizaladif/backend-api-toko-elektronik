**1. Rate limit login dan register**

```
# REGISTER USER
@auth_bp.route("/register", methods=["POST"])
@limiter.limit("3 per minute")
def register_route():
return register()

# LOGIN USER
@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login_route():
return login()
```

**2. Implementasi CORS**

```
from flask_cors import CORS

def init_cors(app):
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://127.0.0.1:5000",
                    "http://localhost:5500"
                ],
                "methods": [
                    "GET",
                    "POST",
                    "PUT",
                    "PATCH",
                    "DELETE",
                    "OPTIONS"
                ],
                "allow_headers": [
                    "Content-Type",
                    "Authorization",
                    "X-API-Key",
                    "X-CORS-Test"
                ]
            }
        }
    )
```
