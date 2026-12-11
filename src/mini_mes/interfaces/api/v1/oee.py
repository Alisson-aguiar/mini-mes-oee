from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from mini_mes.infrastructure.database.session import get_db
from mini_mes.modules.production.infrastructure.models import OeeSnapshot

router = APIRouter(prefix="/oee", tags=["OEE"])


@router.get("/{machine_id}/latest")
async def get_latest_oee(machine_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(OeeSnapshot)
        .where(OeeSnapshot.machine_id == machine_id)
        .order_by(desc(OeeSnapshot.created_at))
        .limit(1)
    )
    oee = result.scalar_one_or_none()

    if not oee:
        raise HTTPException(
            status_code=404, detail="Nenhum dado de OEE encontrado para esta máquina"
        )

    return {
        "machine_id": oee.machine_id,
        "oee_percentage": float(oee.oee) * 100,
        "availability_percentage": float(oee.availability) * 100,
        "performance_percentage": float(oee.performance) * 100,
        "quality_percentage": float(oee.quality) * 100,
        "timestamp": oee.created_at,
    }
