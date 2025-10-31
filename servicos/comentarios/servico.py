from flask import Flask, jsonify, request
from datetime import datetime
import json
import os

app = Flask(__name__)

COMMENTS_FILE = '/data/comentarios.json'

def carregar_comentarios():
    if os.path.exists(COMMENTS_FILE):
        try:
            with open(COMMENTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def salvar_comentarios(comentarios):
    os.makedirs(os.path.dirname(COMMENTS_FILE), exist_ok=True)
    with open(COMMENTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(comentarios, f, ensure_ascii=False, indent=2)

@app.route('/comentarios', methods=['GET'])
def get_comentarios():
    try:
        comentarios = carregar_comentarios()
        return jsonify({
            "status": "success",
            "total": len(comentarios),
            "comentarios": comentarios
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/comentarios/jogo/<int:jogo_id>', methods=['GET'])
def get_comentarios_jogo(jogo_id):
    try:
        comentarios = carregar_comentarios()
        comentarios_jogo = [c for c in comentarios if c.get("jogo_id") == jogo_id]
        
        return jsonify({
            "status": "success",
            "jogo_id": jogo_id,
            "total": len(comentarios_jogo),
            "comentarios": comentarios_jogo
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/comentarios', methods=['POST'])
def add_comentario():
    try:
        data = request.get_json()
        
        if not data or 'jogo_id' not in data or 'usuario' not in data or 'comentario' not in data:
            return jsonify({
                "status": "error",
                "message": "Dados incompletos. Necessário: jogo_id, usuario, comentario"
            }), 400
        
        comentarios = carregar_comentarios()
        
        novo_comentario = {
            "id": len(comentarios) + 1,
            "jogo_id": data["jogo_id"],
            "usuario": data["usuario"],
            "comentario": data["comentario"],
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        }
        
        comentarios.append(novo_comentario)
        salvar_comentarios(comentarios)
        
        return jsonify({
            "status": "success",
            "message": "Comentário adicionado com sucesso",
            "comentario": novo_comentario
        }), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/comentarios/<int:comentario_id>', methods=['DELETE'])
def delete_comentario(comentario_id):
    try:
        comentarios = carregar_comentarios()
        comentarios_filtrados = [c for c in comentarios if c["id"] != comentario_id]
        
        if len(comentarios) == len(comentarios_filtrados):
            return jsonify({
                "status": "error",
                "message": "Comentário não encontrado"
            }), 404
        
        salvar_comentarios(comentarios_filtrados)
        
        return jsonify({
            "status": "success",
            "message": "Comentário removido com sucesso"
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "comentarios"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)
