import json
import os
import sys
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PRIVARO_API_KEY = os.getenv("PRIVARO_API_KEY")
PRIVARO_PIPELINE_ID = os.getenv("PRIVARO_PIPELINE_ID")
PRIVARO_BASE_URL = os.getenv("PRIVARO_BASE_URL", "https://api.privaro.ai").rstrip("/")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not all([OPENAI_API_KEY, PRIVARO_API_KEY, PRIVARO_PIPELINE_ID]):
    print("Missing required environment variables. Check .env against .env.example")
    sys.exit(1)

openai_client = OpenAI(api_key=OPENAI_API_KEY)

HEADERS = {
    "Content-Type": "application/json",
    "X-Privaro-Key": PRIVARO_API_KEY,
}

def post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    url = f"{PRIVARO_BASE_URL}{path}"
    resp = requests.post(url, headers=HEADERS, json=payload, timeout=60)
    try:
        data = resp.json()
    except Exception:
        print(f"Non-JSON response from {url}: {resp.text}")
        resp.raise_for_status()
        raise
    if not resp.ok:
        print(f"Request failed: {resp.status_code} {json.dumps(data, indent=2)}")
        resp.raise_for_status()
    return data

def openai_chat(messages: List[Dict[str, str]]) -> str:
    response = openai_client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=messages,
        temperature=0.2,
    )
    return response.choices[0].message.content or ""

def start_agent_run() -> str:
    payload = {
        "pipeline_id": PRIVARO_PIPELINE_ID,
        # NOTE: no conversation_id here on purpose. AgentRunStartRequest
        # (verified against app/routers/agent.py) has no such field --
        # agent runs are scoped by agent_run_id instead, which is what
        # every other call below uses. An earlier version of this
        # example sent a conversation_id anyway; it was silently
        # ignored by the API (unknown fields are dropped), which masked
        # the fact that it never did anything.
        "metadata": {
            "source": "privaro-openai-agents-example",
            "demo": True
        }
    }
    data = post("/v1/agent/run/start", payload)
    agent_run_id = data.get("agent_run_id")
    if not agent_run_id:
        print("Unexpected response from /v1/agent/run/start:")
        print(json.dumps(data, indent=2))
        raise RuntimeError("agent_run_id not found")
    return agent_run_id

def protect_messages(agent_run_id: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
    payload = {
        "agent_run_id": agent_run_id,
        "messages": messages
    }
    return post("/v1/agent/protect", payload)

def reveal_output(agent_run_id: str, content: str) -> Dict[str, Any]:
    # AgentRevealRequest's field is called `text`, not `content` (verified
    # against app/routers/agent.py) -- this was a real bug in an earlier
    # version of this example: `text` is a required field with no
    # default, so sending `content` instead triggered a 422 validation
    # error on every run.
    payload = {
        "agent_run_id": agent_run_id,
        "text": content
    }
    return post("/v1/agent/reveal", payload)

def end_agent_run(agent_run_id: str) -> Dict[str, Any]:
    payload = {
        "agent_run_id": agent_run_id
    }
    return post("/v1/agent/run/end", payload)

def first_text_from_protected_response(data: Dict[str, Any]) -> str:
    # Tries several likely shapes, then falls back to full JSON.
    for key in ("protected_prompt", "content", "text"):
        if isinstance(data.get(key), str):
            return data[key]

    messages = data.get("messages")
    if isinstance(messages, list) and messages:
        first = messages[0]
        if isinstance(first, dict):
            for key in ("content", "text"):
                if isinstance(first.get(key), str):
                    return first[key]

    protected_messages = data.get("protected_messages")
    if isinstance(protected_messages, list) and protected_messages:
        first = protected_messages[0]
        if isinstance(first, dict) and isinstance(first.get("content"), str):
            return first["content"]

    return json.dumps(data, indent=2)

def main():
    print("\n=== Privaro + OpenAI + Agents Demo ===\n")

    user_message = (
        "Hola, soy Juan Pérez, abogado de LegalCorp. "
        "Mi DNI es 12345678A y mi IBAN es ES7620770024003102575766. "
        "Necesito saber el estado del contrato 45892 y del pago pendiente."
    )

    fake_crm_tool_output = (
        "CRM result: Juan Pérez <juan.perez@legalcorp.com>, "
        "cliente premium, expediente interno LC-8891, "
        "teléfono +34 600 123 123, pago pendiente: 500 EUR."
    )

    agent_run_id = start_agent_run()
    print(f"1) Agent run started: {agent_run_id}\n")

    print("2) Protecting initial user message...")
    protected_step_1 = protect_messages(
        agent_run_id,
        [{"role": "user", "content": user_message}]
    )
    print(json.dumps(protected_step_1, indent=2, ensure_ascii=False))

    sanitized_user_message = first_text_from_protected_response(protected_step_1)

    system_prompt = (
        "You are a careful enterprise assistant. "
        "Work only with placeholders or sanitized data. "
        "Do not try to infer the real identity behind tokens."
    )

    print("\n3) Calling OpenAI with sanitized input...")
    step_1_answer = openai_chat([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": sanitized_user_message},
    ])
    print("\nOpenAI response (sanitized context):")
    print(step_1_answer)

    print("\n4) Protecting tool / CRM output before sending back to OpenAI...")
    protected_step_2 = protect_messages(
        agent_run_id,
        [{"role": "tool", "content": fake_crm_tool_output}]
    )
    print(json.dumps(protected_step_2, indent=2, ensure_ascii=False))

    sanitized_tool_output = first_text_from_protected_response(protected_step_2)

    print("\n5) Calling OpenAI again with protected tool output...")
    final_sanitized_answer = openai_chat([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": sanitized_user_message},
        {"role": "assistant", "content": step_1_answer},
        {"role": "tool", "content": sanitized_tool_output},
        {"role": "user", "content": "Draft a concise response email and mention the pending payment."},
    ])
    print("\nOpenAI final response (still sanitized):")
    print(final_sanitized_answer)

    print("\n6) Revealing final answer inside Privaro trusted boundary...")
    revealed = reveal_output(agent_run_id, final_sanitized_answer)
    print(json.dumps(revealed, indent=2, ensure_ascii=False))

    print("\n7) Ending agent run...")
    ended = end_agent_run(agent_run_id)
    print(json.dumps(ended, indent=2, ensure_ascii=False))

    print("\n=== Demo completed ===")
    print("Tip: if your UI shows audit logs or certification status, open it now to show the recorded run.")

if __name__ == "__main__":
    main()
