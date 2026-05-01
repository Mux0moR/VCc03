# AI SEO Multi-Agent System

A powerful multi-agent system built with **crewAI** for comprehensive website SEO analysis. The system uses specialized AI agents to perform technical audits, keyword research, and niche analysis, delivering reports in both Russian and English.

## 🚀 Features
- **Multi-Agent Orchestration**: Collaborative agents working together.
- **Auto-Niche Detection**: AI can automatically determine your website's niche.
- **Bilingual Reports**: Generates detailed SEO strategies in Russian and English.
- **Dual Interface**: Use it via Command Line (CLI) or a modern Web UI (Streamlit).
- **Dockerized**: Runs in a stable Python 3.12 environment regardless of your host setup.

## 🛠 Tech Stack
- **Framework**: [crewAI](https://github.com/crewAIInc/crewAI)
- **LLM**: OpenAI GPT-4o / GPT-4
- **Tools**: Serper.dev (Google Search), ScrapeWebsiteTool
- **Web UI**: Streamlit

## 📋 Prerequisites
- Docker & Docker Compose
- OpenAI API Key
- Serper.dev API Key (for search capabilities)

## 🚦 Quick Start

### 1. Setup Environment
Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your_openai_key
SERPER_API_KEY=your_serper_key
```

### 2. Run Web Interface (Recommended)
```bash
docker compose up web
```
Access the UI at `http://localhost:8501`.

### 3. Run Console Version
```bash
docker compose run cli
```

## 🧠 LLM Configuration

The system is optimized for **OpenAI GPT-4o**, providing the best balance of reasoning, context window (128k), and instruction following for complex SEO strategies.

### Model Selection (GPT-4o vs GPT-4o-mini)
- **GPT-4o (Flagship)**: Recommended for final strategic analysis, deep keyword research, and high-quality content planning. 
- **GPT-4o-mini**: Often used by `crewAI` by default to optimize costs and speed. It is excellent for technical audits and niche detection.

### How to Force a Specific Model
If you want to ensure the system uses the full GPT-4o model for maximum quality, add the following to your `.env` file:
```env
OPENAI_MODEL_NAME=gpt-4o
```
Without this variable, `crewAI` may default to `gpt-4o-mini` to reduce API consumption.

## 📂 Project Structure
- `agents.py`: Definition of AI agent roles and backstories.
- `tasks.py`: Configuration of specific SEO tasks.
- `main.py`: Entry point for the CLI version.
- `gui.py`: Entry point for the Streamlit Web UI.
- `output/`: Directory where generated reports are saved.

## 📄 License
MIT
