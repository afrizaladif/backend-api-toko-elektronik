from flasgger import Swagger

SWAGGER_TEMPLATE_FILE = "docs/openapi.yaml"

SWAGGER_CONFIG = {
    "openapi": "3.0.3",
    "specs_route": "/apidocs/",
    "specs": [
        {
            "endpoint": "apispec_1",
            "route": "/apispec_1.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
}

DOCS_CONTENT_SECURITY_POLICY = {
    "default-src": "'self'",
    "img-src": "'self' data:",
    "script-src": "'self' 'unsafe-inline'",
    "style-src": "'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src": "'self' data: https://fonts.gstatic.com",
}

DOCS_ENDPOINTS = (
    "flasgger.apidocs",
    "flasgger.<lambda>",
)


def init_swagger(app):
    return Swagger(
        app,
        config=SWAGGER_CONFIG,
        template_file=SWAGGER_TEMPLATE_FILE,
        parse=False,
        merge=True,
    )


def apply_docs_security(app):
    for endpoint in DOCS_ENDPOINTS:
        view = app.view_functions.get(endpoint)

        if view is not None:
            view.talisman_view_options = {
                "content_security_policy": DOCS_CONTENT_SECURITY_POLICY
            }
