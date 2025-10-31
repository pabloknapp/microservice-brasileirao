import requests
import time
import sys
from datetime import datetime

SERVICES = {
    "resultados": "http://localhost:5001",
    "jogos-futuros": "http://localhost:5002",
    "comentarios": "http://localhost:5003",
    "votacoes": "http://localhost:5004"
}

service_status = {name: True for name in SERVICES.keys()}

def limpar_tela():
    print("\n" * 2)

def verificar_servico(nome, url):
    try:
        response = requests.get(f"{url}/health", timeout=2)
        if response.status_code == 200:
            if not service_status[nome]:
                print(f"Serviço '{nome}' voltou a ficar disponível!")
            service_status[nome] = True
            return True
    except:
        pass
    
    if service_status[nome]:
        print(f"Serviço '{nome}' está indisponível no momento.")
    service_status[nome] = False
    return False

def fazer_requisicao(nome_servico, endpoint, metodo="GET", dados=None):
    url_base = SERVICES.get(nome_servico)
    if not url_base:
        print(f"Serviço '{nome_servico}' não configurado.")
        return None
    
    url_completa = f"{url_base}{endpoint}"
    
    try:
        if metodo == "GET":
            response = requests.get(url_completa, timeout=5)
        elif metodo == "POST":
            response = requests.post(url_completa, json=dados, timeout=5)
        elif metodo == "DELETE":
            response = requests.delete(url_completa, timeout=5)
        
        if response.status_code in [200, 201]:
            service_status[nome_servico] = True
            return response.json()
        else:
            print(f"Erro na requisição: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        if service_status[nome_servico]:
            print(f"Não foi possível conectar ao serviço '{nome_servico}'.")
            service_status[nome_servico] = False
        return None
    except requests.exceptions.Timeout:
        print(f"Timeout ao acessar o serviço '{nome_servico}'.")
        return None
    except Exception as e:
        print(f"Erro: {str(e)}")
        return None

def exibir_menu_principal():
    print("\n" + "="*60)
    print("BRASILEIRÃO SÉRIE A - SISTEMA DE INFORMAÇÕES  ")
    print("="*60)
    
    
    print("\n Status dos Serviços:")
    for nome, url in SERVICES.items():
        status = "Online" if verificar_servico(nome, url) else "Offline"
        print(f"   {nome}: {status}")
    
    print("\nMENU PRINCIPAL:")
    print("1. Ver resultados de jogos passados")
    print("2. Ver jogos futuros agendados")
    print("3. Gerenciar comentários")
    print("4. Gerenciar votações")
    print("5. Verificar status dos serviços")
    print("0. Sair")
    print("-"*60)

def ver_resultados():
    limpar_tela()
    print("\nRESULTADOS DE JOGOS PASSADOS\n")
    
    resultado = fazer_requisicao("resultados", "/resultados")
    
    if resultado and resultado.get("status") == "success":
        resultados = resultado.get("resultados", [])
        print(f"Total de jogos: {len(resultados)}\n")
        
        for r in resultados:
            print(f"Jogo #{r['id']}")
            print(f"Data: {r['data']} às {r['horario']}")
            print(f"Estádio: {r['estadio']}")
            print(f"{r['time_casa']} {r['gols_casa']} x {r['gols_fora']} {r['time_fora']}")
            print(f"Público: {r['publico']:,} pessoas")
            print("-"*50)
    else:
        print("Não foi possível obter os resultados.")
    
    input("\nPressione ENTER para continuar...")

def ver_jogos_futuros():
    limpar_tela()
    print("\nJOGOS FUTUROS AGENDADOS\n")
    
    resultado = fazer_requisicao("jogos-futuros", "/jogos-futuros")
    
    if resultado and resultado.get("status") == "success":
        jogos = resultado.get("jogos", [])
        print(f"Total de jogos agendados: {len(jogos)}\n")
        
        for j in jogos:
            print(f"Jogo #{j['id']}")
            print(f"Data: {j['data']} às {j['horario']}")
            print(f"Local: {j['estadio']} - {j['cidade']}")
            print(f"{j['time_casa']} vs {j['time_fora']}")
            print(f"Rodada: {j['rodada']}")
            print("-"*50)
    else:
        print("Não foi possível obter os jogos futuros.")
    
    input("\nPressione ENTER para continuar...")

def menu_comentarios():
    while True:
        limpar_tela()
        print("\nGERENCIAMENTO DE COMENTÁRIOS\n")
        print("1. Ver todos os comentários")
        print("2. Ver comentários de um jogo específico")
        print("3. Adicionar comentário")
        print("4. Remover comentário")
        print("0. Voltar ao menu principal")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            ver_todos_comentarios()
        elif opcao == "2":
            ver_comentarios_jogo()
        elif opcao == "3":
            adicionar_comentario()
        elif opcao == "4":
            remover_comentario()
        elif opcao == "0":
            break

def ver_todos_comentarios():
    limpar_tela()
    print("\nTODOS OS COMENTÁRIOS\n")
    
    resultado = fazer_requisicao("comentarios", "/comentarios")
    
    if resultado and resultado.get("status") == "success":
        comentarios = resultado.get("comentarios", [])
        
        if comentarios:
            print(f"Total: {len(comentarios)} comentários\n")
            for c in comentarios:
                print(f"ID: #{c['id']} | Jogo #{c['jogo_id']}")
                print(f"USUÁRIO: {c['usuario']} - {c['data_hora']}")
                print(f"COMENTÁRIO: {c['comentario']}")
                print("-"*50)
        else:
            print(" Nenhum comentário encontrado.")
    else:
        print(" Não foi possível obter os comentários.")
    
    input("\n Pressione ENTER para continuar...")

def ver_comentarios_jogo():
    limpar_tela()
    jogo_id = input("Digite o ID do jogo: ").strip()
    
    if not jogo_id.isdigit():
        print(" ID inválido.")
        time.sleep(2)
        return
    
    resultado = fazer_requisicao("comentarios", f"/comentarios/jogo/{jogo_id}")
    
    if resultado and resultado.get("status") == "success":
        comentarios = resultado.get("comentarios", [])
        
        print(f"\n Comentários do Jogo #{jogo_id}")
        print(f"Total: {len(comentarios)}\n")
        
        if comentarios:
            for c in comentarios:
                print(f"#{c['id']}")
                print(f"{c['usuario']} - {c['data_hora']}")
                print(f" {c['comentario']}")
                print("-"*50)
        else:
            print("Nenhum comentário para este jogo.")
    else:
        print("Não foi possível obter os comentários.")
    
    input("\nPressione ENTER para continuar...")

def adicionar_comentario():
    limpar_tela()
    print("\nADICIONAR COMENTÁRIO\n")
    
    jogo_id = input("ID do jogo: ").strip()
    usuario = input("Seu nome: ").strip()
    comentario = input("Comentário: ").strip()
    
    if not jogo_id.isdigit() or not usuario or not comentario:
        print("Dados incompletos ou inválidos.")
        time.sleep(2)
        return
    
    dados = {
        "jogo_id": int(jogo_id),
        "usuario": usuario,
        "comentario": comentario
    }
    
    resultado = fazer_requisicao("comentarios", "/comentarios", "POST", dados)
    
    if resultado and resultado.get("status") == "success":
        print(" Comentário adicionado com sucesso!")
    else:
        print(" Erro ao adicionar comentário.")
    
    time.sleep(2)

def remover_comentario():
    limpar_tela()
    comentario_id = input("Digite o ID do comentário a remover: ").strip()
    
    if not comentario_id.isdigit():
        print(" ID inválido.")
        time.sleep(2)
        return
    
    resultado = fazer_requisicao("comentarios", f"/comentarios/{comentario_id}", "DELETE")
    
    if resultado and resultado.get("status") == "success":
        print("Comentário removido com sucesso!")
    else:
        print("Erro ao remover comentário.")
    
    time.sleep(2)

def menu_votacoes():
    while True:
        limpar_tela()
        print("\nGERENCIAMENTO DE VOTAÇÕES\n")
        print("1. Ver todas as votações")
        print("2. Ver estatísticas de um jogo")
        print("3. Registrar voto")
        print("0. Voltar ao menu principal")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            ver_todas_votacoes()
        elif opcao == "2":
            ver_estatisticas_jogo()
        elif opcao == "3":
            registrar_voto()
        elif opcao == "0":
            break

def ver_todas_votacoes():
    limpar_tela()
    print("\nTODAS AS VOTAÇÕES\n")
    
    resultado = fazer_requisicao("votacoes", "/votacoes")
    
    if resultado and resultado.get("status") == "success":
        votacoes = resultado.get("votacoes", [])
        
        if votacoes:
            print(f"Total: {len(votacoes)} votos\n")
            for v in votacoes:
                print(f" #{v['id']} | Jogo #{v['jogo_id']}")
                print(f" {v['usuario']} - {v['data_hora']}")
                print(f" Voto: {v['voto'].upper()}")
                print("-"*50)
        else:
            print("Nenhum voto registrado.")
    else:
        print("Não foi possível obter as votações.")
    
    input("\nPressione ENTER para continuar...")

def ver_estatisticas_jogo():
    limpar_tela()
    jogo_id = input("Digite o ID do jogo: ").strip()
    
    if not jogo_id.isdigit():
        print("ID inválido.")
        time.sleep(2)
        return
    
    resultado = fazer_requisicao("votacoes", f"/votacoes/jogo/{jogo_id}")
    
    if resultado and resultado.get("status") == "success":
        print(f"\nEstatísticas de Votação - Jogo #{jogo_id}\n")
        print(f"Total de votos: {resultado['total_votos']}\n")
        
        votos = resultado.get("votos", {})
        percentuais = resultado.get("percentuais", {})
        
        print(f" Time da Casa: {votos['casa']} votos ({percentuais['casa']}%) ")
        print(f" Time Visitante: {votos['fora']} votos ({percentuais['fora']}%) ")
        print(f" Empate: {votos['empate']} votos ({percentuais['empate']}%) ")
        
    else:
        print("Não foi possível obter as estatísticas.")
    
    input("\nPressione ENTER para continuar...")

def registrar_voto():
    limpar_tela()
    print("\nREGISTRAR VOTO\n")
    
    jogo_id = input("ID do jogo: ").strip()
    usuario = input("Seu nome: ").strip()
    print("\nOpções de voto: casa | fora | empate")
    voto = input("Seu voto: ").strip().lower()
    
    if not jogo_id.isdigit() or not usuario or voto not in ["casa", "fora", "empate"]:
        print("Dados inválidos.")
        time.sleep(2)
        return
    
    dados = {
        "jogo_id": int(jogo_id),
        "usuario": usuario,
        "voto": voto
    }
    
    resultado = fazer_requisicao("votacoes", "/votacoes", "POST", dados)
    
    if resultado and resultado.get("status") == "success":
        print("Voto registrado com sucesso!")
    elif resultado and resultado.get("message") == "Usuário já votou neste jogo":
        print("Você já votou neste jogo anteriormente.")
    else:
        print("Erro ao registrar voto.")
    
    time.sleep(2)

def verificar_status_servicos():
    limpar_tela()
    print("\nVERIFICAÇÃO DE STATUS DOS SERVIÇOS\n")
    
    for nome, url in SERVICES.items():
        print(f"Testando '{nome}'...", end=" ")
        if verificar_servico(nome, url):
            print("ONLINE")
        else:
            print("OFFLINE")
        time.sleep(0.5)
    
    print("\n" + "-"*60)
    servicos_online = sum(1 for status in service_status.values() if status)
    print(f"Serviços online: {servicos_online}/{len(SERVICES)}")
    
    input("\n Pressione ENTER para continuar...")

def main():
    print("\n Iniciando cliente do Brasileirão...")
    time.sleep(1)
    
    while True:
        try:
            exibir_menu_principal()
            opcao = input("\nEscolha uma opção: ").strip()
            
            if opcao == "1":
                ver_resultados()
            elif opcao == "2":
                ver_jogos_futuros()
            elif opcao == "3":
                menu_comentarios()
            elif opcao == "4":
                menu_votacoes()
            elif opcao == "5":
                verificar_status_servicos()
            elif opcao == "0":
                print("\nEncerrando cliente.")
                sys.exit(0)
            else:
                print("Opção inválida.")
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\nOperação cancelada pelo usuário.")
            confirma = input("Deseja realmente sair? (s/n): ").strip().lower()
            if confirma == 's':
                print("\nSaindo...")
                sys.exit(0)
        except Exception as e:
            print(f"\nErro inesperado: {str(e)}")
            time.sleep(2)

if __name__ == "__main__":
    main()
