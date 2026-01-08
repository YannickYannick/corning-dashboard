# Corning Brainstorming AI Dashboard

A robust Dash application designed to facilitate innovation brainstorming sessions for Corning.

## Features
- **Theme Generation**: AI-powered generation of high-level innovation themes.
- **Deep Dive**: Breaks down themes into sub-themes and specific technical challenges.
- **Context Enrichment**: Upload PDF/TXT files (e.g., internal reports) to provide context to the AI.
- **Simulation Mode**: Test the entire workflow without consuming OpenAI API credits using mock data.
- **Prompt Management**: Save and load custom brainstorming personas and contexts.
- **Progress Tracking**: Real-time progress bars for long-running generation tasks.

## Setup
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`.
3. Configure `.env` with your Azure OpenAI keys (see `config.py` for variables).
4. Run the app: `python app.py`.
