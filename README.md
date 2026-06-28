# 🤖 Business Intelligence Assistant — CrewAI

A multi-agent Business Intelligence system built with **CrewAI**, **LangFuse observability**, **fallback resilience**, and a **Streamlit UI**. Given a company name or industry topic, it automatically researches, analyses, writes, and reviews a professional BI report in 1-2 minutes.

---

## Use Case

Business analysts and executives need timely intelligence on companies and markets. This system automates the full research-to-report pipeline using four specialised AI agents working in sequence — replacing hours of manual research with a fast automated workflow.

---

## Agent Design

| # | Agent | Role | Tools Used |
|---|-------|------|-----------|
| 1 | Research Agent | Gathers raw information from web and news | Web Search, News Fetch |
| 2 | Analysis Agent | Extracts insights, risks, opportunities | Text Summarizer |
| 3 | Writer Agent | Produces a professional BI report in markdown | None (pure LLM) |
| 4 | Reviewer Agent | Validates quality and approves/flags revision | None (pure LLM) |

---

## Tools

| Tool | Type | Description | Agent |
|------|------|-------------|-------|
| `web_search_tool` | External API (Tavily) | Web search with DuckDuckGo fallback | Research Agent |
| `news_fetch_tool` | External API (NewsAPI) | Recent news with Tavily fallback | Research Agent |
| `summarize_tool` | **Custom Python** | Frequency-based extractive summarization | Analysis Agent |

---

## Workflow

```
User Input (topic)
        │
        ▼
┌─────────────────────────────────────────────────────┐
│              CrewAI Sequential Process              │
│                                                     │
│  [1] Research Agent ──► raw research document       │
│           │                                         │
│           ▼                                         │
│  [2] Analysis Agent ──► structured insights         │
│           │                                         │
│           ▼                                         │
│  [3] Writer Agent ──► BI report (markdown)          │
│           │                                         │
│           ▼                                         │
│  [4] Reviewer Agent ──► APPROVED / REVISION NEEDED  │
└─────────────────────────────────────────────────────┘
        │
        ▼
  Streamlit UI + Langfuse Traces
```

**Process type:** Sequential — each agent receives the output of all previous agents as context.

---

## Fallback Implementation

| Scenario | Fallback Action |
|----------|----------------|
| Tavily API fails | Switch to DuckDuckGo (no API key needed) |
| NewsAPI fails | Switch to Tavily news topic search |
| GPT-4o-mini unavailable | Switch to GPT-3.5-turbo automatically |
| Tool call fails | Retry twice with delay, then use cached result |
| Report quality score < 60 | Flag issues, log to Langfuse, warn user |
| Any agent crash | `graceful_error()` returns safe message instead of crash |

---

## Langfuse Observability

The system tracks:
- ✅ Full run trace per topic
- ✅ Per-agent spans with duration and status
- ✅ Tool call logs (input + output)
- ✅ Fallback events (WARNING level)
- ✅ Output validation score

View traces at: [cloud.langfuse.com](https://cloud.langfuse.com)

---

## MCP (Model Context Protocol) Discussion

### How this project could benefit from MCP:

| Current Approach | With MCP |
|-----------------|----------|
| Tools hardcoded in Python | Tools exposed as MCP servers, swappable at runtime |
| API keys in `.env` | MCP server handles auth, agents never see keys |
| Custom retry logic per tool | MCP transport layer handles reliability |
| Single agent framework (CrewAI) | Any agent framework can use the same MCP tools |

### Which parts would benefit most:
1. **Web Search Tool** → expose as `mcp://search-server`
2. **News Tool** → `mcp://news-server`
3. **Future: Database Tool** → `mcp://database-server`

---

## APIs Used

| API | Free Tier | Purpose |
|-----|-----------|---------|
| [OpenAI](https://platform.openai.com) | ❌ Paid | LLM backbone (GPT-4o-mini) |
| [Tavily](https://tavily.com) | ✅ Yes | Web search |
| [NewsAPI](https://newsapi.org) | ✅ Yes | News articles |
| [Langfuse](https://cloud.langfuse.com) | ✅ Yes | Observability |

---

## Requirements

- Python **3.12** (CrewAI does not support Python 3.13+ yet)
- All dependencies listed in `requirements.txt`

---

## How to Run

### 1. Install Python 3.12
Download from [python.org](https://www.python.org/downloads/release/python-3120/)

### 2. Create virtual environment
```bash
py -3.12 -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install crewai
pip install streamlit langfuse==2.60.0 python-dotenv requests duckduckgo-search langchain-openai crewai-tools
```

### 4. Set up API keys
```bash
cp .env.example .env
# Fill in your keys in .env
```

### 5. Run the app
```bash
streamlit run app.py
# Open: http://localhost:8501
```

---

## Example Topics

```
Tesla Inc
OpenAI
Netflix
Saudi Aramco
Google
Global AI Chip Market
```

---

## Project Structure

```
business-intelligence-assistant/
├── app.py                      # Streamlit UI
├── crew.py                     # CrewAI orchestration
├── agents.py                   # Agent definitions
├── tasks.py                    # Task definitions
├── tools/
│   ├── __init__.py
│   ├── search_tool.py          # Web search (Tavily + DuckDuckGo fallback)
│   ├── news_tool.py            # News fetch (NewsAPI + Tavily fallback)
│   └── custom_tool.py          # Custom Python summarizer
├── fallback/
│   ├── __init__.py
│   └── fallback_handler.py     # LLM fallback, retry decorator, validation
├── monitoring/
│   ├── __init__.py
│   └── langfuse_config.py      # Langfuse tracing setup
├── outputs/
│   └── sample_result.md        # Example generated report
├── requirements.txt
├── .env.example
└── README.md
```

---

## Challenges

- **Python version compatibility** — CrewAI requires Python 3.10-3.13; had to install Python 3.12 alongside 3.14
- **Langfuse API version** — newer Langfuse versions changed their API; pinned to 2.60.0 for compatibility
- **CrewAI tool imports** — `crewai_tools` decorator moved to `crewai.tools` in newer versions
- **Folder structure** — tools, fallback, and monitoring needed to be in subfolders with `__init__.py` files
- **Memory management** — installing all packages at once caused out-of-memory crash; had to install in batches

---

## Future Improvements

- 📊 **Financial data tool** — add stock/revenue API for quantitative analysis
- 🔁 **Revision loop** — if Reviewer says REVISION NEEDED, automatically loop back to Writer
- 🌐 **MCP tool servers** — expose search and news tools as proper MCP servers
- 🚀 **Deploy to Streamlit Cloud** — make it publicly accessible
- 📧 **Email delivery** — automatically email the report when complete
