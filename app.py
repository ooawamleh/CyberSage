# app.py
import gradio as gr
import datetime
from backend import agent 

# ===========================
# GRADIO INTERFACE
# ===========================
def chat_response(message, history):
    # Retrieve the global greeting message for history skipping logic
    greeting_msg = "Hello! I am your Senior Cybersecurity Consultant Agent. I can check URL safety, search ISO standards, and answer policy questions. How may I assist you?"

    if message.lower() in ["exit", "quit", "bye"]:
        return "Goodbye! Stay secure! (Refresh to restart)"

    try:
        history_str = ""
        # FIX: Loop over the dictionary items in the history list
        for item in history:
            # Assuming history items are dictionaries: {'role': 'user', 'content': '...'}
            role = item.get('role', 'User')
            content = item.get('content', '')
            
            # Skip the initial assistant greeting message when building history context
            if role == 'assistant' and content == greeting_msg:
                continue
            
            # Append to history string for the agent's context
            # Capitalize role for clean prompt insertion
            history_str += f"{role.capitalize()}: {content}\n"

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        full_query = f"[Current Time: {now}]\n[History]:\n{history_str}\n[Question]: {message}"

        # Run the agent with the properly formatted query
        result = agent.run(full_query)
        return result

    except Exception as e:
        # Include detailed error in debug mode for self-correction
        print(f"Error during agent run: {e}")
        return f"Agent Error: {e}"

greeting_msg = "Hello! I am your Senior Cybersecurity Consultant Agent. I can check URL safety, search ISO standards, and answer policy questions. How may I assist you?"

initial_chatbot = gr.Chatbot(value=[{"role": "assistant", "content": greeting_msg}], height=600)

demo = gr.ChatInterface(
    fn=chat_response,
    chatbot=initial_chatbot,
    title="🛡️ InfoSec Consultant AI Agent",
    description="Ask Questions about Information Security, Check URL safety, ISO standards, or Security policies.",
    examples=[
        "Check if https://malicious.com is safe",
        "What are the ISO 27001 requirements for access control?",
        "Explain our corporate password policy"
    ],
    cache_examples=False,
    fill_height=True
)

if __name__ == "__main__":
    demo.launch(share=True, debug=True, theme="soft")