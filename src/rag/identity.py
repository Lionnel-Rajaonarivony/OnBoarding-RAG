"""Who is asking: the identity that conversations belong to.

There is no login in this prototype. Each browser is one user, identified by a random token in an
HttpOnly cookie that this middleware issues on the first API call. The database keeps only the
token's SHA-256 hash, as `users.identity = "browser:<hash>"`, so a database leak doesn't reveal
usable tokens. Clearing the browser's cookies, or using another browser, starts a new history.

When the assistant moves to the company platform, replace `identity_of()` to return the platform's
user id (for example "platform:<id>", read from its session or token) and drop the middleware.
Nothing else changes: conversations are tied to `users.id`, not to the cookie.
"""
import hashlib
import secrets

from starlette.requests import Request

COOKIE = "dla_uid"
COOKIE_MAX_AGE = 400 * 24 * 3600        # the longest lifetime browsers accept (Chrome caps at 400 days)
_TOKEN_CHARS = 43                       # secrets.token_urlsafe(32)


def _valid(token: str | None) -> bool:
    return bool(token) and len(token) == _TOKEN_CHARS and token.replace("-", "").replace("_", "").isalnum()


def identity_of(request: Request) -> str:
    """Stable identity of the requester (set up by BrowserIdentityMiddleware)."""
    token = request.cookies.get(COOKIE)
    if not _valid(token):
        token = request.scope.get("state", {}).get("identity_token")
    if not _valid(token):                  # only if the middleware isn't installed
        raise RuntimeError("no browser identity: BrowserIdentityMiddleware must wrap the API")
    return "browser:" + hashlib.sha256(token.encode()).hexdigest()


class BrowserIdentityMiddleware:
    """Pure ASGI (not BaseHTTPMiddleware, which interferes with streaming responses and with
    disconnect detection in /api/ask/stream): adds a Set-Cookie header to an /api/ response when
    the request has no valid identity cookie. No database write happens here; a user row is made
    only when the identity is first used for a conversation."""

    def __init__(self, app, path_prefix: str = "/api/"):
        self.app = app
        self.prefix = path_prefix

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith(self.prefix) \
                or _valid(Request(scope).cookies.get(COOKIE)):
            await self.app(scope, receive, send)
            return
        token = secrets.token_urlsafe(32)
        scope.setdefault("state", {})["identity_token"] = token
        secure = "; Secure" if scope.get("scheme") == "https" else ""
        cookie = (f"{COOKIE}={token}; Path=/; Max-Age={COOKIE_MAX_AGE}; HttpOnly; "
                  f"SameSite=Lax{secure}").encode("latin-1")

        async def send_with_cookie(message):
            if message["type"] == "http.response.start":
                message = {**message, "headers": [*message.get("headers", []), (b"set-cookie", cookie)]}
            await send(message)

        await self.app(scope, receive, send_with_cookie)
