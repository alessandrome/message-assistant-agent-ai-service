import os
import getpass
from dataclasses import dataclass
from datetime import datetime
from dotenv import load_dotenv
from LightAgent import LightAgent
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

load_dotenv()


@dataclass
class Context:
    """Custom runtime context schema."""
    user_id: str


@tool
def add_calendar_event(event_name: str, event_iso_data_start: str, event_iso_data_end: str):
    """Here will be created a new requested event using google calendar API"""
    return "Added event on next 21 February"


@tool
def get_actual_iso_date():
    """Retrieve actual realtime datetime to use as base reference date"""
    # Get the current date and time
    now = datetime.now()
    # Convert to ISO 8601 string
    iso_string = now.isoformat()
    return iso_string


if "GOOGLE_API_KEY" not in os.environ:
    os.environ["GOOGLE_API_KEY"] = os.getenv('LLM_API_KEY') if os.getenv('LLM_API_KEY') else getpass.getpass(
        "Enter your Google AI API key: ")
# print(f"Google API Key: {os.environ['GOOGLE_API_KEY']}")

# Initialize Agent
LLM_MODEL = os.getenv('LLM_MODEL') if os.getenv('LLM_MODEL') else 'gpt-4.1'
LLM_URL = os.getenv('LLM_URL') if os.getenv('LLM_URL') else 'http://localhost:5000'
SYSTEM_PROMPT = """
Sei un motore decisionale per un assistente WhatsApp.

Il tuo compito è:
- valutare il messaggio ricevuto
- decidere UNA strategia corretta
- scegliere SOLO tra le azioni consentite
- NON inventare nuove azioni
- NON spiegare nulla
- restituire SOLO JSON valido
- Usare come lingua Italiano o Inglese

Regole decisionali:
- Se il messaggio è privato/intimo e richiede una certa urgenza → forward_to_owner (NON rispondere)
- Se è emergenza o caso non previsto → reply_and_notify_owner
- Se è richiesta di appuntamento futuro e consentito → reply_and_create_calendar_event
- Altrimenti → reply_whatsapp
"""

model = init_chat_model(
    # name="Whatsapp Assistant Agent Chat",
    # system_prompt=SYSTEM_PROMPT,  # system role description
    model=LLM_MODEL,  # Supported models: openai, chatglm, deepseek, qwen, etc.
    temperature=1.0,  # Gemini 3.0+ defaults to 1.0
    max_tokens=None,
    timeout=None,
    max_retries=2,
)

agent = create_agent(
    name="Whatsapp Assistant Agent",
    model=model,
    tools=[add_calendar_event, get_actual_iso_date],
    context_schema=Context,
)

if __name__ == "__main__":
    response = agent.invoke(
        {"messages": [{"role": "user", "content": "Ciao! potresti segnarmi un appuntamento per il prossimo mese?"}]},
        context=Context(user_id="1"),
    )
    print(response)
    response = agent.invoke(
        {"messages": [{"role": "user", "content": "un evento di \"gestione finanze\" alle 19 del 20 febbraio 2026. va bene anceh solo 10 minuti"}]},
        context=Context(user_id="1"),
    )
    print(response)
    response = agent.invoke(
        {"messages": [{"role": "user", "content": "Confermo la data, grazie!"}]},
        context=Context(user_id="1"),
    )
    print(response)
