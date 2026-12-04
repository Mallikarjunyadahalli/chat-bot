import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

conn = sqlite3.connect("chatbot.db")
saver = SqliteSaver(conn)

seen = set()
with open("conversations.txt", "w", encoding="utf-8") as file:
    for item in list(saver.list(None)):  # newest first
        thread_id = item.config["configurable"]["thread_id"]
        if thread_id in seen:
            continue
        seen.add(thread_id)

        file.write(f"\n========== Chat {len(seen)} ({thread_id}) ==========\n\n")
        for msg in item.checkpoint["channel_values"].get("messages", []):
            speaker = "You" if msg.type == "human" else "Bot"
            file.write(f"{speaker}: {msg.content}\n\n")

conn.close()
print(f"Saved {len(seen)} chats to conversations.txt")