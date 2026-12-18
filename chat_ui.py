import uuid
import gradio as gr
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
import inspect

from dotenv import load_dotenv

load_dotenv()

from agent import agent
from datetime_parser import get_user_timezone

APP_NAME = "google-calendar-agent"
USER_ID = "local-user"

session_service = InMemorySessionService()
runner = Runner(app_name=APP_NAME, agent=agent, session_service=session_service)
_initialized_sessions = set()


async def _ensure_session(session_id: str):
    if session_id not in _initialized_sessions:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=session_id,
        )
        _initialized_sessions.add(session_id)


async def send_message(message: str, history: list, session_id: str):
    text = (message or "").strip()
    if not text:
        return history, session_id, ""

    await _ensure_session(session_id)
    content = types.Content(role="user", parts=[types.Part(text=text)])

    final_chunks = []
    fallback_chunks = []

    try:
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session_id,
            new_message=content,
        ):
            parts = getattr(getattr(event, "content", None), "parts", None) or []
            chunk = "".join(p.text for p in parts if getattr(p, "text", None))
            if chunk:
                fallback_chunks.append(chunk)
            if event.is_final_response() and chunk:
                final_chunks.append(chunk)

        reply = ("".join(final_chunks) or "".join(fallback_chunks)).strip() or "Done."
    except Exception as exc:
        reply = f"Error: {exc}"

    history = history + [
        {"role": "user", "content": text},
        {"role": "assistant", "content": reply},
    ]
    return history, session_id, ""


def reset_chat():
    return [], f"ui-{uuid.uuid4().hex[:8]}", ""


CUSTOM_CSS = """
.gradio-container { max-width: 860px !important; margin: auto; }
#app-header { padding: 12px 16px; border-radius: 12px; background: rgba(66, 133, 244, 0.08); }
"""

with gr.Blocks(title="Google Calendar AI Assistant",css=CUSTOM_CSS, theme=gr.themes.Soft()) as demo:
    session_state = gr.State(lambda: f"ui-{uuid.uuid4().hex[:8]}")

    with gr.Column(elem_id="app-header"):
        gr.Markdown(
            f"## Google Calendar AI Assistant\n"
            f"Local Mode (`127.0.0.1`) · Timezone: **{get_user_timezone()}** · Connected to your Google Calendar"
        )

    chatbot_kwargs = {
        "type": "messages",
        "height": 480,
        "placeholder": "Ask me to list events, check free time, schedule a meeting, or update your calendar.",
    }
    sig = inspect.signature(gr.Chatbot.__init__).parameters
    if "buttons" in sig:
        chatbot_kwargs["buttons"] = ["copy"]
    elif "show_copy_button" in sig:
        chatbot_kwargs["show_copy_button"] = True
    if "allow_tags" in sig:
        chatbot_kwargs["allow_tags"] = False

    chatbot = gr.Chatbot(**chatbot_kwargs)

    '''
    chatbot = gr.Chatbot(
        type="messages",
        height=480,
        buttons=["copy"],
        allow_tags=False,
        placeholder="Ask me to list events, check free time, schedule a meeting, or update your calendar.",
    )
    '''

    with gr.Row():
        msg = gr.Textbox(
            placeholder="Type a message... (e.g., Find free time for a 30-minute meeting tomorrow afternoon)",
            show_label=False,
            scale=5,
        )
        send_btn = gr.Button("Send", variant="primary", scale=1)
        clear_btn = gr.Button("New Chat", scale=1)

    gr.Examples(
        examples=[
            "List my upcoming events for this week",
            "Find free time for a 30-minute meeting tomorrow afternoon",
            "Schedule a project review next Monday at 10 AM for 1 hour",
            "Create a weekly standup every Monday at 9:30 AM for 4 weeks",
        ],
        inputs=msg,
        label="Quick prompts",
    )

    msg.submit(send_message, [msg, chatbot, session_state], [chatbot, session_state, msg])
    send_btn.click(send_message, [msg, chatbot, session_state], [chatbot, session_state, msg])
    clear_btn.click(reset_chat, None, [chatbot, session_state, msg])


if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1", 
        server_port=7860, 
        share=False, 
        inbrowser=True
    )