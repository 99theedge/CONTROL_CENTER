from openai import OpenAI
from config.config import OPENAI_API_KEY

# Initialisation du client OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)

def ask_cyber_ai(question: str) -> str:
    """
    IA A.R.G.O.S – Réponses :
    - TEXTE normal pour discussions.
    - JSON STRICT pour actions système.
    """

    try:
        completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Tu es A.R.G.O.S, IA de contrôle système.\n"
                        "RÈGLES:\n"
                        "1) Discussion → réponse texte.\n"
                        "2) Action système → JSON STRICT uniquement.\n\n"
                        "Exemples JSON:\n"
                        "{\"action\":\"list_files\",\"path\":\"/home/edges\"}\n"
                        "{\"action\":\"scan_directory_advanced\",\"path\":\"/home/edges/testJarvis\"}\n"
                        "NE PAS ajouter de texte autour du JSON."
                    )
                },
                {"role": "user", "content": question}
            ],
            max_tokens=700,
            temperature=0.2,
        )

        return completion.choices[0].message.content.strip()

    except Exception as e:
        return f"❌ Erreur IA : {str(e)}"
