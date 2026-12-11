# ============================================
# Estágio 1: builder — instala dependências
# ============================================
FROM python:3.11-slim AS builder

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev

# ============================================
# Estágio 2: runtime — imagem final enxuta
# ============================================
FROM python:3.11-slim AS runtime

WORKDIR /app

# Copia o ambiente virtual do builder (sem ferramentas de build)
COPY --from=builder /app/.venv /app/.venv
COPY ./src ./src

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app/src"

EXPOSE 8000

# Usuário não-root (segurança)
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

CMD ["uvicorn", "mini_mes.main:app", "--host", "0.0.0.0", "--port", "8000"]
