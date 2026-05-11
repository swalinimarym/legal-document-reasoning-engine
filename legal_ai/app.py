# from core.router import handle_query ## deterministic chatbot
# from core.agent_llm import agent_handle_query

from core.query_handler import handle_query
import streamlit as st

st.set_page_config(page_title="Legal Document Reasoning Engine", layout="wide")

st.title("📄 Legal Document Reasoning Engine")

st.markdown("Ask questions about your agreement versions.")

query = st.text_input("Enter your query:")

# initialize history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "chat_display" not in st.session_state:
    st.session_state.chat_display = [] 

with st.sidebar:
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.session_state.chat_display = []
        st.rerun()

with st.sidebar:
    st.markdown("## 💡 How to Use")
    
    st.markdown("### 🔵 Compare Versions")
    st.caption("Use keywords: compare, difference, changed, vs")
    st.code("compare NDA confidentiality v1 and v2", language=None)
    
    st.markdown("### 🟢 Retrieve a Clause")
    st.caption("Specify clause type and version")
    st.code("show NDA termination clause v2", language=None)
    
    st.markdown("### 🟡 Ask a Question")
    st.caption("Ask anything — no version needed")
    st.code("what happens if confidential data is leaked?", language=None)
    
    st.divider()
    st.caption("💬 Follow-up questions are supported for Q&A mode only.")

if st.button("Run Query"):

    if not query:
        st.warning("Please enter a query.")
    else:

        # render existing chat history
        for message in st.session_state.chat_display:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        response = handle_query(query, st.session_state.chat_history)
        intent = response.get("intent")
        data = response.get("results")

        # If comparison results (list of clauses)
        if intent == "comparison":
            if not data:
                st.info("No matching clauses found for comparison. Check if the clause type or versions exist in the document.")
            else:
                for clause in data:
                    st.subheader(f"{clause['clause_title']} — {clause['status']}")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("**Version A**")
                        st.write(clause.get("version_a_text"))

                    with col2:
                        st.markdown("**Version B**")
                        st.write(clause.get("version_b_text"))

        elif intent == "clause_retrieval":
            if not data:
                st.info("No matching clauses found for comparison. Check if the clause type or versions exist in the document.")
            else:
                for clause in data:
                    st.subheader(clause["clause_title"])
                    st.write(clause["content"])  
        
        elif intent == "multi":
            for item in response["results"]:
                st.markdown(f"### 🔹 Query Part: {item['query']}")

                if item["intent"] == "comparison":
                    for clause in item["data"]:
                        st.subheader(f"{clause['clause_title']} — {clause['status']}")
                        col1, col2 = st.columns(2)

                        with col1:
                            st.markdown("**Version A**")
                            st.write(clause.get("version_a_text"))

                        with col2:
                            st.markdown("**Version B**")
                            st.write(clause.get("version_b_text"))

                elif item["intent"] == "clause_retrieval":
                    for clause in item["data"]:
                        st.subheader(clause["clause_title"])
                        st.write(clause["content"])

                elif item["intent"] == "semantic_search":
                    st.markdown("### 💬 Answer")
                    st.write(item["answer"])

                    with st.expander("View source clauses"):
                        for clause in item["data"]:
                            st.subheader(clause["clause_title"])
                            st.caption(f"Relevance: {clause['score']:.2f}")
                            st.write(clause["content"])

                    # update both histories
                    st.session_state.chat_history.append(
                        {"role": "user", "content": item["query"]}
                    )
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": item["answer"]}
                    )
                    st.session_state.chat_display.append(
                        {"role": "user", "content": item["query"]}
                    )
                    st.session_state.chat_display.append(
                        {"role": "assistant", "content": item["answer"]}
                    )
                    
                    # update history
                    st.session_state.chat_history.append(
                        {"role": "user", "content": query}
                    )
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": item["answer"]}
                    )

                elif item["intent"] == "clarification":
                    st.info(item["message"])

        # Fallback / Clarification        
        else:
            if "message" in response:
                st.info(response["message"])
            if "classification" in response:
                st.json(response["classification"])


