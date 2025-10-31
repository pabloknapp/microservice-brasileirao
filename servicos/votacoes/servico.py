from flask import Flask, jsonify, request
from datetime import datetime
import json
import os

app = Flask(__name__)

VOTES_FILE = '/data/votacoes.json'

def carregar_votacoes():
    if os.path.exists(VOTES_FILE):
        try:
            with open(VOTES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def salvar_votacoes(votacoes):
    os.makedirs(os.path.dirname(VOTES_FILE), exist_ok=True)
    with open(VOTES_FILE, 'w', encoding='utf-8') as f:
        json.dump(votacoes, f, ensure_ascii=False, indent=2)

@app.route('/votacoes', methods=['GET'])
def get_votacoes():
    try:
        votacoes = carregar_votacoes()
        return jsonify({
            "status": "success",
            "total": len(votacoes),
            "votacoes": votacoes
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/votacoes/jogo/<int:jogo_id>', methods=['GET'])
def get_votacoes_jogo(jogo_id):
    try:
        votacoes = carregar_votacoes()
        votos_jogo = [v for v in votacoes if v.get("jogo_id") == jogo_id]
        votos_casa = sum(1 for v in votos_jogo if v.get("voto") == "casa")
        votos_fora = sum(1 for v in votos_jogo if v.get("voto") == "fora")
        votos_empate = sum(1 for v in votos_jogo if v.get("voto") == "empate")
        total_votos = len(votos_jogo)
        
        percentuais = {
            "casa": round((votos_casa / total_votos * 100), 2) if total_votos > 0 else 0,
            "fora": round((votos_fora / total_votos * 100), 2) if total_votos > 0 else 0,
            "empate": round((votos_empate / total_votos * 100), 2) if total_votos > 0 else 0
        }
        
        return jsonify({
            "status": "success",
            "jogo_id": jogo_id,
            "total_votos": total_votos,
            "votos": {
                "casa": votos_casa,
                "fora": votos_fora,
                "empate": votos_empate
            },
            "percentuais": percentuais
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/votacoes', methods=['POST'])
def add_votacao():
    try:
        data = request.get_json()
        
        if not data or 'jogo_id' not in data or 'usuario' not in data or 'voto' not in data:
            return jsonify({
                "status": "error",
                "message": "Dados incompletos. Necessário: jogo_id, usuario, voto"
            }), 400
        
        voto = data["voto"].lower()
        if voto not in ["casa", "fora", "empate"]:
            return jsonify({
                "status": "error",
                "message": "Voto inválido. Use: casa, fora ou empate"
            }), 400
        
        votacoes = carregar_votacoes()
        
        usuario_ja_votou = any(
            v["jogo_id"] == data["jogo_id"] and v["usuario"] == data["usuario"]
            for v in votacoes
        )
        
        if usuario_ja_votou:
            return jsonify({
                "status": "error",
                "message": "Usuário já votou neste jogo"
            }), 409
        
        novo_voto = {
            "id": len(votacoes) + 1,
            "jogo_id": data["jogo_id"],
            "usuario": data["usuario"],
            "voto": voto,
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        }
        
        votacoes.append(novo_voto)
        salvar_votacoes(votacoes)
        
        return jsonify({
            "status": "success",
            "message": "Voto registrado com sucesso",
            "voto": novo_voto
        }), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "votacoes"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=True)
