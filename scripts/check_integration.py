import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = f"{BASE_URL}/api/generate-diagram"


def request_json(url: str, method: str = "GET", body: dict | None = None) -> dict:
    data = None
    headers = {}

    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(url, data=data, headers=headers, method=method)
    with urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_server() -> None:
    last_error: Exception | None = None

    for _ in range(30):
        try:
            request_json(f"{BASE_URL}/health")
            return
        except (URLError, TimeoutError) as error:
            last_error = error
            time.sleep(0.25)

    raise RuntimeError(f"Server did not become ready: {last_error}")


def assert_frontend_contract() -> None:
    index_html = (ROOT / "index.html").read_text(encoding="utf-8")

    if ENDPOINT not in index_html:
        raise AssertionError(f"index.html does not call {ENDPOINT}")

    if "mermaid_code" not in index_html:
        raise AssertionError("index.html does not read mermaid_code from the response")


def assert_backend_contract() -> None:
    health = request_json(f"{BASE_URL}/health")
    if health != {"status": "ok"}:
        raise AssertionError(f"Unexpected health response: {health}")

    flowchart_response = request_json(
        ENDPOINT,
        method="POST",
        body={"query": "로그인 흐름을 그려줘"},
    )

    flowchart_code = flowchart_response.get("mermaid_code")
    if not isinstance(flowchart_code, str) or not flowchart_code.startswith("flowchart TD"):
        raise AssertionError(f"Unexpected flowchart mermaid_code: {flowchart_code}")

    sequence_response = request_json(
        ENDPOINT,
        method="POST",
        body={"query": "API 요청 응답 시퀀스를 그려줘"},
    )

    sequence_code = sequence_response.get("mermaid_code")
    if not isinstance(sequence_code, str) or not sequence_code.startswith("sequenceDiagram"):
        raise AssertionError(f"Unexpected sequence mermaid_code: {sequence_code}")

    for code in (flowchart_code, sequence_code):
        if "```" in code or "<script" in code.lower() or "click " in code.lower():
            raise AssertionError(f"Forbidden Mermaid token found: {code}")


def main() -> int:
    if not PYTHON.exists():
        raise FileNotFoundError(f"Virtualenv Python not found: {PYTHON}")

    server = subprocess.Popen(
        [
            str(PYTHON),
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        wait_for_server()
        assert_frontend_contract()
        assert_backend_contract()
        print("integration check ok")
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
