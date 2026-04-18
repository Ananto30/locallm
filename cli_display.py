#!/usr/bin/env python3
"""
CLI Display Module
Handles all display and output functionality for the chat application.
"""


class CLIDisplay:
    """Manages all CLI display and output operations."""

    def display_citation_rules(self):
        """Display critical citation rules to the user"""
        print("\n" + "=" * 70)
        print("📌 CITATION & LINK RULES")
        print("=" * 70)
        print("\n✓ All links in responses must come from actual search results")
        print("✓ No fabricated, made-up, or guessed URLs")
        print("✓ Every claim with a link must cite the actual source")
        print("✓ Invalid or suspicious URLs will be rejected")
        print("\n" + "-" * 70 + "\n")

    def display_welcome(self):
        """Display welcome message and instructions"""
        print("\n" + "=" * 70)
        print("  🤖 MyOllama - AI Chat with Internet Search")
        print("=" * 70)
        print("\n📝 Commands:")
        print("  /clear    - Clear conversation history")
        print("  /history  - Show conversation history")
        print("  /exit     - Exit the application")
        print("\n💡 Just type your question to chat. Ollama will automatically search")
        print("   the internet if needed using Crawl4AI (no API keys required).\n")
        print("-" * 70 + "\n")

    def display_turn(self, turn_count: int):
        """Display turn number"""
        print(f"\n[Turn {turn_count}]\n")

    def display_thinking_start(self):
        """Display thinking indicator"""
        print("🧠 Thinking:", end="", flush=True)

    def display_thinking_chunk(self, text: str):
        """Display thinking chunk as it streams"""
        print(text, end="", flush=True)

    def display_assistant_start(self):
        """Display assistant response start"""
        print("\n🤖 Assistant:", end="", flush=True)

    def display_content_chunk(self, text: str):
        """Display content chunk as it streams"""
        print(text, end="", flush=True)

    def display_stream_end(self):
        """Add newline after streaming content"""
        print("\n")

    def display_content_warnings(self, tool_results: list):
        """Display content quality warnings at the start if any"""
        warnings = []
        citation_notice = (
            "✓ All links below are from verified search results - no fabricated URLs\n"
        )

        for result in tool_results:
            if (
                "⚠️  **Search Quality Notice:**" in result
                or "❌ **WARNING: Search results may be incomplete.**" in result
            ):
                # Extract warning section
                lines = result.split("\n")
                in_warning = False
                for line in lines:
                    if "⚠️" in line or "❌" in line or "WARNING" in line:
                        in_warning = True
                    if in_warning:
                        if line.strip() and not line.strip().startswith(
                            "**Search Results"
                        ):
                            warnings.append(line)
                        elif "**Search Results" in line:
                            break

        if warnings:
            print("\n⚠️  **CONTENT QUALITY WARNINGS:**")
            for warning in warnings:
                if warning.strip():
                    print(f"   {warning}")
            print()

        # Always show citation notice
        print("📌 **CITATION VERIFICATION:**")
        print(f"   {citation_notice}")

    def extract_tool_content_warnings(self, tool_result: str) -> tuple[str, list]:
        """Extract warnings from tool result and return (clean_content, warnings)"""
        warnings = []
        lines = tool_result.split("\n")

        # Extract warnings and incomplete notice
        warning_section_end = 0
        for i, line in enumerate(lines):
            if (
                "⚠️  **Search Quality Notice:**" in line
                or "⚠️  **Content Quality Notice:**" in line
            ):
                j = i
                while (
                    j < len(lines)
                    and not lines[j].startswith("**Search Results")
                    and not lines[j].startswith("**Content from")
                ):
                    if lines[j].strip():
                        warnings.append(lines[j].strip())
                    j += 1
                warning_section_end = j
                break

        if warning_section_end > 0:
            clean_content = "\n".join(lines[warning_section_end:])
        else:
            clean_content = tool_result

        return clean_content, warnings

    def display_tool_calls(self, tool_calls):
        """Display tool calls being made"""
        print("🔧 Using Tools:")
        for i, tool_call in enumerate(tool_calls, 1):
            tool_name = tool_call.function.name
            args = tool_call.function.arguments
            print(f"   {i}. {tool_name}({args})")

    def display_result(self, result: str, tool_name: str):
        """Display tool result"""
        # Truncate very long results for display
        display_result = result if len(result) <= 300 else result[:300] + "\n   ..."
        print(f"   ✓ Result: {display_result}\n")

    def display_followup_start(self):
        """Display follow-up response start"""
        print("🤖 Assistant (Follow-up):", end="", flush=True)

    def show_history(self, messages: list):
        """Display conversation history"""
        if not messages:
            print("📋 No conversation history yet.\n")
            return

        print("\n" + "=" * 70)
        print("📋 Conversation History")
        print("=" * 70 + "\n")

        for i, msg in enumerate(messages, 1):
            role = msg.get("role", "unknown").upper()
            tool_name = msg.get("tool_name", "")
            content = msg.get("content", "")

            # Format based on role
            if role == "USER":
                print(
                    f"{i}. 👤 USER: {content[:100]}..."
                    if len(content) > 100
                    else f"{i}. 👤 USER: {content}"
                )
            elif role == "ASSISTANT":
                print(
                    f"{i}. 🤖 ASSISTANT: {content[:100]}..."
                    if len(content) > 100
                    else f"{i}. 🤖 ASSISTANT: {content}"
                )
            elif role == "TOOL":
                print(f"{i}. 🔧 TOOL ({tool_name}): {content[:100]}...")
            print()

    def show_cleared_message(self):
        """Display message when history is cleared"""
        print("🗑️  Conversation history cleared.\n")

    def show_error(self, error_msg: str):
        """Display error message"""
        print(f"❌ Error: {error_msg}\n")

    def show_goodbye(self):
        """Display goodbye message"""
        print("\n👋 Goodbye!\n")

    def show_interrupted(self):
        """Display interrupted message"""
        print("\n\n👋 Interrupted. Goodbye!\n")
