<div align="center">

# ⚡ STERLING
### Your Personal AI Assistant

**An evolving personal AI assistant built with Python, designed to combine intelligent conversations, multiple AI providers, local processing, memory, and secure tool execution.**

<br>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=22&pause=1000&color=6366F1&center=true&vCenter=true&width=600&lines=Think+Smarter.+Work+Faster.;Your+Assistant%2C+Your+Control.;Local+AI.+Cloud+Intelligence.;Built+to+Be+More+Than+a+Chatbot." alt="Typing SVG" />

<br>

![Python](https://img.shields.io/badge/Python-3.14+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<br>

[Overview](#-overview) •
[Features](#-features) •
[Architecture](#-architecture) •
[Tech Stack](#-technology-stack) •
[Installation](#-getting-started) •
[Roadmap](#-roadmap)

</div>

---

## 📌 Overview

**Sterling** is a personal AI assistant project focused on building something more capable than a conventional chatbot.

The goal is to create an assistant that can understand conversations, maintain useful context, work with multiple AI providers, execute authorized tools, and handle private information with privacy-conscious processing.

Sterling is being developed with a combination of local and cloud-based AI models.

Rather than depending entirely on one AI provider, Sterling uses a provider-management system designed to support multiple providers and fallback mechanisms.

> **Project status:** Sterling is actively being developed. Some features are implemented, while others remain part of the development roadmap.

---

## ✨ Features

### 🧠 Multi-Provider AI System

Sterling is designed to work with multiple AI providers instead of depending on a single model.

Currently integrated or supported providers include:

- **Ollama** – Local AI model execution.
- **Google Gemini** – Cloud-based AI capabilities.
- **OpenRouter** – Access to supported models through a unified API.

The provider-management system also supports fallback mechanisms when a provider is unavailable.

### 🔒 Privacy-Aware Processing

Privacy is an important part of Sterling's design.

The project includes privacy-aware routing intended to keep selected private context and sensitive requests on local processing paths rather than automatically sending them to cloud providers.

The goal is to give users greater control over how their information is processed.

### 💾 Memory and Conversation Context

Sterling is being developed with memory and conversation-management capabilities.

The objective is to make conversations more useful by maintaining relevant context instead of treating every message as an entirely separate interaction.

### 🛠️ Secure Tool Execution

Sterling includes a tool-execution architecture with components for:

- Tool registration
- Input validation
- Authorization checks
- Permission management
- Approval workflows
- Controlled tool execution

The intention is to ensure that assistant actions are validated and authorized rather than executed without appropriate checks.

### 🔄 Provider Fallback System

If an AI provider becomes unavailable or encounters an error, Sterling is designed to move through its configured provider options.

This helps reduce dependence on a single service.

---

## 🏗️ Architecture

Sterling follows a modular architecture so that individual components can be developed, tested, and maintained independently.

```mermaid
flowchart TD
    A["User Input"] --> B["Chat Service"]

    B --> C["Intelligent Routing"]

    C --> D{"Request Type"}

    D -->|"Private / Local"| E["Local Processing"]
    D -->|"General AI"| F["Provider Manager"]

    E --> G["Ollama"]

    F --> H["Gemini"]
    F --> I["OpenRouter"]
    F --> J["Fallback Handling"]

    G --> K["Response Processing"]
    H --> K
    I --> K
    J --> K

    B --> L["Memory & Context"]
    B --> M["Tool Registry"]

    M --> N["Validation & Authorization"]
    N --> O["Approval System"]
    O --> P["Tool Executor"]

    K --> Q["Final Response"]
    L --> Q
    P --> Q
```

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Local AI | Ollama |
| Cloud AI | Google Gemini |
| AI Gateway | OpenRouter |
| HTTP Requests | HTTPX |
| Environment Configuration | python-dotenv |
| Data Validation | JSON Schema |
| Testing | Pytest |
| Version Control | Git & GitHub |

---

## 📂 Project Structure

The project is organized into separate components for easier development and maintenance.

```text
STERLING/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── core/
│       ├── services/
│       ├── providers/
│       ├── database/
│       └── tools/
│
├── migrations/
│
├── tests/
│
├── requirements.txt
├── .gitignore
├── .env
└── README.md
```

*Note: This is a high-level representation of the project structure. Individual folders and modules may evolve as development continues.*

---

## 🚀 Getting Started

Follow these instructions to set up Sterling on your local machine.

### 1. Prerequisites

Make sure you have the following installed:

- Python 3.14 or a compatible project-supported version
- PostgreSQL
- Git
- Ollama (for local AI execution)

### 2. Clone the Repository

```bash
git clone https://github.com/topareaaditya458-ops/personal-assistant-sterling-AAT.git
```

Move into the project directory:

```bash
cd personal-assistant-sterling-AAT
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

For Linux/macOS:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root.

Add the configuration required by your local setup, including:

- PostgreSQL connection details
- Gemini API key, if using Gemini
- OpenRouter API key, if using OpenRouter
- Any other configuration required by the application

**Important:** Check the application's configuration code for the exact environment-variable names expected by your current version.

Never commit your `.env` file or expose API keys publicly.

### 6. Configure PostgreSQL

Create a PostgreSQL database for Sterling and configure its connection details in your environment.

Make sure PostgreSQL is running before starting the application.

### 7. Configure Ollama

Install and run Ollama if you want to use local AI models.

Download a supported model using:

```bash
ollama pull qwen3:4b
```

Make sure the Ollama service is running before using the local provider.

### 8. Run the Application

Follow the current application entry point and configuration for your local checkout.

For database connectivity testing, the project includes:

```bash
python backend/app/main.py
```

This currently serves as a database connectivity check; it should not be treated as a complete assistant-server startup command.

---

## 🗺️ Roadmap

Sterling is a long-term project. The following features represent its development direction.

- [x] Initial project structure
- [x] PostgreSQL integration
- [x] SQLAlchemy integration
- [x] Local Ollama provider
- [x] Gemini provider integration
- [x] OpenRouter provider integration
- [x] Provider management and fallback mechanisms
- [x] Privacy-aware request routing
- [x] Tool registry and validation
- [x] Authorization and approval mechanisms
- [x] Initial testing infrastructure
- [ ] Improved long-term memory
- [ ] Voice interaction
- [ ] Wake-word activation
- [ ] Email assistance
- [ ] Calendar integration
- [ ] Improved user interface
- [ ] More advanced automation capabilities

*The roadmap is subject to change as the project evolves.*

---

## 🔐 Security & Privacy

Sterling is designed with privacy and controlled execution in mind.

A few important points:

- Keep API keys and credentials in environment variables.
- Never upload `.env` files to GitHub.
- Review permissions before enabling tools that perform external actions.
- Use local processing for requests that should not be sent to cloud providers.
- Keep dependencies and application components updated.

Privacy-aware routing is an ongoing development effort and should not be considered a guarantee of complete data isolation or a formal security audit.

---

## 🤝 Contributing

Sterling is currently a personal development project, but suggestions, discussions, and contributions are welcome.

If you want to contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request.

```bash
git checkout -b feature/your-feature-name
```

---

## 👨‍💻 Developer

**Aaditya Topare**

B.Tech – Artificial Intelligence & Data Science

Interested in Artificial Intelligence, Data Science, Backend Development, and building practical software systems.

---

## 📄 License

This project is intended to be distributed under the MIT License.

If you choose to publish it under MIT, include a `LICENSE` file containing the official MIT License text.

---

<div align="center">

### ⚡ STERLING

**Not just another chatbot. A personal assistant, built from the ground up.**

<br>

⭐ If you find this project interesting, consider giving the repository a star!

<br>

[![GitHub](https://img.shields.io/badge/GitHub-View%20Repository-181717?style=for-the-badge&logo=github)](https://github.com/topareaaditya458-ops/personal-assistant-sterling-AAT)

</div>
