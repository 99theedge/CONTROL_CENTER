import os
import hashlib


def hash_file(path: str) -> str:
    """Retourne le hash SHA-256 d’un fichier."""
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def basic_file_checks(path: str) -> dict:
    """
    Petits contrôles simples :
    - fichier vide
    - script non exécutable, etc.
    """
    anomalies = []

    try:
        if os.path.getsize(path) == 0:
            anomalies.append("Fichier vide")

        if path.endswith(".sh") and not os.access(path, os.X_OK):
            anomalies.append("Script shell non exécutable")

        return {
            "file": path,
            "anomalies": anomalies,
        }

    except Exception as e:
        return {"file": path, "error": str(e)}
