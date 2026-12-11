# 🏭 Mini-MES OEE - Smart Manufacturing System

![CI Pipeline](https://github.com/Alisson-aguiar/mini-mes-oee/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

Um sistema de execução de manufatura (MES) simplificado, focado em **Indústria 4.0**, que integra telemetria de chão de fábrica via **IoT (MQTT)**, cálculo de indicadores **OEE** em tempo real e inspeção de qualidade automatizada utilizando **Visão Computacional (IA)**.

## 🚀 Tecnologias Utilizadas
*   **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2.0 (Async), Alembic, Pydantic V2.
*   **Banco de Dados:** PostgreSQL (via Docker).
*   **Mensageria / IoT:** Eclipse Mosquitto (MQTT), Paho-MQTT.
*   **Inteligência Artificial:** OpenCV, NumPy, Scikit-learn.
*   **Qualidade & DevOps:** Pytest, Ruff, GitHub Actions (CI/CD), Docker Compose.

## 🏗️ Arquitetura
O projeto segue os princípios da **Clean Architecture** (Vertical Slices), separando as responsabilidades em:
*   `interfaces/`: Rotas da API e Schemas de entrada/saída.
*   `modules/`: Regras de negócio (domínio) e repositórios de `production`, `oee` e `quality`.
*   `infrastructure/`: Conexões com Banco de Dados, MQTT e Serviços externos.

## ⚙️ Funcionalidades Principais
1.  **Recepção de Ordens de Produção:** API REST para integração com ERPs (SAP/TOTVS), com validação e proteção contra duplicidade (idempotência).
2.  **Ingestão de Dados IoT:** Um worker em background consome dados de telemetria de máquinas simuladas via protocolo MQTT.
3.  **Cálculo de OEE:** Cálculo em tempo real da Disponibilidade, Performance e Qualidade, salvando snapshots temporais no banco.
4.  **Inspeção de Qualidade com IA:** Endpoint de upload de imagens que utiliza OpenCV para detectar anomalias (defeitos) em peças em uma esteira.

## 🚦 Como Executar o Projeto

### Pré-requisitos
*   Python 3.12+
*   Docker e Docker Compose
*   [uv](https://github.com/astral-sh/uv) (Gerenciador de pacotes)

### Passo a Passo
1. Clone o repositório:
   ```bash
   git clone https://github.com/Alisson-aguiar/mini-mes-oee.git
   cd mini-mes-oee
2. Suba a infraestrutura (Banco e Broker MQTT):
   ```bash
   docker compose up -d
3. Sincronize as dependências:
   ```bash
   uv sync
4. Rode as migrações do banco de dados:
   ```bash
   alembic upgrade head
5. Inicie a API (Terminal 1):
   ```bash
   uv run uvicorn mini_mes.main:app --reload
6. Inicie o simulador de chão de fábrica (Terminal 2):
   ```bash
   uv run python scripts/simulator.py
7. Acesse a documentação interativa (Swagger): http://localhost:8000/docs

### 🧪 Testes e Qualidade
O projeto conta com testes unitários (matemática do OEE) e de integração (API), além de análise estática de código.
Para rodar os testes:
1. Inicie a API (Terminal 1):
   ```bash
   uv run pytest
2. Para rodar o linter:
   ```bash
   uv run ruff check .