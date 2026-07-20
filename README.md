# ResearchMind 🔬 — Multi-Agent AI Research System

ResearchMind is a multi-agent research assistant that automates the process of researching a topic end-to-end: searching the web, reading the most relevant source in depth, writing a structured report, and critiquing the final output. It's built with LangChain and powered by **Mistral AI (`mistral-medium-3.5`)**, with a polished Streamlit interface.

## ✨ Features

- **Search Agent** — Queries the web (via Tavily) to gather recent, reliable information on the topic.
- **Reader Agent** — Scrapes and extracts clean text from the most relevant URL found by the Search Agent.
- **Writer Chain** — Synthesizes the gathered research into a structured report (Introduction, Key Findings, Conclusion, Sources).
- **Critic Chain** — Reviews the generated report, scores it out of 10, and provides strengths, areas to improve, and a verdict.
- **Streamlit UI** — A visual, real-time pipeline view showing each agent's status (waiting → running → done), plus a downloadable Markdown report.
- **CLI mode** — Run the full pipeline directly from the terminal via `pipeline.py`.

## 🧠 How It Works

The pipeline runs four stages in sequence, passing state from one agent to the next:

```
Topic → Search Agent → Reader Agent → Writer Chain → Critic Chain → Final Report + Feedback
```

## 🛠️ Tech Stack

- **LLM:** Mistral AI — `mistral-medium-3.5` (via `langchain-mistralai`)
- **Orchestration:** LangChain (`create_agent`, prompt chains)
- **Web Search:** Tavily API
- **Web Scraping:** BeautifulSoup + Requests
- **UI:** Streamlit
- **Env Management:** python-dotenv

## 📦 Project Structure

```
.
├── agents.py        # LLM setup, search/reader agents, writer & critic chains
├── tools.py          # web_search and scrape_url tools
├── pipeline.py       # CLI entry point running the full 4-step pipeline
├── app.py            # Streamlit web UI
├── requirements.txt  # Python dependencies
└── .gitignore
```

## 🚀 Getting Started

### 1. Clone & install dependencies

```bash
git clone <your-repo-url>
cd Multi-agent-research-system-main
pip install -r requirements.txt
```

### 2. Set up environment variables

Create a `.env` file in the project root with:

```
MISTRAL_API_KEY=your_mistral_api_key
TAVILY_API_KEY=your_tavily_api_key
```

### 3. Run the app

**Streamlit UI:**
```bash
streamlit run app.py
```

**CLI:**
```bash
python pipeline.py
```
