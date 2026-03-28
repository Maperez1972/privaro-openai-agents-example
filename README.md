# Privaro + OpenAI + Agents Example

A runnable Python example showing how to use **Privaro** as a privacy layer for a simple multi-step AI agent before data reaches OpenAI.

## What this demo does

1. Starts a `Privaro` agent run
2. Protects a user message containing PII
3. Calls OpenAI with the sanitized message
4. Simulates a tool/CRM lookup that also contains sensitive data
5. Protects the tool output before sending it back to OpenAI
6. Reveals the final answer inside Privaro's trusted boundary
7. Ends the agent run

This demonstrates the core pattern:

```text
User / Tool Data -> Privaro -> OpenAI -> Privaro Reveal
```

## Requirements

- Python 3.10+
- A valid `OPENAI_API_KEY`
- A valid `PRIVARO_API_KEY`
- A valid `PRIVARO_PIPELINE_ID`
- Access to your Privaro proxy URL

## Files

- `run_agent_demo.py` — main runnable example
- `.env.example` — required environment variables
- `requirements.txt` — Python dependencies

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env` with your real values.

## Run

```bash
python run_agent_demo.py
```

## Environment variables

```env
OPENAI_API_KEY=your_openai_key
PRIVARO_API_KEY=your_privaro_key
PRIVARO_PIPELINE_ID=your_pipeline_id
PRIVARO_BASE_URL=https://privaro-proxy-production.up.railway.app
OPENAI_MODEL=gpt-4o-mini
```

## Notes

- This example uses raw HTTP calls to Privaro so you can adapt it easily to any backend or framework.
- It is intentionally simple and framework-free.
- The exact response shape from your Privaro deployment may vary slightly. The script is written defensively and prints the full JSON if a field is missing.

## Next step ideas

- Wrap this flow inside LangChain or CrewAI
- Add a real tool call instead of the fake CRM lookup
- Replace the single OpenAI completion with your own agent planner
- Publish the same example in Node.js using `privaro-sdk-js`
