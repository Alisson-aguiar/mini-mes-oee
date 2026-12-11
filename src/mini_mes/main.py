"""
Ponto de entrada da aplicação.
Importa o app de interfaces para manter a separação de camadas:
o Uvicorn aponta para cá, mas a lógica de montagem vive em interfaces/.
"""

from mini_mes.interfaces.main import app

__all__ = ["app"]
