Markdown

# 🤖 Agent Tarefas - Orquestração de Agentes com Google ADK

Este projeto é um laboratório prático desenvolvido como parte do ecossistema **DIO (Digital Innovation One)**. O objetivo é construir e orquestrar um agente inteligente capaz de interagir com o modelo **Gemini 2.5**, utilizando o SDK de Agentes da Google (`google.adk`), explorando arquiteturas síncronas/assíncronas e gerenciamento de sessões em memória.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3.10+** (Ambiente virtual isolado com `venv`)
* **Google ADK Agents SDK** (`google.adk`)
* **Gemini 2.5 Flash** (Modelo de linguagem de alta performance)
* **Python-dotenv** (Gerenciamento seguro de variáveis de ambiente)

---

## 📐 Arquitetura do Framework

Durante o desenvolvimento, realizamos uma engenharia reversa nas camadas do SDK para mapear seu contrato exato de execução. O ecossistema do framework funciona através da seguinte estrutura:

* **`Agent`**: Define o comportamento, as diretrizes (`instruction`) e qual modelo do Gemini será utilizado.
* **`InMemorySessionService`**: Gerencia o ciclo de vida e o histórico das conversas na memória da aplicação, simulando um banco de dados de sessões.
* **`Runner`**: O componente central do framework que orquestra o Agente, o contexto do aplicativo (`app_name`) e o serviço de sessão.

