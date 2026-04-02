import streamlit as st
from agent_secure import SecureAgent

st.set_page_config(page_title="Text-to-SQL Chat", layout="wide")

agent = SecureAgent()

if "history" not in st.session_state:
    st.session_state.history = []

st.title("🧠 Enterprise Text-to-SQL Chatbot")

user_input = st.text_input("Ask your question:")

if st.button("Ask") and user_input:
    response = agent.ask(user_input)

    st.session_state.history.append({
        "question": user_input,
        "response": response
    })

for chat in reversed(st.session_state.history):
    st.markdown(f"### 🧑 You: {chat['question']}")

    res = chat["response"]

    if "error" in res:
        st.error(res["error"])

        if "raw_sql" in res:
            st.code(res["raw_sql"], language="sql")
    else:
        st.markdown("**Generated SQL:**")
        st.code(res["sql"], language="sql")

        st.markdown("**Result:**")
        st.dataframe(res["result"])