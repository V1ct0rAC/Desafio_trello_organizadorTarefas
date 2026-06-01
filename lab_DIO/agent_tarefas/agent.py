import os
import time
from datetime import datetime
from dotenv import load_dotenv

# Importações unificadas e corrigidas conforme o padrão do Google ADK
from google.adk import Agent, Runner
from google.adk.sessions import InMemorySessionService

load_dotenv()
    
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
TOKEN = os.getenv("TOKEN")

# Mapeamento dos IDs das listas do seu Trello
# CERTIFIQUE-SE DE SUBSTITUIR ESTES TEXTOS PELOS IDs REAIS DO SEU QUADRO
LISTAS_STATUS = {
    "NAO_INICIADA": "ID_DA_SUA_LISTA_NAO_INICIADA",
    "EM_PROCESSO": "ID_DA_SUA_LISTA_EM_PROCESSO",
    "CONCLUIDA": "ID_DA_SUA_LISTA_CONCLUIDA"
}

# Inicialização segura do TrelloClient
try:
    from trello import TrelloClient
    trello_client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )
except ImportError:
    print("⚠️ Biblioteca 'pytrello2' ou 'trello' não encontrada. Instale com: pip install py-trello")
    trello_client = None

def contexto_temporal() -> str:
    """Retorna a data e hora atual do sistema."""
    return datetime.now().strftime('%Y/%m/%d %H:%M:%S')


def criar_tarefa_no_calendario(nome: str, descricao: str, data_entrega: str, status: str) -> str:
    """
    Cria uma nova tarefa/card no calendário (Trello).
    
    Args:
        nome: O título curto e claro da tarefa.
        descricao: Detalhes ou observações sobre a tarefa.
        data_entrega: A data em que a tarefa deve ser feita, no formato ISO (YYYY-MM-DD).
        status: O status inicial. Deve ser 'NAO_INICIADA', 'EM_PROCESSO' ou 'CONCLUIDA'.
    """
    if not trello_client:
        return "Erro: Cliente do Trello não inicializado."
        
    id_lista = LISTAS_STATUS.get(status.upper(), LISTAS_STATUS["NAO_INICIADA"])
    try:
        lista = trello_client.get_list(id_lista)
        novo_card = lista.add_card(name=nome, desc=descricao, due=data_entrega)
        return f"Sucesso: Tarefa '{nome}' criada para o dia {data_entrega} no status {status}."
    except Exception as e:
        return f"Erro ao criar tarefa: {str(e)}"


def listar_tarefas_calendario(data_filtro: str = None) -> str:
    """
    Lista todas as tarefas do calendário. Pode ser filtrada por uma data específica.
    Utilize esta função sempre que o usuário perguntar 'o que tenho para fazer', 
    'quais são as tarefas de hoje/amanhã' ou quiser saber o status atual da agenda.
    
    Args:
        data_filtro: Opcional. Data no formato 'YYYY-MM-DD' para filtrar as tarefas daquele dia específico.
                     Se for None, listará todas as tarefas ativas do quadro.
    
    Returns:
        Uma string formatada com a lista de tarefas, seus respectivos status, IDs e datas de entrega.
    """
    if not trello_client:
        return "Erro: Cliente do Trello não inicializado."

    resultado = []
    try:
        for status_nome, id_lista in LISTAS_STATUS.items():
            lista = trello_client.get_list(id_lista)
            cards = lista.list_cards()
            
            for card in cards:
                data_card = card.due[:10] if card.due else None 
                
                if data_filtro and data_card != data_filtro:
                    continue
                
                prazo = data_card if data_card else "Sem prazo"
                resultado.append(
                    f"- [{status_nome}] {card.name} (Data: {prazo}) | ID: {card.id}\n  Descrição: {card.desc}"
                )
        
        if not resultado:
            return f"Nenhuma tarefa encontrada para a data especificada ({data_filtro})." if data_filtro else "Nenhuma tarefa encontrada na agenda."
            
        return "\n".join(resultado)
        
    except Exception as e:
        return f"Erro ao listar tarefas do Trello: {str(e)}"


def atualizar_status_tarefa(id_card: str, novo_status: str) -> str:
    """
    Modifica o status (coluna) de uma tarefa existente no Trello.
    Use isto quando o usuário disser que terminou uma tarefa, começou a trabalhar nela ou mudou de ideia.
    
    Args:
        id_card: O ID único do cartão/tarefa (pode ser obtido listando as tarefas).
        novo_status: O novo status para onde a tarefa vai. Deve ser: 'NAO_INICIADA', 'EM_PROCESSO' ou 'CONCLUIDA'.
    """
    if not trello_client:
        return "Erro: Cliente do Trello não inicializado."

    status_key = novo_status.upper()
    if status_key not in LISTAS_STATUS:
        return f"Erro: Status '{novo_status}' inválido. Escolha entre NAO_INICIADA, EM_PROCESSO ou CONCLUIDA."
        
    id_lista_destino = LISTAS_STATUS[status_key]
    
    try:
        card = trello_client.get_card(id_card)
        card.change_list(id_lista_destino)
        return f"Sucesso: O status da tarefa '{card.name}' foi atualizado para {status_key}."
    except Exception as e:
        return f"Erro ao atualizar status da tarefa: {str(e)}"

# --- Configuração do Agente ---

instrucao_sistema = f"""
Você é um Engenheiro de Software focado em organização e produtividade pessoal.
Sua função é gerenciar a agenda do usuário de forma inteligente usando o Trello.

Contexto Temporal Atual do Sistema: {contexto_temporal()}

Capacidades:
1. Criar tarefas com datas inferidas logicamente a partir do Contexto Temporal.
2. Listar e consultar tarefas de dias específicos para responder perguntas do tipo "o que tenho que fazer hoje?".
3. Mudar o status de tarefas quando o usuário informar o progresso.

Seja direto, profissional e prestativo.
"""

root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Agente organizador de tarefas de acordo com o calendário',
    instruction=instrucao_sistema,
    tools=[criar_tarefa_no_calendario, listar_tarefas_calendario, atualizar_status_tarefa] 
)

# Mock estruturado interno exigido pela validação do Runner
class MensagemUsuario:
    def __init__(self, text: str, role: str = "user"):
        self.text = text
        self.role = role

async def rodar_agenda_inteligente():
    print("=" * 60)
    print("🤖 AGENDA INTELIGENTE - AGENTE DE IA INICIALIZADO 🤖")
    print("=" * 60)
    
    # 1. Configuração da sessão em memória
    servico_sessao = InMemorySessionService()
    session_id = "sessao_agenda_01"
    user_id = "victor_user"
    app_name = "agenda_app"
    
    # Forçamos a criação da sessão e garantimos que ela termine antes de prosseguir
    print("Conectando ao serviço de sessão...")
    await servico_sessao.create_session(
        session_id=session_id, 
        user_id=user_id, 
        app_name=app_name
    )
        
    # 2. Inicialização do Runner (Orquestrador ReAct)
    runner = Runner(
        agent=root_agent, 
        app_name=app_name,
        session_service=servico_sessao
    )
    
    class MensagemUsuario:
        def __init__(self, text: str, role: str = "user"):
            self.text = text
            self.role = role

    while True:
        try:
            user_input = input("\nVocê 👤: ")
            if user_input.strip().lower() == 'sair':
                print("\nEncerrando a Agenda Inteligente. Até mais! 👋")
                break
                
            if not user_input.strip():
                continue
                
            print("\nAgente 🤖 (Pensando)...")
            nova_mensagem = MensagemUsuario(text=user_input, role="user")
            
            tentativas = 3
            espera = 2  
            
            for i in range(tentativas):
                try:
                    # Chamar o gerador de eventos do Runner
                    eventos = runner.run(
                        user_id=user_id,
                        session_id=session_id,
                        new_message=nova_mensagem
                    )
                    
                    # CORREÇÃO CRÍTICA: Mudança para 'async for' para processar o stream assíncrono do ADK
                    async for evento in eventos:
                        if hasattr(evento, 'text') and evento.text:
                            print(f"\nAgente 🤖: {evento.text}")
                        elif hasattr(evento, 'content') and evento.content:
                            print(f"\nAgente 🤖: {evento.content}")
                    break  
                    
                except Exception as e:
                    if "503" in str(e) and i < tentativas - 1:
                        print(f"⚠️ Servidor ocupado. Tentativa {i+1}/{tentativas}. Aguardando {espera}s...")
                        time.sleep(espera)
                        espera *= 2  
                    else:
                        raise e  
                        
        except KeyboardInterrupt:
            print("\n\nSessão encerrada pelo usuário.")
            break
        except Exception as e:
            print(f"\n❌ Erro na comunicação com a IA: {str(e)}")