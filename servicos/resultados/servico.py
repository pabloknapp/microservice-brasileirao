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

def gerar_resultados_passados():
    resultados = []
    data_atual = datetime.now()
    
    for i in range(10):
        data_jogo = data_atual - timedelta(days=random.randint(1, 30))
        time_casa = random.choice(TIMES)
        time_fora = random.choice([t for t in TIMES if t != time_casa])
        
        gols_casa = random.randint(0, 4)
        gols_fora = random.randint(0, 4)
        
        resultado = {
            "id": i + 1,
            "data": data_jogo.strftime("%d/%m/%Y"),
            "horario": f"{random.randint(16, 21)}:{random.choice(['00', '30'])}",
            "time_casa": time_casa,
            "time_fora": time_fora,
            "gols_casa": gols_casa,
            "gols_fora": gols_fora,
            "estadio": f"Estádio do {time_casa}",
            "publico": random.randint(10000, 60000)
        }
        resultados.append(resultado)
    
    resultados.sort(key=lambda x: datetime.strptime(x["data"], "%d/%m/%Y"), reverse=True)
    return resultados

@app.route('/resultados', methods=['GET'])
def get_resultados():
    try:
        resultados = gerar_resultados_passados()
        return jsonify({
            "status": "success",
            "total": len(resultados),
            "resultados": resultados
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/resultados/<int:jogo_id>', methods=['GET'])
def get_resultado_especifico(jogo_id):
    try:
        resultados = gerar_resultados_passados()
        resultado = next((r for r in resultados if r["id"] == jogo_id), None)
        
        if resultado:
            return jsonify({
                "status": "success",
                "resultado": resultado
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
    return jsonify({"status": "healthy", "service": "resultados"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
