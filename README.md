<div align="center">

<!-- Animated Heading -->
<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=42&duration=3000&pause=1000&color=00D9FF&center=true&vCenter=true&width=800&height=80&lines=STERLING;Your+Personal+AI+Assistant;Privacy-First+%7C+Hybrid+AI+%7C+Intelligent" alt="Sterling Animated Heading" />

### A privacy-focused personal AI assistant built with Python.

**Hybrid Local & Cloud AI · Intelligent Model Routing · Persistent Memory · Secure Tool Execution**

<br/>

<img src="https://img.shields.io/badge/Python-3.14-blue?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/AI-Hybrid-purple?style=for-the-badge" />
<img src="https://img.shields.io/badge/Privacy-First-00C9A7?style=for-the-badge" />
<img src="https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge" />

<br/><br/>

<a href="#-overview">Overview</a> •
<a href="#-features">Features</a> •
<a href="#-architecture">Architecture</a> •
<a href="#-tech-stack">Tech Stack</a> •
<a href="#-installation">Installation</a> •
<a href="#-roadmap">Roadmap</a>

</div>

---

## ⚡ Overview

**Sterling** is a personal AI assistant designed to go beyond ordinary chatbot functionality.

It combines local AI models, cloud-based AI providers, persistent memory, intelligent routing, and secure tool execution to create an assistant that can understand context and perform useful tasks.

The central idea is simple:

> Your assistant. Your data. Your control.

Sterling prioritizes privacy by keeping sensitive context and personal information within the local environment whenever possible.

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🧠 Hybrid AI Engine
- Local AI using Ollama
- Cloud AI provider integration
- Automatic provider fallback
- Intelligent model selection

</td>
<td width="50%">

### 🔐 Privacy & Security
- Sensitive information detection
- Local-only private context
- Permission-based tool execution
- One-time action approvals

</td>
</tr>
<tr>
<td width="50%">

### 💾 Persistent Memory
- PostgreSQL database
- Long-term memory storage
- Conversation history
- Context-aware responses

</td>
<td width="50%">

### ⚙️ Intelligent Execution
- Centralized tool registry
- Argument validation
- Permission enforcement
- Secure action execution

</td>
</tr>
</table>

---

## 🏗 Architecture

Sterling follows a modular architecture that separates AI intelligence, memory, security, and execution.

```mermaid
flowchart TD
    A["👤 User"] --> B["Sterling Assistant"]
    B --> C["Intelligent Router"]

    C --> D["Privacy & Context Check"]

    D -->|Private Context| E["Local AI - Ollama"]
    D -->|General Request| F["AI Provider Manager"]

    F --> G["Gemini"]
    F --> H["OpenRouter"]
    F --> E

    E --> I["Response Engine"]
    G --> I
    H --> I

    B --> J["Memory & Conversation Service"]
    J --> K["PostgreSQL"]

    B --> L["Secure Tool Executor"]
    L --> M["Request Validation"]
    M --> N["Permission & Approval"]
    N --> O["Tool Execution"]

    I --> P["Final Response"]
    O --> P

    | Component | Technology |
|---|---|
| Programming Language | Python |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Local AI | Ollama |
| Cloud AI | Gemini, OpenRouter |
| HTTP Requests | HTTPX |
| Validation | JSON Schema |
| Testing | Pytest |

🔒 Privacy-First Design
Privacy is a core architectural principle of Sterling.
- Sensitive information is detected before AI routing.
- Private context is restricted to local AI processing.
- Cloud providers receive only the context required for general requests.
- API keys and credentials are never intentionally sent to AI providers.
- Sensitive actions require explicit approval.
- Tool execution is controlled by backend authorization.
Note: These safeguards are under active development and will continue to be strengthened through security testing.
STERLING/
│
├── backend/
│   └── app/
│       ├── core/
│       ├── db/
│       ├── models/
│       ├── services/
│       └── tools/
│
├── frontend/
│
├── tests/
│
├── alembic/
│   └── versions/
│
├── requirements.txt
├── .gitignore
└── README.md
