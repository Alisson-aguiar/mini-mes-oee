from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações centralizadas, validadas na inicialização."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_name: str = "Mini-MES OEE"
    app_env: str = "development"
    debug: bool = True

    # Banco
    database_url: str = "postgresql+asyncpg://mes_user:mes_pass@localhost:5432/mini_mes"
    database_pool_size: int = 5
    database_max_overflow: int = 10

    # MQTT
    mqtt_broker_host: str = "localhost"
    mqtt_broker_port: int = 1883
    mqtt_client_id: str = "mini-mes-api"
    mqtt_topic_prefix: str = "mes"

    # OPC UA
    opcua_endpoint: str = "opc.tcp://localhost:4840/mini-mes/simulator/"


settings = Settings()
