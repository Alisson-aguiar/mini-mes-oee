from dataclasses import dataclass


@dataclass
class OeeResult:
    availability: float
    performance: float
    quality: float
    oee: float


class OeeCalculator:
    @staticmethod
    def calculate(
        planned_time_minutes: float,
        downtime_minutes: float,
        ideal_cycle_time_seconds: float,
        total_produced: int,
        total_scrapped: int,
    ) -> OeeResult:

        # 1. Disponibilidade (Availability)
        run_time = planned_time_minutes - downtime_minutes
        availability = run_time / planned_time_minutes if planned_time_minutes > 0 else 0.0

        # 2. Performance
        # Tempo ideal = (Peças produzidas * tempo de ciclo) / 60 (para minutos)
        ideal_time_minutes = (total_produced * ideal_cycle_time_seconds) / 60
        performance = ideal_time_minutes / run_time if run_time > 0 else 0.0

        # 3. Qualidade (Quality)
        good_parts = total_produced - total_scrapped
        quality = good_parts / total_produced if total_produced > 0 else 0.0

        # 4. OEE Final
        oee = availability * performance * quality

        # Garantir que fiquem entre 0.0 e 1.0 (evita bugs matemáticos)
        return OeeResult(
            availability=round(min(max(availability, 0.0), 1.0), 4),
            performance=round(min(max(performance, 0.0), 1.0), 4),
            quality=round(min(max(quality, 0.0), 1.0), 4),
            oee=round(min(max(oee, 0.0), 1.0), 4),
        )
