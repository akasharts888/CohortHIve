from langchain_core.messages import AIMessage
from core.settings import system_message

def messages_for(user_messages):
    return [
        {"role": "system", "content": system_message},
      {"role": "user", "content": user_messages }
    ] 

def extract_final_ai_content(messages):
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.content.strip():
            return msg.content.strip()
    return None