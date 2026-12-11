import asyncio
import json
import logging

import paho.mqtt.client as mqtt

from mini_mes.core.config import settings
from mini_mes.infrastructure.database.session import AsyncSessionLocal
from mini_mes.modules.oee.domain.calculator import OeeCalculator
from mini_mes.modules.production.infrastructure.models import OeeSnapshot

logger = logging.getLogger(__name__)


class MqttClient:
    def __init__(self):
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=settings.mqtt_client_id
        )
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.loop = None

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        logger.info(f"Conectado ao MQTT Broker com código: {rc}")
        # Inscreve no tópico onde o simulador envia dados
        client.subscribe(f"{settings.mqtt_topic_prefix}/machine/+/telemetry")

    def _on_message(self, client, userdata, msg):
        """Recebe a mensagem síncrona do MQTT e joga para o loop asyncio."""
        try:
            payload = json.loads(msg.payload.decode())
            machine_id = int(
                msg.topic.split("/")[2]
            )  # Pega o ID do tópico 'mes/machine/1/telemetry'

            # Agenda a execução assíncrona no loop principal do FastAPI
            if self.loop and self.loop.is_running():
                asyncio.run_coroutine_threadsafe(
                    self._process_telemetry(machine_id, payload), self.loop
                )
        except Exception as e:
            logger.error(f"Erro ao processar mensagem MQTT: {e}")

    async def _process_telemetry(self, machine_id: int, payload: dict):
        """Calcula o OEE e salva no banco de dados."""
        try:
            result = OeeCalculator.calculate(
                planned_time_minutes=payload["planned_time_minutes"],
                downtime_minutes=payload["downtime_minutes"],
                ideal_cycle_time_seconds=payload["ideal_cycle_time_seconds"],
                total_produced=payload["total_produced"],
                total_scrapped=payload["total_scrapped"],
            )

            async with AsyncSessionLocal() as session:
                snapshot = OeeSnapshot(
                    machine_id=machine_id,
                    availability=result.availability,
                    performance=result.performance,
                    quality=result.quality,
                    oee=result.oee,
                )
                session.add(snapshot)
                await session.commit()
                logger.info(f"OEE Atualizado para Máquina {machine_id}: {result.oee * 100:.2f}%")
        except Exception as e:
            logger.error(f"Erro ao calcular OEE: {e}")

    def start(self):
        self.loop = asyncio.get_running_loop()
        self.client.connect(settings.mqtt_broker_host, settings.mqtt_broker_port, 60)
        self.client.loop_start()  # Roda o MQTT em uma thread separada
        logger.info("MQTT Client iniciado em background.")

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()


mqtt_client = MqttClient()
