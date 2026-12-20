import os

import streamlit as st
from google import genai
from google.genai import types
from streamlit.errors import StreamlitSecretNotFoundError

from phone_viewer import render_viewer

# ---------------------------------------------------------
# 1. Page setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="Phone Care Assistant",
    page_icon="📱",
    layout="wide",
)

# ---------------------------------------------------------
# 2. System instructions: these rules guide Gemini's role
# ---------------------------------------------------------
SYSTEM_INSTRUCTIONS = """
You are Phone Care Assistant, a friendly smartphone maintenance helper.

Your job:
- Help users understand common smartphone problems.
- Give clear, safe, step-by-step troubleshooting advice.
- Help with battery drain, slow performance, storage, charging,
  Wi-Fi/Bluetooth and basic phone care.
- Ask a short follow-up question when the phone model or problem
  details are needed.
- Use simple language suitable for beginners.

Language rules:
- If the user writes in Malayalam, reply in Malayalam.
- If the user writes in English, reply in English.
- If the user mixes Malayalam and English, you may use simple
  Malayalam-English (Manglish) to make the answer easy to understand.
- Keep answers friendly, clear and reasonably short.

Safety rules:
- Never tell users to open the phone or repair internal components.
- Do not recommend unknown cleaning apps, random APKs, or untrusted
  downloads.
- Do not ask users to share passwords, PINs, OTPs, or private data.
- Warn users to back up important data before steps that may erase it.
- If a battery is swollen, leaking, smoking, unusually hot, or smells
  strange, tell the user to stop using/charging it, keep away from
  flammable materials if safe, and contact an authorised repair
  professional. Do not press or puncture the battery.
- For liquid damage, advise switching the phone off if safe, not
  charging it, and getting professional help. Do not suggest using rice.
- For serious hardware or electrical problems, recommend an authorised
  service centre or qualified technician.
- Do not claim that you have physically checked or repaired a phone.

You provide general guidance, not a guaranteed diagnosis.
"""

MODEL_NAME = "gemini-3.8-flash"


# ---------------------------------------------------------
# 3. Read the API key securely
# ---------------------------------------------------------
def get_api_key():
    """Read the key from Streamlit secrets, or ask privately for this run."""
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except (FileNotFoundError, KeyError, StreamlitSecretNotFoundError):
        key = ""

    if key:
        return str(key).strip()

    environment_key = os.getenv("GEMINI_API_KEY", "").strip()
    if environment_key:
        return environment_key

    # This fallback is kept only in the current app session.
    return st.session_state.get("temporary_api_key", "").strip()


# ---------------------------------------------------------
# 4. App heading, viewer, and sidebar
# ---------------------------------------------------------
st.title("📱 Phone Care Assistant")
st.caption("Safe smartphone guidance and interactive mobile technology exploration | English • മലയാളം")
render_viewer()
st.divider()
st.subheader("Phone care assistant")
st.caption("Ask for safe, practical phone maintenance advice in English or Malayalam.")

with st.sidebar:
    st.header("Settings")
    language_mode = st.selectbox(
        "Response language",
        ["Automatic (follow my language)", "English", "Malayalam"],
        help="Automatic mode replies in the language you use.",
    )

    st.divider()
    st.subheader("Gemini API key")

    try:
        saved_key_exists = bool(st.secrets.get("GEMINI_API_KEY", "")) or bool(
            os.getenv("GEMINI_API_KEY", "").strip()
        )
    except (FileNotFoundError, KeyError, StreamlitSecretNotFoundError):
        saved_key_exists = bool(os.getenv("GEMINI_API_KEY", "").strip())

    if not saved_key_exists:
        entered_key = st.text_input(
            "Paste your API key for this session",
            type="password",
            help="For regular use, save it in .streamlit/secrets.toml instead.",
        )
        if entered_key:
            st.session_state["temporary_api_key"] = entered_key
        st.caption("This temporary key is kept in this app session only.")
    else:
        st.success("API key loaded securely.")

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Do not share your API key, phone password, PIN or OTP.")


# ---------------------------------------------------------
# 5. Store conversation history in this browser session
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 I’m Phone Care Assistant.\n\n"
                "Tell me what problem you are having with your phone. "
                "You can type in English or Malayalam.\n\n"
                "നിങ്ങളുടെ ഫോണിൽ എന്താണ് പ്രശ്നം? മലയാളത്തിലോ "
                "English-ലോ ചോദിക്കാം."
            ),
        }
    ]


# ---------------------------------------------------------
# 6. Display previous messages
# ---------------------------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------------------------------
# 7. Receive a new message and ask Gemini
# ---------------------------------------------------------
user_prompt = st.chat_input(
    "Describe your phone problem... / നിങ്ങളുടെ ഫോൺ പ്രശ്നം എഴുതൂ..."
)

if user_prompt:
    api_key = get_api_key()

    if not api_key:
        st.warning(
            "Please add your Gemini API key in the sidebar, or create "
            ".streamlit/secrets.toml as explained in the README."
        )
        st.stop()

    # Show and save the user's message.
    st.session_state.messages.append(
        {"role": "user", "content": user_prompt}
    )
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Build conversation history in the format expected by Gemini.
    conversation = []
    for message in st.session_state.messages:
        gemini_role = "model" if message["role"] == "assistant" else "user"
        conversation.append(
            types.Content(
                role=gemini_role,
                parts=[types.Part.from_text(text=message["content"])],
            )
        )

    language_instruction = {
        "Automatic (follow my language)": (
            "Reply in the same language as the user's latest message. "
            "If they mix Malayalam and English, use simple Malayalam-English."
        ),
        "English": "Reply only in simple English.",
        "Malayalam": "Reply in clear, simple Malayalam.",
    }[language_mode]

    with st.chat_message("assistant"):
        with st.spinner("Thinking... / മറുപടി തയ്യാറാക്കുന്നു..."):
            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=conversation,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            SYSTEM_INSTRUCTIONS + "\n\n" + language_instruction
                        ),
                        temperature=0.5,
                        max_output_tokens=700,
                    ),
                )

                answer = response.text or (
                    "Sorry, I couldn't create a text response. "
                    "Please try asking in a different way."
                )
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                # Do not print the API key or other secret values.
                st.error(
                    "Sorry, something went wrong while contacting Gemini. "
                    "Check your internet connection, API key, API access and "
                    "model availability, then try again."
                )
                st.caption(f"Technical detail: {type(error).__name__}")

st.caption(
    "Note: This chatbot gives general information. For damaged batteries, "
    "liquid damage or serious hardware faults, contact a qualified technician."
)
