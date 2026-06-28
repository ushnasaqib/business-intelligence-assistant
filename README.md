# 🤖 Business Intelligence Assistant — CrewAI

A multi-agent Business Intelligence system built with **CrewAI**, **LangFuse observability**, **fallback resilience**, and a **Gradio UI**. Given a company name or industry topic, it automatically researches, analyses, writes, and reviews a professional BI report.

---

## Use Case

Business analysts and executives need timely intelligence on companies and markets. This system automates the full research-to-report pipeline using four specialised AI agents working in sequence — replacing hours of manual research with a 2-3 minute automated workflow.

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
  Gradio UI + Langfuse Traces
```

**Process type:** Sequential — each agent receives the output of all previous agents as context.

---

## Fallback Implementation

| Scenario | Fallback Action |
|----------|----------------|
| Tavily API fails | Switch to DuckDuckGo (no API key needed) |
| NewsAPI fails | Switch to Tavily news topic search |
| GPT-4o-mini unavailable | Switch to GPT-3.5-turbo automatically |
| Tool call fails (retries=2) | Retry with delay, then use cached result |
| Report quality score < 60 | Flag issues, log to Langfuse, warn user |
| Any agent crash | `graceful_error()` returns safe message instead of crash |

**Tested failure scenario:** Set an invalid Tavily API key → system automatically falls back to DuckDuckGo and completes the run successfully.

---

## Langfuse Observability

The system tracks:
- ✅ Full run trace per topic
- ✅ Per-agent spans with duration and status
- ✅ Tool call logs (input + output)
- ✅ Fallback events (WARNING level)
- ✅ Output validation score
- ✅ LLM token usage and cost estimate

View traces at: [cloud.langfuse.com](https://cloud.langfuse.com)

---

## MCP (Model Context Protocol) Discussion

### What is MCP?
MCP is a standardised protocol for connecting AI agents to external tools and data sources, similar to how USB standardised device connections.

### How this project could benefit from MCP:

| Current Approach | With MCP |
|-----------------|----------|
| Tools hardcoded in Python | Tools exposed as MCP servers, swappable at runtime |
| API keys in `.env` | MCP server handles auth, agents never see keys |
| Custom retry logic per tool | MCP transport layer handles reliability |
| Single agent framework (CrewAI) | Any agent framework can use the same MCP tools |

### Which parts would benefit most:
1. **Web Search Tool** → expose as `mcp://search-server` — any agent or framework connects instantly
2. **News Tool** → `mcp://news-server` — standardised news interface across multiple providers
3. **Future: Database Tool** → `mcp://database-server` — agents query internal data without custom connectors

---

## APIs Used

| API | Free Tier | Purpose |
|-----|-----------|---------|
| [OpenAI](https://platform.openai.com) | ❌ Paid | LLM backbone |
| [Tavily](https://tavily.com) | ✅ Yes | Web search |
| [NewsAPI](https://newsapi.org) | ✅ Yes | News articles |
| [Langfuse](https://cloud.langfuse.com) | ✅ Yes | Observability |

---

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up API keys
```bash
cp .env.example .env
# Fill in your keys in .env
```

### 3. Run the Gradio app
```bash
python app.py
# Open: http://localhost:7860
```

### 4. (Optional) Run via CLI
```python
from crew import run_bi_crew
result = run_bi_crew("Apple Inc")
print(result["report"])
```

---

## Example Prompts

```
Tesla Inc
OpenAI
Saudi Aramco
Netflix
Electric Vehicle Industry 2025
Global AI Chip Market
```

---

## Project Structure

```
bi-assistant/
├── app.py                    # Gradio UI
├── crew.py                   # CrewAI orchestration
├── agents.py                 # Agent definitions
├── tasks.py                  # Task definitions
├── tools/
│   ├── search_tool.py        # Web search (Tavily + DuckDuckGo fallback)
│   ├── news_tool.py          # News fetch (NewsAPI + Tavily fallback)
│   └── custom_tool.py        # Custom Python summarizer
├── fallback/
│   └── fallback_handler.py   # LLM fallback, retry decorator, validation
├── monitoring/
│   └── langfuse_config.py    # Langfuse tracing setup
├── outputs/
│   └── sample_result.md      # Example generated report
├── requirements.txt
├── .env.example
└── README.md
```

---

## Challenges

- **CrewAI context passing** — ensuring each agent receives prior outputs required explicit `context=[...]` configuration on tasks.
- **Langfuse async flush** — traces weren't appearing until adding `client.flush()` at the end of each run.
- **Fallback chain ordering** — deciding when to retry vs. immediately fall back required tuning delay and retry counts.

---

## Future Improvements

- 🗄 **RAG integration** — add a vector database tool for searching internal company documents
- 📧 **Email delivery** — automatically email the report when complete
- 🌐 **MCP tool servers** — expose search and news tools as proper MCP servers
- 📊 **Financial data tool** — add a stock/financial API for quantitative analysis
- 🔁 **Revision loop** — if Reviewer says REVISION NEEDED, automatically loop back to Writer
