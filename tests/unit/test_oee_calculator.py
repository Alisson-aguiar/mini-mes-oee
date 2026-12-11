from mini_mes.modules.oee.domain.calculator import OeeCalculator


def test_oee_calculation_perfect_run():
    """Simula uma máquina que rodou 100% do tempo, sem refugo e na velocidade ideal."""
    result = OeeCalculator.calculate(
        planned_time_minutes=480,
        downtime_minutes=0,
        ideal_cycle_time_seconds=1.0,
        total_produced=28800,  # 480 min * 60 s
        total_scrapped=0,
    )
    assert result.availability == 1.0
    assert result.performance == 1.0
    assert result.quality == 1.0
    assert result.oee == 1.0


def test_oee_calculation_with_downtime_and_scrap():
    """Simula uma máquina com paradas e refugos."""
    result = OeeCalculator.calculate(
        planned_time_minutes=100,
        downtime_minutes=20,  # 80 min rodando
        ideal_cycle_time_seconds=1.0,
        total_produced=4000,  # Deveria produzir 4800
        total_scrapped=200,
    )
    # Disponibilidade: 80/100 = 0.8
    assert result.availability == 0.8
    # Performance: (4000 * 1) / 60 = 66.6 min / 80 min = 0.8333
    assert result.performance == 0.8333
    # Qualidade: (4000 - 200) / 4000 = 0.95
    assert result.quality == 0.95
    # OEE: 0.8 * 0.8333 * 0.95 = 0.6333
    assert result.oee == 0.6333
