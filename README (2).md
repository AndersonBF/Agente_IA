---
title: Assistente de Catálogo
emoji: 🛍️
colorFrom: indigo
colorTo: purple
sdk: streamlit
app_file: app.py
pinned: false
---

# 🛍️ Assistente de Catálogo de Produtos

Agente de IA construído com **LangGraph** que interpreta perguntas em linguagem
natural e consulta um catálogo de produtos através de uma **API REST**, usando
*tool calling*. O modelo de linguagem é servido via **GitHub Models**
(compatível com a API da OpenAI).

## Como funciona

Usuário → **agente** (decide qual ferramenta usar) → **tool** (chama a API REST)
→ **agente** (formula a resposta com base no dado retornado).

## Ferramentas

- `buscar_produtos(termo)` — busca produtos por palavra-chave.
- `detalhes_produto(id)` — retorna os detalhes completos de um produto.

## Rodando localmente

```bash
pip install -r requirements.txt
export GITHUB_TOKEN="seu_token_github_com_models_read"
streamlit run app.py
```

## Stack

LangGraph · LangChain · GitHub Models · Streamlit · API REST (dummyjson)
