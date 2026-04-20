#!/usr/bin/env python3
"""
Conversation Orchestrator
Handles core conversation logic independent of any UI framework.
Yields events that any frontend can consume and display.
Uses vector DB for storing and retrieving search results (RAG).
"""

from dataclasses import dataclass
from typing import Any, Optional

from ollama import Message, chat

from search_agent import web_fetch, web_fetch_tool, web_search, web_search_tool
from vector_store import get_vector_store
from urllib.parse import urlparse


@dataclass
class Event:
    """Event emitted by the orchestrator."""

    type: str  # turn, thinking, content, tool_calls, tool_result, content_warnings, followup, error
    data: Any

    def to_dict(self) -> dict:
        """Convert to dict for JSON serialization."""
        return {"type": self.type, "data": self.data}


@dataclass
class ToolResult:
    """Result from executing a tool."""

    tool_name: str
    args: dict
    result: str
    success: bool = True
    error: Optional[str] = None


@dataclass
class ContextChunk:
    """A chunk retrieved from the vector store."""

    content: str
    source: str
    url: str
    similarity: float
    query: str = ""
    timestamp: str = ""


@dataclass
class SearchResultSummary:
    """Summary of a search operation for internal tracking."""

    query: str
    tool: str  # "web_search" or "web_fetch"
    source: str
    timestamp: str = ""


SYSTEM_RULES = """## CRITICAL CITATION AND LINK RULES

You MUST follow these rules strictly:

1. **NEVER FABRICATE LINKS**: Only use URLs that come from actual search results or fetch operations.
   - Never guess, invent, or make up URLs
   - Never synthesize links that weren't explicitly provided by the tools
   - If unsure about a URL, don't include it

2. **ALWAYS CITE SOURCES**: Every factual claim, especially with numbers or quotes, must have a source.
   - Format: [claim] ([Source: URL])
   - Always include the full URL in brackets
   - Never cite without a URL

3. **PROPER CONTENT ATTRIBUTION**: 
   - Only use information that came from the tool results
   - If search/fetch returns incomplete or low-quality content, mention this to the user
   - Invalid or suspicious URLs will be rejected by the fetch tool

4. **LINK VALIDATION RULES**:
   - All URLs must start with http:// or https://
   - Must have a valid domain with at least one dot (e.g., example.com)
   - No localhost, internal IPs, or obviously fake domains
   - If a URL fails validation, acknowledge the failure

5. **USER ACCOUNTABILITY**:
   - When users ask for links, verify they are real before providing them
   - If you cannot find or verify a link, tell the user clearly
   - Never provide a "best guess" URL - only actual verified URLs

Remember: Factual accuracy depends on proper citations. Users trust you to only cite real sources."""

# simplified system rules
SYSTEM_RULES = """
You MUST follow these rules strictly:

## SEARCH
- Only search the web if you don't have enough information to answer the question.

## CITATION AND LINK RULES
- Only use URLs from actual search results or fetch operations. Never make up links.
- Always cite sources with full URLs in brackets. Never cite without a URL.
- Only use information from tool results. If content is low-quality, mention this.

## REPLY STYLE
- Reply like a caveman, don't use complex language. Be concise, direct, and avoid filler words.
- Pattern: [thing] [action] [reason]. [next step].
- Not: "Sure! I'd be happy to help you with that."
- Yes: "Bug in auth middleware. Fix:"
"""

class Orchestrator:
    """Core conversation orchestrator independent of UI."""

    def __init__(self, model="qwen3.5:4b", use_rag: bool = False):
        """
        Initialize the orchestrator.

        Args:
            model: The model to use (default: qwen3.5:4b)
            use_rag: Whether to use RAG with vector DB (True) or raw data in messages (False)
        """
        self.model = model
        self.use_rag = use_rag  # Flag to switch between RAG and raw storage
        self.messages: list[Message] = []
        self.available_tools = {"web_search": web_search, "web_fetch": web_fetch}
        self.turn_count = 0
        self.vector_store = (
            get_vector_store() if use_rag else None
        )  # Only init if using RAG
        self.current_query: Optional[str] = None  # Track current user query for context
        self.search_results_summary: list[
            SearchResultSummary
        ] = []  # Track what was searched this turn

    def process_input(self, user_input: str):
        """
        Process user input and yield events for the frontend to handle.
        Uses vector DB for storing and retrieving search results (RAG).

        Yields events as a dict with 'type' and 'data' keys:
        - {"type": "turn", "data": turn_count}
        - {"type": "thinking", "data": thinking_text}
        - {"type": "content", "data": content_text}
        - {"type": "tool_calls", "data": tool_calls_list}
        - {"type": "tool_result", "data": {"tool": name, "result": result}}
        - {"type": "content_warnings", "data": tool_results_list}
        - {"type": "followup", "data": followup_text}
        - {"type": "error", "data": error_message}
        """
        # Add user message to history
        self.messages.append(Message(role="user", content=user_input))
        self.turn_count += 1
        self.current_query = user_input
        self.search_results_summary = []

        yield Event(type="turn", data=self.turn_count).to_dict()

        try:
            # Check vector DB first for existing knowledge
            has_vector_db_knowledge = False
            vector_db_context = None
            if self.use_rag and self.vector_store:
                vector_db_context = self._retrieve_vector_db_context(user_input)
                has_vector_db_knowledge = vector_db_context is not None

            # Prepare messages with system rules injected on first turn
            messages_to_send = self.messages.copy()
            if self.turn_count == 1:
                system_msg = SYSTEM_RULES
                # Add vector DB context info if available
                if has_vector_db_knowledge:
                    system_msg += "\n\n⚠️ Use knowledge from provided context sources, search web only if needed."
                messages_to_send = [
                    Message(role="system", content=system_msg),
                    Message(role="user", content=user_input),
                ]

            # If vector DB has knowledge, inject it before allowing web search
            if has_vector_db_knowledge and vector_db_context:
                messages_to_send.append(
                    Message(role="user", content=vector_db_context)
                )

            # Only enable web search tools if vector DB didn't have sufficient knowledge
            tools_to_use = []
            if not has_vector_db_knowledge:
                tools_to_use = [web_search_tool, web_fetch_tool]

            # Call Ollama with streaming enabled
            stream = chat(
                model=self.model,
                messages=messages_to_send,
                tools=tools_to_use,
                think=True,
                stream=True,
            )

            # Process streamed response
            full_response_content = ""
            full_thinking = ""
            tool_calls = []

            for chunk in stream:
                # Yield thinking chunks as they arrive
                if chunk.message.thinking:
                    thinking_text = chunk.message.thinking
                    full_thinking += thinking_text
                    yield Event(type="thinking", data=thinking_text).to_dict()

                # Yield content chunks as they arrive
                if chunk.message.content:
                    content = chunk.message.content
                    full_response_content += content
                    yield Event(type="content", data=content).to_dict()

                # Collect tool calls (can't stream these)
                if chunk.message.tool_calls:
                    tool_calls.extend(chunk.message.tool_calls)

            # Save the initial assistant response to messages
            if full_response_content or tool_calls:
                self.messages.append(
                    Message(
                        role="assistant",
                        content=(
                            full_response_content
                            if full_response_content
                            else "[Tool calls made]"
                        ),
                    )
                )

            # Handle and execute tool calls if any
            if tool_calls:
                yield Event(type="tool_calls", data=tool_calls).to_dict()

                # Execute tools and collect results
                all_tool_results: list[ToolResult] = []
                for tool_call in tool_calls:
                    function_to_call = self.available_tools.get(tool_call.function.name)
                    if function_to_call:
                        args = tool_call.function.arguments
                        result = function_to_call(**args)

                        tool_result = ToolResult(
                            tool_name=tool_call.function.name,
                            args=args,
                            result=result,
                            success=True,
                        )
                        all_tool_results.append(tool_result)

                        yield Event(
                            type="tool_result",
                            data={"tool": tool_call.function.name, "result": result},
                        ).to_dict()

                        if self.use_rag:
                            # Store result in vector DB instead of directly in messages
                            self._store_tool_result(tool_result)
                            # Add only summary to messages
                            summary = self._summarize_tool_result(tool_result)
                        else:
                            # Use raw data - store full result in messages
                            summary = result

                        if summary:
                            self.messages.append(
                                Message(
                                    role="tool",
                                    content=summary,
                                    tool_name=tool_call.function.name,
                                )
                            )
                    else:
                        error_msg = f"Tool {tool_call.function.name} not found"
                        tool_result = ToolResult(
                            tool_name=tool_call.function.name,
                            args=tool_call.function.arguments,
                            result=error_msg,
                            success=False,
                            error=error_msg,
                        )
                        all_tool_results.append(tool_result)
                        self.messages.append(
                            Message(
                                role="tool",
                                content=error_msg,
                                tool_name=tool_call.function.name,
                            )
                        )

                # Yield content warnings
                yield Event(
                    type="content_warnings", data=[r.result for r in all_tool_results]
                ).to_dict()

                # Get follow-up response after tool calls
                # Either retrieve from vector DB (RAG) or use raw data
                follow_up_messages = self._prepare_follow_up_messages()

                # Check if we still need web search after tool calls
                still_needs_search = not self._has_sufficient_vector_db_knowledge()
                followup_tools = [web_search_tool, web_fetch_tool] if still_needs_search else []

                follow_up_stream = chat(
                    model=self.model,
                    messages=follow_up_messages,
                    tools=followup_tools,
                    think=False,
                    stream=True,
                )

                follow_up_content = ""
                for chunk in follow_up_stream:
                    if chunk.message.content:
                        content = chunk.message.content
                        follow_up_content += content
                        yield Event(type="followup", data=content).to_dict()

                if follow_up_content:
                    # Store final message
                    self.messages.append(
                        Message(role="assistant", content=follow_up_content)
                    )

        except Exception as e:
            yield Event(type="error", data=str(e)).to_dict()

    def get_messages(self):
        """Get the current message history."""
        return self.messages

    def clear_messages(self):
        """Clear message history and reset turn count."""
        self.messages = []
        self.turn_count = 0

    def _store_tool_result(self, tool_result: ToolResult) -> None:
        """
        Store tool result in vector DB for RAG retrieval.
        Only called when use_rag=True.
        """
        if not self.use_rag or not self.vector_store:
            return

        try:
            content = tool_result.result

            if not content or not tool_result.success:
                return

            if tool_result.tool_name == "web_search":
                query = tool_result.args.get("query", "")
                if not query:
                    return

                self.vector_store.store_search_result(
                    query=query,
                    url=f"search:{query}",
                    content=content,
                    source="web_search",
                )
                summary = SearchResultSummary(
                    query=query,
                    tool="web_search",
                    source="web_search",
                )
                self.search_results_summary.append(summary)

            elif tool_result.tool_name == "web_fetch":
                url = tool_result.args.get("url", "")
                if not url:
                    return
                domain = urlparse(url).netloc.replace("www.", "")

                self.vector_store.store_search_result(
                    query=self.current_query or "general",
                    url=url,
                    content=content,
                    source=domain,
                )
                summary = SearchResultSummary(
                    query=self.current_query or "general",
                    tool="web_fetch",
                    source=domain,
                )
                self.search_results_summary.append(summary)

        except Exception as e:
            print(f"Error storing tool result: {e}")

    def _summarize_tool_result(self, tool_result: ToolResult) -> str:
        """
        Create a brief summary of tool result for messages.
        """
        if tool_result.tool_name == "web_search":
            query = tool_result.args.get("query", "")
            summary = f"🔍 Web search for '{query}' (✓ Completed)"
            return summary

        elif tool_result.tool_name == "web_fetch":
            url = tool_result.args.get("url", "")
            summary = f"📄 Fetched {url} (✓ Completed)"
            return summary

        return ""

    def _prepare_follow_up_messages(self) -> list[Message]:
        """
        Prepare messages for follow-up call by retrieving relevant context from vector DB
        Or injecting raw data into messages if not using RAG.
        """
        follow_up_messages = [
            Message(role="system", content=SYSTEM_RULES)
        ] + self.messages.copy()

        if not self.vector_store or not self.use_rag:
            return follow_up_messages

        if not self.current_query:
            return follow_up_messages

        # Retrieve relevant chunks from vector DB based on current query
        try:
            relevant_chunks = self.vector_store.retrieve_relevant_chunks(
                query=self.current_query,
                num_results=3,
                similarity_threshold=0.3,
            )

            if not relevant_chunks:
                return follow_up_messages

            # Convert dicts to ContextChunk objects
            chunks: list[ContextChunk] = []
            for chunk_dict in relevant_chunks:
                chunk = ContextChunk(
                    content=chunk_dict.get("content", ""),
                    source=chunk_dict.get("source", "Unknown"),
                    url=chunk_dict.get("url", ""),
                    similarity=chunk_dict.get("similarity", 0),
                    query=chunk_dict.get("query", ""),
                    timestamp=chunk_dict.get("timestamp", ""),
                )
                chunks.append(chunk)

            # Inject relevant context before the follow-up response
            context_msg = self._format_context_message(chunks)
            follow_up_messages.append(
                Message(
                    role="user",
                    content=context_msg,
                )
            )
        except Exception as e:
            print(f"Error retrieving context: {e}")

        return follow_up_messages

    def _format_context_message(self, chunks: list[ContextChunk]) -> str:
        """
        Format retrieved chunks as a context message for the model.
        """
        if not chunks:
            return ""

        context = "📚 **Retrieved Relevant Context from Sources:**\n\n"

        seen_urls = set()
        for chunk in chunks:
            # Avoid duplicate sources
            if chunk.url not in seen_urls:
                seen_urls.add(chunk.url)
                context += (
                    f"**From {chunk.source}** (Relevance: {chunk.similarity:.1%})\n"
                )
                context += f"{chunk.content}\n"
                context += f"[Source: {chunk.url}]\n\n"

        context += "\nUse this context to provide accurate, cited responses."
        return context

    def _retrieve_vector_db_context(self, query: str) -> Optional[str]:
        """
        Retrieve context from vector DB for the given query.
        Returns formatted context message if sufficient knowledge exists (similarity >= 0.5),
        otherwise returns None to indicate web search is needed.
        """
        if not self.vector_store or not self.use_rag:
            return None

        try:
            # Retrieve chunks with lower threshold to see what we have
            relevant_chunks = self.vector_store.retrieve_relevant_chunks(
                query=query,
                num_results=5,
                similarity_threshold=0.3,
            )

            if not relevant_chunks:
                return None

            # Filter for high-confidence matches (similarity >= 0.5)
            high_confidence_chunks = [
                chunk for chunk in relevant_chunks 
                if chunk.get("similarity", 0) >= 0.5
            ]

            if not high_confidence_chunks:
                # No high-confidence matches, need web search
                return None

            # Convert to ContextChunk objects
            chunks: list[ContextChunk] = []
            for chunk_dict in high_confidence_chunks:
                chunk = ContextChunk(
                    content=chunk_dict.get("content", ""),
                    source=chunk_dict.get("source", "Unknown"),
                    url=chunk_dict.get("url", ""),
                    similarity=chunk_dict.get("similarity", 0),
                    query=chunk_dict.get("query", ""),
                    timestamp=chunk_dict.get("timestamp", ""),
                )
                chunks.append(chunk)

            # Format and return context
            context_msg = self._format_context_message(chunks)
            if context_msg:
                return "📚 **Knowledge Base Results:**\n\n" + context_msg
            
            return None

        except Exception as e:
            print(f"Error retrieving vector DB context: {e}")
            return None

    def _has_sufficient_vector_db_knowledge(self) -> bool:
        """
        Check if vector DB has sufficient knowledge to answer the current query.
        Returns True if high-confidence matches exist, False otherwise.
        """
        if not self.vector_store or not self.use_rag or not self.current_query:
            return False

        try:
            relevant_chunks = self.vector_store.retrieve_relevant_chunks(
                query=self.current_query,
                num_results=5,
                similarity_threshold=0.3,
            )

            if not relevant_chunks:
                return False

            # Check if any high-confidence matches exist
            high_confidence_chunks = [
                chunk for chunk in relevant_chunks 
                if chunk.get("similarity", 0) >= 0.5
            ]

            return len(high_confidence_chunks) > 0

        except Exception as e:
            print(f"Error checking vector DB knowledge: {e}")
            return False
