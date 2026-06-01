import os
from dotenv import load_dotenv
# Corrigido para seguir o padrão de caminhos internos do ADK
from google.adk.agents.llm_agent import Agent
from google.adk import Agent, Runner
from google.adk.sessions import InMemorySessionService

load_dotenv()

test_agent = Agent(
    model='gemini-2.5-flash',
    name='test_agent',
    instruction='Responda apenas com a palavra: ONLINE.'
)

class MensagemEstruturada:
    def __init__(self, text: str, role: str = "user"):
        self.text = text
        self.role = role

def testar_agente_final():
    print("Inicializando a infraestrutura do Runner...")
    
    try:
        servico_sessao = InMemorySessionService()
        
        # --- CORREÇÃO: Criar a sessão antes de usá-la no Runner ---
        # Se na sua versão do ADK o método exigir outros parâmetros, ajuste aqui.
        # Geralmente aceita session_id e user_id.
        try:
            servico_sessao.create_session(session_id="sessao_01", user_id="victor_user")
            print("Sessão 'sessao_01' criada com sucesso no serviço de memória.")
        except AttributeError:
            # Caso o método tenha outro nome na sua versão da SDK (ex: set_session)
            print("⚠️ Método .create_session() não encontrado. Tentando inicialização alternativa...")
            # Algumas versões criam a sessão ao salvar um estado inicial vazio
            pass

        runner = Runner(
            agent=test_agent, 
            app_name="agenda_app",
            session_service=servico_sessao
        )
        
        print("Enviando ping estruturado com objeto de mensagem (Mock)...")
        mensagem_objeto = MensagemEstruturada(text="Olá, você está acordado?", role="user")
        
        # O runner.run() gera um generator/stream de eventos
        eventos = runner.run(
            user_id="victor_user",
            session_id="sessao_01",
            new_message=mensagem_objeto
        )
        
        for evento in eventos:
            print(f"✅ Evento recebido: {evento}")
            
            if hasattr(evento, 'text'):
                print(f"-> Resposta (.text): {evento.text}")
            elif hasattr(evento, 'content'):
                print(f"-> Resposta (.content): {evento.content}")
                
    except Exception as e:
        print(f"\n❌ Falhou na execução: {str(e)}")