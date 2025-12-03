import os
from dotenv import load_dotenv

# ⚙️ Localisation ABSOLUE du dossier control_center
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOTENV_PATH = os.path.join(BASE_DIR, ".env")

# 📂 Charge précisément le .env de ce dossier
load_dotenv(DOTENV_PATH)

# 🔑 Récupère la clé
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Petit debug pour vérifier (temporaire)
if not OPENAI_API_KEY:
    print("⚠️ [config.py] Aucune clé OPENAI_API_KEY trouvée dans .env")
else:
    print("✅ [config.py] Clé API chargée (longueur =", len(OPENAI_API_KEY), ")")
