import streamlit as st
import os
from dotenv import load_dotenv
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
import asyncio

# Carrega as variáveis de ambiente (.env)
load_dotenv()

# Importa o agente estruturado do seu arquivo original
from agent import root_agent  

st.set_page_config(page_title="Agenda Inteligente AI", page_icon="🤖", layout="centered")
st.title("🤖 Agenda Inteligente (Trello + ADK)")
st.write("Gerencie suas tarefas usando linguagem natural.")

# Inicializa os serviços na sessão do Streamlit para não resetar a cada clique
if "servico_sessao" not in st.session_state:
    st.session_state.servico_sessao = InMemorySessionService()
    st.session_state.session_id = "sessao_web_01"
    st.session_state.user_id = "victor_user"
    st.session_state.app_name = "agenda_app"
    st.session_state.mensagens = []  # Histórico visual

    # Criação da sessão de forma síncrona usando o loop do asyncio
    async def iniciar_sessao():
        await st.session_state.servico_sessao.create_session(
            session_id=st.session_state.session_id,
            user_id=st.session_state.user_id,
            app_name=st.session_state.app_name
        )
    asyncio.run(iniciar_sessao())

# Inicializa o Runner
runner = Runner(
    agent=root_agent,
    app_name=st.session_state.app_name,
    session_service=st.session_state.servico_sessao
)

# Mock estruturado exigido pela validação do Runner
class MensagemUsuario:
    def __init__(self, text: str, role: str = "user"):
        self.text = text
        self.role = role

# Simplificado: Função limpa e síncrona para o Streamlit não travar
def consumir_stream(prompt_usuario):
    nova_mensagem = MensagemUsuario(text=prompt_usuario, role="user")
    
    eventos = runner.run(
        user_id=st.session_state.user_id,
        session_id=st.session_state.session_id,
        new_message=nova_mensagem
    )
    
    texto_completo = ""
    for evento in eventos:
        if hasattr(evento, 'text') and evento.text:
            texto_completo += evento.text
        elif hasattr(evento, 'content') and evento.content:
            texto_completo += evento.content
            
    return texto_completo 

# 1. Primeiro, renderiza TODAS as mensagens anteriores na tela
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.write(msg["text"])

# 2. Caixa de entrada para escrever (sempre visível no rodapé da página)
user_input = st.chat_input("Digite aqui (Ex: O que tenho para fazer hoje?)")

# 3. Processa a lógica APENAS se o usuário digitou algo e apertou Enter
if user_input:
    # Mostra a mensagem do usuário imediatamente
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.mensagens.append({"role": "user", "text": user_input})
    
    # Processa a resposta do Agente
    with st.chat_message("assistant"):
        with st.spinner("Agente processando e integrando ao Trello..."):
            resposta_final = consumir_stream(user_input)
            
            if resposta_final:
                st.write(resposta_final)
                st.session_state.mensagens.append({"role": "assistant", "text": resposta_final})
            else:
                st.write("Ação executada com sucesso no Trello!")
                st.session_state.mensagens.append({"role": "assistant", "text": "Ação executada no Trello."})
    
    # Dá um "reboot" na tela para atualizar o histórico visual ordenadamente
    st.rerun()