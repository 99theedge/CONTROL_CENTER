#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict

# Essaie d'importer l'IA locale (ask_cyber_ai)
try:
    # si tu exécutes avec PYTHONPATH="$PWD" cela devrait importer agent.core.ai_core
    from agent.core.ai_core import ask_cyber_ai  # preferé si tu exécutes en module
except Exception:
    try:
        # fallback si tu lances depuis le dossier agent directement
        from ai_core import ask_cyber_ai
    except Exception:
        # fallback très simple pour debug local si ai_core absent
        def ask_cyber_ai(prompt: str) -> str:
            # renvoie un JSON simple qui demande une action "help"
            sample = {"action": "help"}
            return json.dumps(sample)

# Essaie d'importer les actions système spécifiques
try:
    # si ton projet a agent/actions/system_actions.py
    from agent.actions import system_actions as actions
except Exception:
    try:
        import system_actions as actions  # si system_actions.py est dans le même dossier
    except Exception:
        # fallback minimal pour opérations fichiers/commande
        class _LocalActions:
            @staticmethod
            def list_files(path="."):
                try:
                    return {"files": os.listdir(path)}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def read_file(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        return {"content": f.read()}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def write_file(path, content):
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(content)
                    return {"ok": True}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def run_command(cmd):
                try:
                    out = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True)
                    return {"output": out}
                except subprocess.CalledProcessError as e:
                    return {"error": e.output or str(e)}

            @staticmethod
            def create_dir(path):
                try:
                    os.makedirs(path, exist_ok=True)
                    return {"ok": True}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def delete_path(path):
                try:
                    if os.path.isdir(path):
                        shutil.rmtree(path)
                    else:
                        os.remove(path)
                    return {"ok": True}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def copy_file(src, dst):
                try:
                    shutil.copy2(src, dst)
                    return {"ok": True}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def move_path(src, dst):
                try:
                    shutil.move(src, dst)
                    return {"ok": True}
                except Exception as e:
                    return {"error": str(e)}

            @staticmethod
            def scan_directory_advanced(path):
                try:
                    result = []
                    for root, dirs, files in os.walk(path):
                        result.append({"root": root, "dirs": dirs, "files": files})
                    return {"report": result}
                except Exception as e:
                    return {"error": str(e)}

        actions = _LocalActions()


# Essaie d'importer des fonctions trading si elles existent
try:
    # import conventionnel : modules/trading_engine.py (au niveau CONTROL_CENTER/modules)
    from modules.trading_engine import get_price, simple_signal, analyse_forex, analyse_volatility
except Exception:
    # fallback: fonctions minimalistes
    def get_price(symbol: str) -> float:
        # valeur factice si pas de vrai moteur
        return 100.0

    def simple_signal(price: float) -> str:
        return "HOLD" if price else "UNKNOWN"

    def analyse_forex(pair: str) -> Dict[str, Any]:
        return {"pair": pair, "analysis": "fallback analysis", "recommendation": "HOLD"}

    def analyse_volatility(pair: str) -> Dict[str, Any]:
        return {"pair": pair, "volatility_index": 0.0}


def execute_action(data: Dict[str, Any]):
    """
    Exécute l'action demandée. data doit être un dict (par ex. reçu depuis l'IA).
    Retourne un dict (serialisable en JSON) ou une structure simple.
    """

    if not isinstance(data, dict):
        return {"status": "error", "message": "Payload non JSON/dict reçu", "received": str(data)}

    # Sécurité : récupérer l'action
    action = data.get("action", "") or data.get("task", "")

    # ========== ACTIONS TRADING / FINANCE ==========
    if action == "analyse_forex":
        pair = data.get("pair", "EURUSD")
        try:
            report = analyse_forex(pair)
            return {"status": "ok", "result": report}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    if action == "analyse_volatility":
        pair = data.get("pair", "EURUSD")
        try:
            report = analyse_volatility(pair)
            return {"status": "ok", "result": report}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    if action == "fetch_market_data":
        symbol = data.get("symbol", "BTCUSDT")
        try:
            price = get_price(symbol)
            signal = simple_signal(price)
            return {"status": "ok", "symbol": symbol, "price": price, "signal": signal}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    if action == "status_check":
        return {"status": "ok", "system": "🟢 Trading engine opérationnel."}

    # ========== ACTIONS SYSTÈME / FICHIERS / COMMANDES ==========
    if action == "list_files":
        path = data.get("path", ".")
        return {"status": "ok", "result": actions.list_files(path)}

    if action == "read_file":
        path = data.get("path", "")
        return {"status": "ok", "result": actions.read_file(path)}

    if action == "write_file":
        path = data.get("path", "")
        content = data.get("content", "")
        return {"status": "ok", "result": actions.write_file(path, content)}

    if action == "run_command":
        cmd = data.get("command", "")
        return {"status": "ok", "result": actions.run_command(cmd)}

    if action == "create_dir":
        path = data.get("path", "")
        return {"status": "ok", "result": actions.create_dir(path)}

    if action == "delete_path":
        path = data.get("path", "")
        return {"status": "ok", "result": actions.delete_path(path)}

    if action == "copy_file":
        src = data.get("src", "")
        dst = data.get("dst", "")
        return {"status": "ok", "result": actions.copy_file(src, dst)}

    if action == "move_path":
        src = data.get("src", "")
        dst = data.get("dst", "")
        return {"status": "ok", "result": actions.move_path(src, dst)}

    if action == "scan_directory_advanced":
        path = data.get("path", ".")
        return {"status": "ok", "result": actions.scan_directory_advanced(path)}

    # ========== AIDE / HELP ==========
    if action in {"help", "", None}:
        return {
            "status": "ok",
            "help": [
                "analyse_forex (pair)",
                "analyse_volatility (pair)",
                "fetch_market_data (symbol)",
                "status_check",
                "list_files (path)",
                "read_file (path)",
                "write_file (path, content)",
                "run_command (command)"
            ]
        }

    # ========== ACTION INCONNUE ==========
    return {"status": "error", "message": f"Action inconnue : {action}", "received": data}
    # ========== ACTIONS GIT ==========
    if action == "git_status":
        from agent.actions import system_actions as sa
        return sa.git_status()

    if action == "git_log":
        from agent.actions import system_actions as sa
        return sa.git_log(data.get("n", 10))

    if action == "git_add_and_commit":
        from agent.actions import system_actions as sa
        return sa.git_add_and_commit(data.get("message", "update from Jarvis"))

    if action == "git_push":
        from agent.actions import system_actions as sa
        return sa.git_push()

def main():
    print("🧠 SYSTEME JARVIS – Mode JSON activé")
    print("Tape 'exit' pour quitter.\n")

    while True:
        try:
            user_input = input("🟦 Vous : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n🟪 Jarvis : Au revoir.")
            break

        if user_input.lower() in {"exit", "quit"}:
            print("🟪 Jarvis : Au revoir.")
            break

        # ask_cyber_ai doit renvoyer un JSON string (par ex. {"action": "help"})
        response = ask_cyber_ai(user_input)

        # si response est déjà un dict, on l'utilise tel quel
        try:
            data = response if isinstance(response, dict) else json.loads(response)
        except Exception:
            # si l'IA a renvoyé du texte libre, on le renvoie tel quel pour debug
            print("🟪 Jarvis :", response)
            continue

        # exécute l'action
        try:
            result = execute_action(data)
            # affiche résultat de façon lisible
            print("🟪 Jarvis :", json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as e:
            print("🟪 Jarvis : erreur lors de l'exécution de l'action ->", str(e))


if __name__ == "__main__":
    main()
