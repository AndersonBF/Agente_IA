"""
Interface de chat (Streamlit) para o agente de catálogo de produtos.

Reaproveita o grafo definido em agente_produtos.py e expõe uma tela de chat
web. Pronto para publicar no Hugging Face Spaces (SDK: Streamlit).
"""

import os
import streamlit as st
from agente_produtos import graph

st.set_page_config(page_title="Assistente de Produtos", page_icon="🛍️")

st.title("🛍️ Assistente de Catálogo")
st.caption(
    "Agente de IA (LangGraph) que consulta um catálogo de produtos via API REST. "
    "Pergunte em português — ex.: *tem algum perfume?*, *quais celulares vocês têm?*, "
    "*detalhes do produto 6*."
)

# Aviso claro caso o token não esteja configurado no ambiente/secret.
if not os.getenv("GITHUB_TOKEN"):
    st.error(
        "A variável GITHUB_TOKEN não está configurada. "
        "No Hugging Face, adicione-a em Settings → Variables and secrets."
    )
    st.stop()

# Histórico da conversa (persiste enquanto a aba estiver aberta).
if "messages" not in st.session_state:
    st.session_state.messages = []

# Redesenha o histórico a cada rerun.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Campo de entrada do chat.
if pergunta := st.chat_input("Pergunte sobre os produtos..."):
    st.session_state.messages.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant"):
        with st.spinner("Consultando o catálogo..."):
            try:
                # Monta o histórico no formato esperado pelo grafo.
                historico = [(m["role"], m["content"]) for m in st.session_state.messages]
                resultado = graph.invoke({"messages": historico})
                resposta = resultado["messages"][-1].content
            except Exception as e:
                erro = str(e)
                if "429" in erro or "rate" in erro.lower() or "quota" in erro.lower():
                    resposta = (
                        "⚠️ O limite gratuito de requisições do GitHub Models foi atingido "
                        "temporariamente. Tente novamente em alguns instantes."
                    )
                else:
                    resposta = f"Ocorreu um erro ao processar a pergunta: {erro}"
            st.markdown(resposta)

    st.session_state.messages.append({"role": "assistant", "content": resposta})
