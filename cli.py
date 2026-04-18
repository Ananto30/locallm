#!/usr/bin/env python3
"""
Interactive CLI Chat Application with Crawl4AI Search
Maintains conversation context and allows multi-turn interactions.

This is a thin CLI wrapper around the Orchestrator.
The core conversation logic is in orchestrator.py
"""

import sys
from orchestrator import Orchestrator
from cli_display import CLIDisplay


class ChatApp:
    """CLI interface for the conversation orchestrator."""

    def __init__(self, model="qwen3.5:4b"):
        self.orchestrator = Orchestrator(model=model)
        self.display = CLIDisplay()

    def process_user_input(self, user_input: str):
        """Process user input by delegating to orchestrator and handling events."""
        thinking_started = False
        content_started = False
        followup_started = False
        
        for event in self.orchestrator.process_input(user_input):
            event_type = event.get("type")
            data = event.get("data")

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
                self.display.display_stream_end() if (thinking_started or content_started) else None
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

                # Process regular user input
                self.process_user_input(user_input)

            except KeyboardInterrupt:
                self.display.show_interrupted()
                sys.exit(0)


def main():
    """Entry point"""
    # app = ChatApp(model='qwen3.5:4b')
    app = ChatApp(model="qwen3.5:9b")
    app.run()


if __name__ == "__main__":
    main()
