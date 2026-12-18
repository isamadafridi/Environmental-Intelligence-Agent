
"""Part E: Run the agent with Gemini and display tool execution."""

from live_llm import gemini
from my_agent import LIVE_QUESTIONS, build_agent

agent = build_agent(gemini())

for question in LIVE_QUESTIONS:
    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    for message in response["messages"][1:]:

        # Display requested tool calls
        for tool_call in getattr(message, "tool_calls", []) or []:
            print(f"\n[TOOL CALL] {tool_call['name']}")
            print("[INPUT]", tool_call["args"])

        # Display tool results
        if message.type == "tool":
            print("\n[TOOL RESULT]")
            print(message.content)

        # Display final model response
        elif message.type == "ai" and message.content:
            print("\n[FINAL ANSWER]")

            if isinstance(message.content, str):
                print(message.content)
            else:
                for block in message.content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        print(block["text"])
