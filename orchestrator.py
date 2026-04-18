#!/usr/bin/env python3
"""
Conversation Orchestrator
Handles core conversation logic independent of any UI framework.
Yields events that any frontend can consume and display.
"""

from ollama import chat
from search_agent import web_search, web_fetch, web_search_tool, web_fetch_tool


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


class Orchestrator:
    """Core conversation orchestrator independent of UI."""

    def __init__(self, model="qwen3.5:4b"):
        self.model = model
        self.messages = []
        self.available_tools = {"web_search": web_search, "web_fetch": web_fetch}
        self.turn_count = 0

    def process_input(self, user_input: str):
        """
        Process user input and yield events for the frontend to handle.
        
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
        self.messages.append({"role": "user", "content": user_input})
        self.turn_count += 1

        yield {"type": "turn", "data": self.turn_count}

        try:
            # Prepare messages with system rules injected on first turn
            messages_to_send = self.messages.copy()
            if self.turn_count == 1:
                messages_to_send = [
                    {"role": "system", "content": SYSTEM_RULES},
                    {"role": "user", "content": user_input},
                ]

            # Call Ollama with streaming enabled
            stream = chat(
                model=self.model,
                messages=messages_to_send,
                tools=[web_search_tool, web_fetch_tool],
                think=True,
                stream=True,
            )

            # Process streamed response
            full_response_content = ""
            full_thinking = ""
            tool_calls = []

            for chunk in stream:
                # Yield thinking chunks as they arrive
                if chunk["message"].get("thinking"):
                    thinking_text = chunk["message"]["thinking"]
                    full_thinking += thinking_text
                    yield {"type": "thinking", "data": thinking_text}

                # Yield content chunks as they arrive
                if chunk["message"].get("content"):
                    content = chunk["message"]["content"]
                    full_response_content += content
                    yield {"type": "content", "data": content}

                # Collect tool calls (can't stream these)
                if chunk["message"].get("tool_calls"):
                    tool_calls.extend(chunk["message"]["tool_calls"])

            # Save the initial assistant response to messages
            if full_response_content or tool_calls:
                self.messages.append(
                    {
                        "role": "assistant",
                        "content": full_response_content
                        if full_response_content
                        else "[Tool calls made]",
                    }
                )

            # Handle and execute tool calls if any
            if tool_calls:
                yield {"type": "tool_calls", "data": tool_calls}

                # Execute tools and collect results
                all_tool_results = []
                for tool_call in tool_calls:
                    function_to_call = self.available_tools.get(tool_call.function.name)
                    if function_to_call:
                        args = tool_call.function.arguments
                        result = function_to_call(**args)
                        all_tool_results.append(result)
                        
                        yield {
                            "type": "tool_result",
                            "data": {"tool": tool_call.function.name, "result": result},
                        }
                        
                        # Add tool result to messages
                        self.messages.append(
                            {
                                "role": "tool",
                                "content": str(result),
                                "tool_name": tool_call.function.name,
                            }
                        )
                    else:
                        error_msg = f"Tool {tool_call.function.name} not found"
                        self.messages.append(
                            {
                                "role": "tool",
                                "content": error_msg,
                                "tool_name": tool_call.function.name,
                            }
                        )

                # Yield content warnings
                yield {"type": "content_warnings", "data": all_tool_results}

                # Get follow-up response after tool calls
                follow_up_messages = [
                    {"role": "system", "content": SYSTEM_RULES}
                ] + self.messages

                follow_up_stream = chat(
                    model=self.model,
                    messages=follow_up_messages,
                    tools=[web_search_tool, web_fetch_tool],
                    think=False,
                    stream=True,
                )

                follow_up_content = ""
                for chunk in follow_up_stream:
                    if chunk["message"].get("content"):
                        content = chunk["message"]["content"]
                        follow_up_content += content
                        yield {"type": "followup", "data": content}

                if follow_up_content:
                    # Store final message
                    self.messages.append(
                        {"role": "assistant", "content": follow_up_content}
                    )

        except Exception as e:
            yield {"type": "error", "data": str(e)}

    def get_messages(self):
        """Get the current message history."""
        return self.messages

    def clear_messages(self):
        """Clear message history and reset turn count."""
        self.messages = []
        self.turn_count = 0

    def get_turn_count(self):
        """Get the current turn count."""
        return self.turn_count
