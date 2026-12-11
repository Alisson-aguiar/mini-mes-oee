import json
import random
import time

import paho.mqtt.client as mqtt

# Configurações
BROKER = "localhost"
PORT = 1883
MACHINE_ID = 1
TOPIC = f"mes/machine/{MACHINE_ID}/telemetry"


def simulate():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="simulador-plc")
    client.connect(BROKER, PORT)
    client.loop_start()

    print(f"Iniciando simulação da Máquina {MACHINE_ID}...")
    total_produced = 0
    total_scrapped = 0
    elapsed_minutes = 0.0

    try:
        while True:
            # Simula que cada 5 segundos reais, passam-se 5 minutos na fábrica
            elapsed_minutes += 5.0

            # A máquina tem 5% de chance de parar (downtime acumulado)
            downtime = elapsed_minutes * 0.05

            # Produção realista: em 5 minutos, com ciclo de 2.5s, o ideal é 120 peças
            # Vamos produzir um pouco abaixo do ideal para a performance ser ~85%
            pecas_no_ciclo = random.randint(90, 105)
            refugo_no_ciclo = random.randint(1, 3)

            total_produced += pecas_no_ciclo
            total_scrapped += refugo_no_ciclo

            payload = {
                "planned_time_minutes": elapsed_minutes,
                "downtime_minutes": downtime,
                "ideal_cycle_time_seconds": 2.5,
                "total_produced": total_produced,
                "total_scrapped": total_scrapped,
            }

            client.publish(TOPIC, json.dumps(payload))
            print(
                f"Enviado: {total_produced} produzidas, {total_scrapped} refugos "
                f"(Tempo decorrido: {elapsed_minutes} min)."
            )
            time.sleep(5)  # Envia a cada 5 segundos

    except KeyboardInterrupt:
        print("\nSimulação encerrada.")
        client.loop_stop()


if __name__ == "__main__":
    simulate()
