from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from mini_mes.infrastructure.database.session import get_db
from mini_mes.modules.production.infrastructure.models import (
    InspectionResult,
    Machine,
    QualityInspection,
)
from mini_mes.modules.quality.domain.vision import QualityInspector

router = APIRouter(prefix="/quality", tags=["Quality"])


@router.post("/inspect/{machine_id}")
async def inspect_part(
    machine_id: int, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)
):
    # 1. Verifica se a máquina existe
    machine_result = await db.execute(select(Machine).where(Machine.id == machine_id))
    if not machine_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Machine not found")

    # 2. Lê a imagem
    image_bytes = await file.read()

    # 3. Chama a Inteligência Artificial
    try:
        analysis = QualityInspector.inspect_image(image_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 4. Salva no banco de dados
    inspection = QualityInspection(
        machine_id=machine_id,
        result=InspectionResult(analysis["result"]),
        confidence=analysis["confidence"],
        defect_area=analysis["defect_area"],
    )
    db.add(inspection)
    await db.commit()
    await db.refresh(inspection)

    return {
        "inspection_id": inspection.id,
        "machine_id": machine_id,
        "result": inspection.result,
        "confidence": float(inspection.confidence),
        "defect_area": float(inspection.defect_area),
        "timestamp": inspection.created_at,
    }
