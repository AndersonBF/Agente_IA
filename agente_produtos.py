"""
Agente de consulta a catálogo de produtos via API REST.

O agente recebe perguntas em linguagem natural ("tem algum notebook?",
"detalhes do produto 5") e usa ferramentas que consultam uma API REST
para responder. Demonstra integração de um agente de IA com um sistema
externo — o mesmo padrão usado para integrar com ERPs e APIs internas.

Stack: LangGraph (create_react_agent) + GitHub Models (compatível com OpenAI).
API usada: https://dummyjson.com (pública, sem chave).
"""

import requests
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()  # se o arquivo se chamar "_env", troque para load_dotenv("_env")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

API_BASE = "https://dummyjson.com"

model = ChatOpenAI(
    model="openai/gpt-4o-mini",
    temperature=0,
    api_key=GITHUB_TOKEN,
    base_url="https://models.github.ai/inference"
)

system_message = SystemMessage(content="""Você é um assistente de catálogo de produtos de uma loja.
Use as ferramentas disponíveis para consultar o sistema e responder às perguntas do usuário.
Responda de forma clara e objetiva, em português, sempre com base nos dados retornados pelas ferramentas.
Se a busca não retornar nada, diga que não encontrou o produto.""")


@tool
def buscar_produtos(termo: str) -> str:
    """Busca produtos no catálogo pelo nome ou palavra-chave (ex.: 'notebook', 'perfume')."""
    try:
        resp = requests.get(f"{API_BASE}/products/search",
                            params={"q": termo, "limit": 5}, timeout=10)
        resp.raise_for_status()
        produtos = resp.json().get("products", [])
        if not produtos:
            return f"Nenhum produto encontrado para '{termo}'."
        linhas = [
            f"- id {p['id']}: {p['title']} | R$ {p['price']} | estoque: {p['stock']}"
            for p in produtos
        ]
        return "Produtos encontrados:\n" + "\n".join(linhas)
    except requests.RequestException as e:
        return f"Erro ao consultar a API: {e}"


@tool
def detalhes_produto(produto_id: int) -> str:
    """Retorna os detalhes completos de um produto a partir do seu id."""
    try:
        resp = requests.get(f"{API_BASE}/products/{produto_id}", timeout=10)
        resp.raise_for_status()
        p = resp.json()
        return (
            f"{p['title']} (id {p['id']})\n"
            f"Categoria: {p['category']}\n"
            f"Preço: R$ {p['price']} | Avaliação: {p['rating']} | Estoque: {p['stock']}\n"
            f"Descrição: {p['description']}"
        )
    except requests.RequestException as e:
        return f"Erro ao consultar a API: {e}"


tools = [buscar_produtos, detalhes_produto]

graph = create_react_agent(
    model,
    tools=tools,
    prompt=system_message
)


# Permite testar direto no terminal, sem o Studio: python agente_produtos.py
if __name__ == "__main__":
    perguntas = [
        "Tem algum notebook no catálogo?",
        "Me dê os detalhes do produto 6.",
    ]
    for pergunta in perguntas:
        print(f"\n>>> {pergunta}")
        resultado = graph.invoke({"messages": [("user", pergunta)]})
        print(resultado["messages"][-1].content)
