# Privaro + OpenAI Agents

![python](https://img.shields.io/badge/python-3.10+-blue)
![openai](https://img.shields.io/badge/openai-compatible-green)
![license](https://img.shields.io/badge/license-MIT-green)

**Run OpenAI agents with real data — without exposing PII.**

---

## 🚀 What this is

This example shows how to integrate **Privaro** as a **privacy and control layer** in an OpenAI agent workflow.

👉 Every interaction is:

- detected (PII)
- tokenized
- controlled
- auditable

---

## 🧩 Architecture

```
User / Tool Data
      ↓
   Privaro (protect)
      ↓
    OpenAI
      ↓
   Privaro (reveal + audit)
```

---

## 🔥 Why Privaro

### ❌ Without Privaro

- Raw personal data sent to OpenAI
- No control over data exposure
- No audit trail
- Compliance risk (GDPR, AI Act)

### ✅ With Privaro

- PII never reaches the model
- Data minimization by design
- Full traceability per interaction
- Enterprise-ready AI workflows

---

## ⚡ Quickstart

```bash
git clone https://github.com/Maperez1972/privaro-openai-agents-example
cd privaro-openai-agents-example

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill your API keys and run:

```bash
python run_agent_demo.py
```

---

## 🔍 Example

### Input

```
Hola, soy Juan Pérez, abogado de LegalCorp.
Mi DNI es 12345678A y mi IBAN es ES76...
```

### Protected

```
Hola, soy [NM-0001].
Mi DNI es [ID-0001] y mi IBAN es [BK-0001]
```

---

## 🤖 Use with Agents

Supports:

- multi-step agent workflows
- tool calls (CRM, APIs, DBs)
- chained reasoning
- long-running executions

---

## 🧠 What this demo shows

1. Start agent run
2. Protect user input
3. Call OpenAI with sanitized data
4. Protect tool output
5. Call OpenAI again
6. Reveal final response safely
7. End run + audit

---

## 🧠 Who is this for

- AI engineers building production agents
- ISVs building AI-powered products
- Enterprises handling sensitive data

---

## 🔗 Related

- Core Proxy → https://github.com/Maperez1972/privaro-proxy
- JS SDK → https://github.com/Maperez1972/privaro-sdk-js
- Python SDK → https://github.com/Maperez1972/privaro-sdk-python
- LangChain example
- CrewAI example
- n8n example

---

## 🧭 Final Thought

OpenAI gives you intelligence.

Privaro gives you **control, safety, and auditability**.
