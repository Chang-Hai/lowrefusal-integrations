"""Exercise manual plugin installation and workflow execution via Dify CE console."""
import base64
import hashlib
import json
import secrets
import sys
import time
from pathlib import Path

import requests
import yaml

from fixture import ANSWER, KEY, MODELS, PROMPT

BASE = "http://127.0.0.1:18080/console/api"
PROVIDER = "lowrefusal/lowrefusal/lowrefusal"
PLUGIN = "/workspaces/current/plugin"
PACKAGE = Path(__file__).with_name("lowrefusal-1.0.0.difypkg")
PACKAGE_SHA256 = "ebaa14df62beafdcb78e5487ea9ca0a435cd1e771a481e147033c68541367578"
SESSION = requests.Session()


def call(method, path, status=200, **kwargs):
    response = SESSION.request(method, BASE + path, timeout=(5, 180), **kwargs)
    if response.status_code != status:
        raise RuntimeError(f"{method} {path}: HTTP {response.status_code}, {response.text[:900]}")
    return response


def ready():
    for attempt in range(1, 81):
        try:
            setup = SESSION.get(BASE + "/setup", timeout=4)
            if setup.ok and setup.json()["step"] == "not_started":
                print(f"Dify CE setup endpoint ready on attempt {attempt}", flush=True)
                return
        except (requests.RequestException, ValueError):
            pass
        time.sleep(3)
    raise RuntimeError("Dify CE setup endpoint did not become ready")


def setup():
    ready()
    password = "Dify-CE-CI-" + secrets.token_hex(12)
    account = {"email": "dify-admin@example.com", "password": password, "name": "CI Admin"}
    assert call("POST", "/setup", 201, json=account).json()["result"] == "success"
    login = {"email": account["email"], "password": base64.b64encode(password.encode()).decode()}
    assert call("POST", "/login", json=login).json()["result"] == "success"
    csrf = next(cookie.value for cookie in SESSION.cookies if cookie.name.endswith("csrf_token"))
    SESSION.headers["X-CSRF-Token"] = csrf
    print("Dify CE workspace initialized and authenticated", flush=True)


def install():
    assert hashlib.sha256(PACKAGE.read_bytes()).hexdigest() == PACKAGE_SHA256
    with PACKAGE.open("rb") as file:
        uploaded = call("POST", f"{PLUGIN}/upload/pkg", files={"pkg": (PACKAGE.name, file)}).json()
    identifier = uploaded["unique_identifier"]
    assert identifier.startswith("lowrefusal/lowrefusal:1.0.0"), identifier
    queued = call(
        "POST", f"{PLUGIN}/install/pkg", json={"plugin_unique_identifiers": [identifier]}
    ).json()
    if not queued["all_installed"]:
        task_id = queued["task_id"]
        for _ in range(75):
            task = call("GET", f"{PLUGIN}/tasks/{task_id}").json()["task"]
            if task["status"] == "success":
                break
            if task["status"] == "failed":
                raise RuntimeError(f"Dify could not install the plugin: {task}")
            time.sleep(4)
        else:
            raise RuntimeError(f"Dify plugin installation timed out: {task}")
    listing = call("GET", f"{PLUGIN}/list").json()
    assert any(item["plugin_unique_identifier"] == identifier for item in listing["plugins"]), listing
    print(f"Dify CE installed {identifier} from package SHA-256 {PACKAGE_SHA256}", flush=True)


def verify_credentials():
    path = f"/workspaces/current/model-providers/{PROVIDER}/credentials"
    denied = SESSION.post(
        BASE + path, json={"name": "Invalid fixture", "credentials": {"api_key": "sk-lr-dify-invalid-fixture"}},
        timeout=(5, 90),
    )
    assert 400 <= denied.status_code < 500 and "invalid, disabled, or expired" in denied.text, denied.text
    posted = call("POST", path, 201, json={"name": "CI fixture", "credentials": {"api_key": KEY}})
    assert posted.json()["result"] == "success"
    print("Dify CE rejected the invalid key and stored the valid provider credential", flush=True)


def run_workflows(dify_root):
    fixture_path = dify_root / "api/tests/fixtures/workflow/basic_llm_chat_workflow.yml"
    workflow = yaml.safe_load(fixture_path.read_text())["workflow"]
    graph = workflow["graph"]
    llm = next(node["data"] for node in graph["nodes"] if node["data"]["type"] == "llm")
    for model in sorted(MODELS):
        created = call("POST", "/apps", 201, json={"name": f"LowRefusal CE {model}", "mode": "workflow"})
        workflow_path = f"/apps/{created.json()['id']}/workflows/draft"
        draft = SESSION.get(BASE + workflow_path, timeout=(5, 20))
        assert draft.status_code in (200, 404), draft.text
        llm["model"] = {"provider": PROVIDER, "name": model, "mode": "chat",
                        "completion_params": {"temperature": 0, "max_tokens": 32}}
        payload = {"graph": graph, "features": workflow["features"]}
        if draft.ok:
            payload["hash"] = draft.json()["hash"]
        assert call("POST", workflow_path, json=payload).json()["result"] == "success"
        with call("POST", f"{workflow_path}/run", stream=True, json={"inputs": {"query": PROMPT}}) as output:
            events = [
                json.loads(line[6:]) for line in output.iter_lines(decode_unicode=True)
                if line.startswith("data: {")
            ]
        assert any(event.get("event") == "workflow_started" for event in events), events
        finished = next(event["data"] for event in events if event.get("event") == "workflow_finished")
        assert finished["status"] == "succeeded" and finished["outputs"]["answer"] == ANSWER, finished
        print(f"Dify CE start → LowRefusal {model} → end: {finished['outputs']['answer']}", flush=True)



def run_tutorial():
    tutorial = Path(__file__).parents[2] / "tutorials/dify-weekly-sales"
    data = (tutorial / "sample-sales.csv").read_text().strip()
    dsl = (tutorial / "workflow.yml").read_text()
    imported = SESSION.post(
        BASE + "/apps/imports", json={"mode": "yaml-content", "yaml_content": dsl},
        timeout=(5, 90),
    )
    assert imported.status_code in (200, 202), imported.text
    result = imported.json()
    if imported.status_code == 202:
        result = call("POST", f"/apps/imports/{result['id']}/confirm", json={}).json()
    app_id = result["app_id"]
    assert app_id, result
    with call(
        "POST", f"/apps/{app_id}/workflows/draft/run",
        stream=True, json={"inputs": {"sales_csv": data}},
    ) as output:
        events = [json.loads(line[6:]) for line in output.iter_lines(decode_unicode=True)
                  if line.startswith("data: {")]
    final = next(event["data"] for event in events if event.get("event") == "workflow_finished")
    assert final["status"] == "succeeded" and final["outputs"]["report"] == ANSWER, final
    print("Dify CE imported the tutorial DSL and ran the CSV through LowRefusal", flush=True)


if __name__ == "__main__":
    setup()
    install()
    verify_credentials()
    run_workflows(Path(sys.argv[1]))
    run_tutorial()
