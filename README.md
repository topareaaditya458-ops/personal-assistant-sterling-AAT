<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=42&duration=2800&pause=900&color=00D9FF&center=true&vCenter=true&width=820&height=80&lines=STERLING;Your+Personal+AI+Assistant;Private+Context.+Intelligent+Routing." alt="Sterling — Your Personal AI Assistant" />

<p><strong>A modular, privacy-conscious personal AI assistant built with Python.</strong></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.14" />
  <img src="https://img.shields.io/badge/AI-Hybrid-8250DF?style=for-the-badge" alt="Hybrid AI" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge" alt="In development" />
</p>

<p>
  <a href="#-about">About</a> ·
  <a href="#-features">Features</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-technology-stack">Stack</a> ·
  <a href="#-getting-started">Getting started</a> ·
  <a href="#-roadmap">Roadmap</a>
</p>

</div>

---

## ⚡ About

**Sterling** is a personal AI assistant project designed to grow beyond a conventional chatbot. It brings together local and cloud AI providers, intelligent request routing, persistent conversation context, memory, and controlled tool execution.

The guiding principle is to keep private context on the local path wherever the routing and configuration allow it, while using cloud providers for requests that can be handled externally.

> **Your assistant. Your data. Your control.**

Sterling is an active development project. Features and safeguards are being refined as the system evolves.

## ✨ Features

| Area | Current capabilities |
|---|---|
| **Hybrid AI** | Local inference through Ollama and cloud provider integrations |
| **Provider management** | Provider abstraction, selection, and fallback handling |
| **Intelligent routing** | Routes requests based on privacy and request context |
| **Conversation context** | Conversation history and context services |
| **Persistent memory** | Memory storage backed by PostgreSQL |
| **Tool system** | Central tool registry and request/argument validation |
| **Execution security** | Permission checks and approval flow for controlled actions |
| **Database layer** | SQLAlchemy models and Alembic migrations |
| **Testing** | Pytest-based automated tests |

### AI providers

- **Ollama** — local model inference.
- **Google Gemini** — cloud model integration.
- **OpenRouter** — access to supported hosted models.

Provider availability depends on your local configuration, installed models, and API credentials.

## 🏗️ Architecture

The diagram below shows the main logical components and how they fit together.

mermaid
flowchart TD
    U["User"] --> E["Sterling AI Engine"]
    E --> R["Intelligent Router"]
    R --> P{"Request privacy / route"}
    P -->|"Private context"| O["Ollama · Local"]
    P -->|"General request"| M["Provider Manager"]
    M --> G["Gemini"]
    M --> OR["OpenRouter"]
    M --> O
    O --> RESP["Response"]
    G --> RESP
    OR --> RESP
    E --> C["Conversation & Context Services"]
    C --> MEM["Memory Service"]
    C --> DB[("PostgreSQL")]
    E --> TR["Tool Registry"]
    TR --> V["Request Validation"]
    V --> AUTH["Permission & Approval"]
    AUTH --> X["Tool Executor"]
| Component | Technology |
|---|---|
| Language | Python |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Local AI | Ollama |
| Cloud AI | Google Gemini, OpenRouter |
| HTTP client | HTTPX |
| Validation | JSON Schema |
| Testing | Pytest |
🚀 Getting started
Prerequisites
- Python 3.14 (the development environment version)
- PostgreSQL
- Git
- Ollama, if you want to use local inference
- API credentials for whichever cloud providers you choose to enable
1. Clone the repository
git clone https://github.com/topareaaditya458-ops/personal-assistant-sterling-AAT.git
cd personal-assistant-sterling-AAT

2. Create and activate a virtual environment
Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

4. Configure your environment
Create a local .env file for your database connection and the providers you intend to use. Check the configuration code in the repository for the exact variable names expected by your checkout.
- Keep API keys and database credentials private.
- Never commit .env or paste secrets into issues or pull requests.
- Configure PostgreSQL before running database-dependent components.
- Install and start Ollama and pull a compatible model if using local inference.
5. Run tests
From the repository root:
python -m pytest

Development note: the current backend/app/main.py is a database connection check, not yet a full assistant server entry point. The project is under active development, so follow the modules and configuration in the current source when running individual components.
🔐 Privacy & security approach
Privacy and controlled execution are core design goals:
- Private context is intended to use the local inference path.
- Requests are routed through the assistant's routing and provider-management layers.
- Tool requests pass through validation and permission checks.
- Actions that require authorization can use an approval flow.
- Credentials should remain in local environment configuration and must not be committed.
These mechanisms are still being developed and tested. Do not treat the project as a security-audited system or assume that every request is guaranteed to remain local. Review the routing and provider configuration before using real personal or sensitive data.
🗺️ Roadmap
Planned areas of development (not claims of completed functionality):
- [ ] Improve assistant orchestration and end-to-end startup workflow
- [ ] Expand and harden privacy-aware routing
- [ ] Add a voice interface and wake-word support
- [ ] Add practical integrations such as email and calendar
- [ ] Build a polished user interface
- [ ] Expand automated tests and security coverage
- [ ] Improve setup documentation and deployment options
🧪 Project status
Sterling is a personal software project and is actively evolving. Interfaces, configuration, and feature availability may change. Contributions, bug reports, and constructive suggestions are welcome.
📄 License
See the LICENSE file for license details.
