import os
import sys
from pprint import pprint
from openai import OpenAI
import openai as openai_module
from dotenv import load_dotenv
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import requests

load_dotenv()


def make_client():
    """Create an OpenAI client.

    Priority:
    - If `OPENAI_API_KEY` is set, use the real OpenAI cloud (no base_url).
    - Else, use `LITELLM_BASE_URL` and `LITELLM_API_KEY` for a local litellm server.
    """
    # If the environment explicitly contains LITELLM settings, or nothing is set,
    # prefer connecting to a local litellm instance at localhost:4000.
    litellm_env_present = ("LITELLM_BASE_URL" in os.environ) or ("LITELLM_API_KEY" in os.environ)
    openai_env_present = "OPENAI_API_KEY" in os.environ

    if not litellm_env_present and openai_env_present:
        # User explicitly provided an OpenAI key and no litellm env vars — use cloud.
        return OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    # Use local litellm (either because env vars present or as the default preference)
    litellm_base = os.environ.get("LITELLM_BASE_URL", "http://localhost:4000")
    litellm_key = os.environ.get("LITELLM_API_KEY", "")
    # If an OpenAI key was provided we return an OpenAI client; otherwise
    # return a tuple indicating local litellm usage (handled via HTTP below).
    return (litellm_base, litellm_key) if not openai_env_present else OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


def check_health(base_url, timeout=2):
    """Try common health endpoints on the server and return (ok, url_or_error)."""
    candidates = ["/health", "/v1/health", "/"]
    for p in candidates:
        url = base_url.rstrip("/") + p
        try:
            req = Request(url, method="GET")
            with urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", None) or resp.getcode()
                if 200 <= int(status) < 400:
                    return True, url
        except HTTPError as he:
            # 401/403/404 are valid responses to show the server is reachable
            return False, f"HTTP {he.code} at {url}"
        except URLError as ue:
            last_err = str(ue)
            continue
    return False, last_err if 'last_err' in locals() else "no response"


client = make_client()

# Determine whether make_client returned a real OpenAI client (cloud)
# or a tuple (litellm_base, litellm_key) for local usage.
use_local = isinstance(client, tuple)

base = os.environ.get("LITELLM_BASE_URL") or "http://localhost:4000"
if use_local:
    litellm_base, litellm_key = client
    ok, info = check_health(litellm_base)
    print(f"Using local litellm endpoint: {litellm_base} (reachable: {ok}) -> {info}")
    if not ok:
        print("If the server is not running, start it or set LITELLM_BASE_URL to the correct URL.")

    # Call the local litellm HTTP API directly and send the litellm key in the Authorization header.
    url = litellm_base.rstrip('/') + '/v1/chat/completions'
    headers = {'Content-Type': 'application/json'}
    if litellm_key:
        headers['Authorization'] = f"Bearer {litellm_key}"

    payload = {
        'model': 'oai-gpt-4.1-nano',
        'messages': [
            {"role": "system", "content": "You are an AI assistant."},
            {"role": "user", "content": "Tell me a joke."},
        ],
    }

    try:
        r = requests.post(url, headers=headers, json=payload, timeout=15)
    except requests.exceptions.RequestException as e:
        print("Failed to contact local litellm server:")
        print(str(e))
        sys.exit(1)

    if r.status_code == 200:
        response = r.json()
    else:
        print(f"Server response / exception message:\n({r.status_code}) {r.text}")
        if r.status_code == 401:
            print("401: the litellm server rejected the key. Verify the key in the litellm UI and restart the server if needed.")
        sys.exit(1)

else:
    # client is an OpenAI client for cloud usage
    print("Using OpenAI cloud client (OPENAI_API_KEY)")
    try:
        response = client.chat.completions.create(
            model="oai-gpt-4.1-nano",
            messages=[
                {"role": "system", "content": "You are an AI assistant."},
                {"role": "user", "content": "Tell me a joke."},
            ],
        )
    except openai_module.AuthenticationError as e:
        print("Authentication failed (401). The OpenAI cloud rejected the API key.")
        print()
        print("What to check:")
        print("- Ensure `OPENAI_API_KEY` is set to a valid OpenAI key (sk-...).")
        print("  PowerShell example:")
        print("    $env:OPENAI_API_KEY='sk-...your-valid-key...'\n    python .\\main-chat-completion-api-openai.py")
        print()
        print("Server response / exception message:")
        pprint(e.args)
        sys.exit(1)
    except Exception as e:
        print("Request failed:")
        pprint(str(e))
        sys.exit(1)


print("--- Full response: ---")
pprint(response)
print("--- Response text: ---")
try:
    print(response.choices[0].message.content)
except Exception:
    # some responses may have different shapes
    pprint(getattr(response, "text", response))
