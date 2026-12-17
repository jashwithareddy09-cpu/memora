import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from database import init_db, upsert_customer, save_message, get_customer_history, get_relevant_memories, get_customer_memories, get_customer_stats
from chatbot import generate_reply

load_dotenv()
st.set_page_config(page_title="MEMORA", page_icon="🧠", layout="wide")
init_db()
st.title("🧠 MEMORA")
st.caption("AI customer support that remembers useful context across conversations.")

with st.sidebar:
    st.header("Customer profile")
    customer_id = st.text_input("Customer ID", "CUST-001")
    customer_name = st.text_input("Customer name", "Guest")
    customer_email = st.text_input("Email (optional)", "")
    if st.button("Save profile"):
        if customer_id.strip() and customer_name.strip():
            upsert_customer(customer_id.strip(), customer_name.strip(), customer_email.strip())
            st.success("Profile saved.")
    page = st.radio("Open", ["Chat", "Memory dashboard", "Conversation history"])

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
if not customer_id.strip():
    st.warning("Enter a customer ID in the sidebar.")
    st.stop()
upsert_customer(customer_id.strip(), customer_name.strip() or "Guest", customer_email.strip())

if not api_key:
    st.error("Gemini API key missing. Create a .env file using .env.example and add GEMINI_API_KEY.")
    st.stop()

if page == "Chat":
    st.subheader(f"Chat with MEMORA — {customer_name}")
    for row in reversed(get_customer_history(customer_id, 30)):
        with st.chat_message(row["role"]):
            st.markdown(row["content"])

    prompt = st.chat_input("Describe your issue...")
    if prompt:
        with st.chat_message("user"):
            st.markdown(prompt)
        try:
            client = genai.Client(api_key=api_key)
            memories = get_relevant_memories(customer_id, prompt, 6)
            recent = list(reversed(get_customer_history(customer_id, 8)))
            answer = generate_reply(client, model, customer_name, prompt, memories, recent)
            save_message(customer_id, "user", prompt)
            save_message(customer_id, "assistant", answer)
            with st.chat_message("assistant"):
                st.markdown(answer)
            st.rerun()
        except Exception as exc:
            st.error(f"Gemini request failed: {exc}")
            st.info("Check your API key, internet connection, model name and API quota.")

elif page == "Memory dashboard":
    st.subheader("Long-term memory")
    stats = get_customer_stats(customer_id)
    c1, c2 = st.columns(2)
    c1.metric("Messages saved", stats["messages"])
    c2.metric("Memory records", stats["memories"])
    memories = get_customer_memories(customer_id, 100)
    if not memories:
        st.info("No memories yet. Start a chat to build customer history.")
    for item in memories:
        with st.container(border=True):
            st.caption(item["created_at"])
            st.write(item["summary"])

else:
    st.subheader("Conversation history")
    rows = get_customer_history(customer_id, 200)
    if not rows:
        st.info("No conversation history found.")
    for row in reversed(rows):
        with st.chat_message(row["role"]):
            st.markdown(row["content"])
            st.caption(row["created_at"])
