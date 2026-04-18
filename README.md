# MyOllama - AI Search Agent with Crawl4AI

A Python-based AI agent that integrates Ollama's language models with Crawl4AI for **API-key-free internet search**.

## Features

- **No API Keys Required**: Uses Crawl4AI to search the internet without needing expensive API subscriptions
- **Automatic Web Search**: When you ask a question requiring internet information, the agent automatically searches and retrieves relevant content
- **Source Annotations**: Results include clear source attribution showing where information came from
- **Thinking Mode**: Ollama's reasoning capability is enabled to think through problems before responding
- **Tool Integration**: Seamlessly integrates web search and content fetching as callable tools

## Project Structure

- **search.py**: Main chat loop that orchestrates Ollama with web search tools
- **search_agent.py**: Crawl4AI-based search implementation with tool definitions
- **web.py**: Example Crawl4AI usage for fetching specific URLs
- **main.py**: Entry point

## Installation

```bash
# Create virtual environment (optional)
python -m venv .venv
.venv\Scripts\activate

# Install dependencies using uv
uv sync

# Or with pip
pip install -r requirements.txt
```

## Dependencies

- **ollama**: Local Ollama language model integration
- **crawl4ai**: Web scraping and search without API keys

## Usage

### Run the Interactive CLI Chat App (Recommended)

```bash
python cli.py
```

This launches an interactive chat where you can:
- ✅ Ask multiple questions in one session
- ✅ Maintain full conversation context
- ✅ Continue multi-turn conversations
- ✅ Get automatic internet search when needed

**Available Commands:**
- `/clear` - Clear conversation history
- `/history` - View conversation history
- `/exit` - Exit the app

**Example:**
```
You: what is the latest news about AI?
[Ollama searches the web and responds]

You: Can you tell me more about that?
[Context from previous message is maintained]
```

### Run the One-Shot Search Script

For quick testing, you can still use the original script:

```bash
python search.py
```

This asks one question ("what is ollama's new engine") and exits. 
Edit the message in `search.py` to customize the query.

### Available Tools

#### web_search(query: str) -> str
Searches the internet for information using Crawl4AI and DuckDuckGo.
- **Input**: Search query string
- **Output**: Search results with source annotation

#### web_fetch(url: str) -> str
Fetches and extracts content from a specific URL.
- **Input**: URL to fetch
- **Output**: Extracted markdown content with source annotation

## How It Works

1. **Query Processing**: Your question is sent to Ollama (qwen3.5:4b model)
2. **Thinking**: Ollama thinks about the question in silent mode
3. **Tool Decision**: If the question needs internet data, Ollama calls the appropriate tool
4. **Search Execution**: Crawl4AI searches the web or fetches URLs without API keys
5. **Answer Generation**: Ollama combines its knowledge with search results to provide annotated answers
6. **Iteration**: The loop continues until Ollama finishes (no more tool calls)

## Model Requirements

- Ollama must be installed and running locally
- Model used: `qwen3.5:4b` (can be changed in search.py)
- Pull the model with: `ollama pull qwen3.5:4b`

## Example

```
User: "what is ollama's new engine"
↓
Ollama: [Thinking...]
↓
Ollama: Calls web_search("ollama new engine")
↓
Crawl4AI: Returns search results from DuckDuckGo
↓
Ollama: Processes results and returns annotated answer
↓
Output: Answer with [Source: ...] annotations
```

## Benefits

✅ No API keys needed
✅ Free internet search capability
✅ Source-attributed answers
✅ Local model execution
✅ Reasoning transparency (thinking mode)
✅ Automatic tool calling when needed

## Troubleshooting

- **"Model not found"**: Run `ollama pull qwen3.5:4b`
- **"Connection refused"**: Ensure Ollama is running (`ollama serve`)
- **Slow searches**: Crawl4AI may take time on first run; results are more accurate
- **Empty results**: The webpage might be JavaScript-heavy; try a specific URL fetch instead

## Future Enhancements

- Multi-model support
- Caching of search results
- Custom search filters
- URL whitelist/blacklist functionality
