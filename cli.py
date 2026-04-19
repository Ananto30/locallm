#!/usr/bin/env python3
"""
Interactive CLI Chat Application with Crawl4AI Search
Maintains conversation context and allows multi-turn interactions.

This is a thin CLI wrapper around the Orchestrator.
The core conversation logic is in orchestrator.py
"""

import sys

from cli_display import CLIDisplay
from orchestrator import Orchestrator


class ChatApp:
    """CLI interface for the conversation orchestrator."""

    def __init__(self, model="qwen3.5:9b", use_rag: bool = False):
        """
        Initialize the chat app.

        Args:
            model: The model to use
            use_rag: Whether to use RAG with vector DB (True) or raw data in messages (False)
        """
        self.orchestrator = Orchestrator(model=model, use_rag=use_rag)
        self.display = CLIDisplay()

    def process_user_input(self, user_input: str):
        """Process user input by delegating to orchestrator and handling events."""
        thinking_started = False
        content_started = False
        followup_started = False

        for event in self.orchestrator.process_input(user_input):
            event_type = event.get("type")
            data = event.get("data")

            if not event_type:
                self.display.show_error("Received event without type")
                continue
            if not data:
                self.display.show_error(
                    f"Received event of type '{event_type}' without data"
                )
                continue

            if event_type == "turn":
                self.display.display_turn(data)

            elif event_type == "thinking":
                if not thinking_started:
                    self.display.display_thinking_start()
                    thinking_started = True
                self.display.display_thinking_chunk(data)

            elif event_type == "content":
                if not content_started:
                    self.display.display_assistant_start()
                    content_started = True
                self.display.display_content_chunk(data)

            elif event_type == "tool_calls":
                (
                    self.display.display_stream_end()
                    if (thinking_started or content_started)
                    else None
                )
                self.display.display_tool_calls(data)

            elif event_type == "tool_result":
                tool_name = data.get("tool")
                result = data.get("result")
                self.display.display_result(result, tool_name)

            elif event_type == "content_warnings":
                self.display.display_content_warnings(data)

            elif event_type == "followup":
                if not followup_started:
                    self.display.display_followup_start()
                    followup_started = True
                self.display.display_content_chunk(data)

            elif event_type == "error":
                self.display.show_error(data)

        # Add final newline after streaming is complete
        self.display.display_stream_end()

    def show_history(self):
        """Display conversation history"""
        message_history = self.orchestrator.get_messages()
        self.display.show_history(message_history)

    def clear_history(self):
        """Clear conversation history"""
        self.orchestrator.clear_messages()
        self.display.show_cleared_message()

    def run(self):
        """Main CLI loop"""
        self.display.display_welcome()
        self.display.display_citation_rules()

        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.lower() == "/exit":
                    self.display.show_goodbye()
                    sys.exit(0)

                elif user_input.lower() == "/clear":
                    self.clear_history()
                    continue

                elif user_input.lower() == "/history":
                    self.show_history()
                    continue

                elif user_input.lower() == "/mode":
                    mode = (
                        "RAG (Vector DB)" if self.orchestrator.use_rag else "Raw Data"
                    )
                    print(f"📊 Current mode: {mode}")
                    continue

                elif user_input.lower() == "/toggle-rag":
                    self.orchestrator.use_rag = not self.orchestrator.use_rag
                    if self.orchestrator.use_rag:
                        from vector_store import get_vector_store

                        self.orchestrator.vector_store = get_vector_store()
                        print("✅ Switched to RAG mode (Vector DB)")
                    else:
                        self.orchestrator.vector_store = None
                        print("✅ Switched to Raw Data mode")
                    continue

                # Process regular user input
                self.process_user_input(user_input)

            except KeyboardInterrupt:
                self.display.show_interrupted()
                sys.exit(0)


def main():
    """Entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Interactive CLI Chat with RAG")
    parser.add_argument(
        "--model", default="qwen3.5:9b", help="Model to use (default: qwen3.5:9b)"
    )
    parser.add_argument(
        "--no-rag", action="store_false", help="Disable RAG (use raw data in messages)"
    )

    args = parser.parse_args()

    # app = ChatApp(model='qwen3.5:4b', use_rag=True)  # RAG mode
    # app = ChatApp(model='qwen3.5:9b', use_rag=False)  # Raw mode
    app = ChatApp(model=args.model, use_rag=not args.no_rag)
    app.run()


if __name__ == "__main__":
    main()
