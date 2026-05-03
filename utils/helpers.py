import os
from dotenv import load_dotenv

def load_config():
    """Carrega as variáveis de ambiente do arquivo .env"""
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("ERRO: GOOGLE_API_KEY não encontrada no arquivo .env")
    return api_key