from flask import Flask, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

TIMES = [
    "Flamengo", "Palmeiras", "São Paulo", "Corinthians",
    "Grêmio", "Internacional", "Atlético-MG", "Cruzeiro",
    "Botafogo", "Fluminense", "Santos", "Athletico-PR",
    "Vasco", "Bahia", "Fortaleza", "Bragantino"
]

ESTADIOS = {
    "Flamengo": "Maracanã",
    "Palmeiras": "Allianz Parque",
    "São Paulo": "Morumbi",
    "Corinthians": "Neo Química Arena",
    "Grêmio": "Arena do Grêmio",
    "Internacional": "Beira-Rio",
    "Atlético-MG": "Mineirão",
    "Cruzeiro": "Mineirão",
    "Botafogo": "Nilton Santos",
    "Fluminense": "Maracanã",
    "Santos": "Vila Belmiro",
    "Athletico-PR": "Arena da Baixada",
    "Vasco": "São Januário",
    "Bahia": "Fonte Nova",
    "Fortaleza": "Castelão",
    "Bragantino": "Nabi Abi Chedid"
}

def gerar_jogos_futuros():
    jogos = []
    data_atual = datetime.now()
    
    for i in range(8):
        data_jogo = data_atual + timedelta(days=random.randint(1, 20))
        time_casa = random.choice(TIMES)
        time_fora = random.choice([t for t in TIMES if t != time_casa])
        
        jogo = {
            "id": i + 1,
            "data": data_jogo.strftime("%d/%m/%Y"),
            "horario": f"{random.randint(16, 21)}:{random.choice(['00', '30'])}",
            "time_casa": time_casa,
            "time_fora": time_fora,
            "estadio": ESTADIOS.get(time_casa, "Estádio Municipal"),
            "cidade": f"Cidade-{time_casa}",
            "rodada": random.randint(1, 38)
        }
        jogos.append(jogo)
    
    jogos.sort(key=lambda x: datetime.strptime(x["data"], "%d/%m/%Y"))
    return jogos

@app.route('/jogos-futuros', methods=['GET'])
def get_jogos_futuros():
    try:
        jogos = gerar_jogos_futuros()
        return jsonify({
            "status": "success",
            "total": len(jogos),
            "jogos": jogos
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/jogos-futuros/<int:jogo_id>', methods=['GET'])
def get_jogo_futuro_especifico(jogo_id):
    try:
        jogos = gerar_jogos_futuros()
        jogo = next((j for j in jogos if j["id"] == jogo_id), None)
        
        if jogo:
            return jsonify({
                "status": "success",
                "jogo": jogo
            }), 200
        else:
            return jsonify({
                "status": "error",
                "message": "Jogo não encontrado"
            }), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "jogos-futuros"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
