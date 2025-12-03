import os
import logging
from flask import Flask, request, jsonify
# on importe directement les fonctions trouvées
from agent.core.ai_core import ask_cyber_ai
from agent.main import execute_action

# Logging simple
LOGFILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs", "system.log")
logging.basicConfig(filename=LOGFILE, level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("jarvis_api")

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "jarvis": True})

@app.route("/status", methods=["GET"])
def status():
    # on peut renvoyer un statut simple
    return jsonify({"status":"ok", "note":"Jarvis API up"})

@app.route("/run", methods=["POST"])
def run():
    """
    POST JSON body:
      { "text": "commande ou phrase à analyser" }
    Returns JSON with either 'result' (action result) or 'error'
    """
    data = request.get_json(force=True, silent=True)
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' in JSON body"}), 400

    text = data["text"]
    try:
        # Appel à la fonction qui interroge l'IA (renvoie une string JSON ou texte)
        response = ask_cyber_ai(text)
        logger.info("ask_cyber_ai returned: %s", str(response)[:400])

        # Si la réponse est déjà un dict, on le passe. Sinon on tente json.loads dans execute_action.
        # execute_action s'attend à un dict (d'après grep), donc on essaie d'en faire un.
        import json
        try:
            parsed = json.loads(response) if isinstance(response, str) else response
        except Exception:
            # si réponse n'est pas JSON, on envoie directement comme message à execute_action
            parsed = {"_raw_text": response}

        result = execute_action(parsed)
        logger.info("execute_action result: %s", str(result)[:400])
        return jsonify({"result": result})
    except Exception as e:
        logger.exception("Error in /run:")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # port par défaut 8001, modifiable via env OPERATOR_PORT
    port = int(os.getenv("OPERATOR_PORT", "8001"))
    app.run(host="127.0.0.1", port=port)
