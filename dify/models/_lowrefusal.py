from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from dify_plugin.errors.model import CredentialsValidateFailedError

API_BASE = "https://lowrefusal.com/v1"


class RejectRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_key(credentials: dict) -> None:
    key = credentials.get("api_key", "").strip()
    if not key or any(char.isspace() for char in key):
        raise CredentialsValidateFailedError("Enter a LowRefusal API key.")
    request = Request(f"{API_BASE}/me", headers={"Authorization": f"Bearer {key}"})
    try:
        with build_opener(RejectRedirect()).open(request, timeout=10):
            return
    except HTTPError as error:
        if error.code == 401:
            message = "This LowRefusal API key is invalid, disabled, or expired."
        elif error.code == 403:
            message = "This Dify server is outside the API key's allowed IP range."
        else:
            message = f"LowRefusal could not verify the key (HTTP {error.code})."
    except (URLError, TimeoutError):
        message = "Dify could not reach the LowRefusal API."
    raise CredentialsValidateFailedError(message)
