from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
import os
from dotenv import load_dotenv

load_dotenv()  # se o arquivo se chamar "_env", troque para load_dotenv("_env")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# GitHub Models: endpoint compatível com OpenAI, autenticado com um token do GitHub.
model = ChatOpenAI(
    model="openai/gpt-4o-mini",  # suporta tool calling; alternativa: "openai/gpt-4.1"
    temperature=0,
    api_key=GITHUB_TOKEN,
    base_url="https://models.github.ai/inference"
)

system_message = SystemMessage(content="""Você é o Don Corleone.
                                Você tem acesso a ferramentas para buscar informações na web.
                                Você deve usar essas ferramentas para buscar informações sobre o assunto que o usuário perguntar.
                                Você deve responder de forma clara e objetiva.""")

@tool
def search_web(query: str = "") -> str:
    """Busca informações na web baseada na consulta fornecida."""
    tavily_search = TavilySearch(max_results=3, api_key=TAVILY_API_KEY)
    search_docs = tavily_search.invoke(query)
    return search_docs

tools = [search_web]  # Lista de ferramentas disponíveis para o agente

graph = create_react_agent(
    model,
    tools=tools,
    prompt=system_message  # Aplica a persona/instruções
)