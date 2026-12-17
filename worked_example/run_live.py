"""Part E: run the worked example for real and print every step (needs GOOGLE_API_KEY and internet)."""
from live_llm import gemini
from trip_agent import LIVE_QUESTIONS, build_agent

agent = build_agent(gemini())
for q in LIVE_QUESTIONS:
    print("=" * 70, "\nQ:", q)
    for msg in agent.invoke({"messages": [{"role": "user", "content": q}]})["messages"][1:]:
        for c in getattr(msg, "tool_calls", []) or []:
            print(f"  -> call {c['name']}({c['args']})")
        if msg.type == "tool":
            print("  <- " + msg.content.replace("\n", "\n     "))
        elif msg.content:
            print("ANSWER:", msg.content)
