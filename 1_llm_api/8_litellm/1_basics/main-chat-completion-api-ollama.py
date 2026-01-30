import os
import sys
from pprint import pprint
import requests
from dotenv import load_dotenv
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

load_dotenv()

OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
# Litellm compatibility: if LITELLM env vars exist, prefer using litellm's OpenAI-compatible endpoint
LITELLM_BASE = os.getenv("LITELLM_BASE_URL")
LITELLM_KEY = os.getenv("LITELLM_API_KEY")
LITELLM_MODEL = os.getenv("LITELLM_MODEL", "ollama/mistral")


def check_health(base_url, timeout=2):
    candidates = ["/api/info", "/api/models", "/api/health", "/api/generate", "/api/chat", "/"]
    last_err = None
    for p in candidates:
        url = base_url.rstrip("/") + p
        try:
            req = Request(url, method="GET")
            with urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", None) or resp.getcode()
                if 200 <= int(status) < 400:
                    return True, url
        except HTTPError as he:
            # If endpoint returns 404, try the next candidate. If it's 401/403,
            # the server is reachable but requires auth so surface that immediately.
            if he.code in (401, 403):
                return False, f"HTTP {he.code} at {url}"
            last_err = f"HTTP {he.code} at {url}"
            continue
        except URLError as ue:
            last_err = str(ue)
            continue
    return False, last_err or "no response"


def extract_text(resp_json):
    if not isinstance(resp_json, (dict, list)):
        return str(resp_json)
    # common shapes
    if isinstance(resp_json, dict):
        if "choices" in resp_json and resp_json["choices"]:
            c = resp_json["choices"][0]
            if isinstance(c, dict):
                # try message.content or content or text
                if "message" in c and isinstance(c["message"], dict):
                    return c["message"].get("content")
                return c.get("content") or c.get("text")
        if "completion" in resp_json:
            return resp_json.get("completion")
        if "response" in resp_json:
            return resp_json.get("response")

    # deep search for first string
    def find_first_string(obj):
        if isinstance(obj, str):
            return obj
        if isinstance(obj, dict):
            for v in obj.values():
                res = find_first_string(v)
                if res:
                    return res
        if isinstance(obj, list):
            for v in obj:
                res = find_first_string(v)
                if res:
                    return res
        return None

    return find_first_string(resp_json)


def main():
    ok, info = check_health(OLLAMA_BASE)
    print(f"Using Ollama endpoint: {OLLAMA_BASE} (reachable: {ok}) -> {info}")
    if not ok:
        print("If Ollama is running in Docker, ensure the container publishes port 11434 and that the container is healthy.")

    # Prefer litellm OpenAI-compatible endpoint when env set
    if LITELLM_BASE or LITELLM_KEY:
        base = (LITELLM_BASE or "http://localhost:4000").rstrip('/')
        # Check that litellm is reachable before attempting a potentially slow request
        ok_l, info_l = check_health(base)
        print(f"Checking litellm endpoint: {base} (reachable: {ok_l}) -> {info_l}")
        if not ok_l:
            print("Litellm endpoint is not reachable; falling back to Ollama endpoint.")
            url = OLLAMA_BASE.rstrip("/") + "/api/chat"
            payload = {"model": OLLAMA_MODEL, "messages": [
                {"role": "system", "content": "You are an AI assistant."},
                {"role": "user", "content": "Who is Donald Trump?"},
            ]}
        else:
            url = base + '/v1/chat/completions'
            model = LITELLM_MODEL
            headers = {'Content-Type': 'application/json'}
            if LITELLM_KEY:
                headers['Authorization'] = f'Bearer {LITELLM_KEY}'
            payload = {
                'model': model,
                'messages': [
                    {"role": "system", "content": "You are an AI assistant."},
                    {"role": "user", "content": "Who is Donald Trump?"},
                ],
            }
    else:
        url = OLLAMA_BASE.rstrip("/") + "/api/chat"
        payload = {"model": OLLAMA_MODEL, "messages": [
            {"role": "system", "content": "You are an AI assistant."},
            {"role": "user", "content": "Who is Donald Trump?"},
        ]}

    try:
        # If using litellm, include headers (maybe auth); otherwise plain post to Ollama
        if LITELLM_BASE or LITELLM_KEY:
            # litellm requests can be slower; give more time
            r = requests.post(url, json=payload, headers=headers, timeout=60)
        else:
            r = requests.post(url, json=payload, timeout=20)
    except requests.exceptions.RequestException as e:
        # Provide clearer guidance for read timeouts or connection failures
        if isinstance(e, requests.exceptions.ReadTimeout):
            print("Request timed out while waiting for the model to respond. This can happen if the model is large or the server is busy.")
            print("Suggestions:")
            print("- Ensure the litellm server is running and healthy on the configured port (default http://localhost:4000).")
            print("- Check the litellm server logs for model load status; the model may still be loading.")
            print("- Try a larger timeout or a smaller model.")
            print("Example curl to test the endpoint:")
            print("""curl -v -X POST -H "Content-Type: application/json" -H "Authorization: Bearer <your-litellm-key>" http://localhost:4000/v1/chat/completions -d '{"model":"ollama/mistral","messages":[{"role":"user","content":"Hello"}]}'""")
        else:
            print("Failed to contact Ollama API:")
            print(repr(e))
        sys.exit(1)

    if r.status_code != 200:
        print(f"Server response: ({r.status_code}) {r.text}")
        sys.exit(1)

    try:
        resp_json = r.json()
    except ValueError:
        print("Response was not JSON:")
        print(r.text)
        sys.exit(1)

    print("--- Full response: ---")
    pprint(resp_json)
    print("--- Extracted text: ---")
    text = extract_text(resp_json)
    if text:
        print(text)
    else:
        print("<no text found in response>")


if __name__ == "__main__":
    main()
