from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from mini_mes.infrastructure.database.session import get_db
from mini_mes.interfaces.schemas.production import ProductionOrderCreate, ProductionOrderResponse
from mini_mes.modules.production.infrastructure.models import Machine, ProductionOrder

router = APIRouter(prefix="/production", tags=["Production"])


@router.post("/orders", response_model=ProductionOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(order_in: ProductionOrderCreate, db: AsyncSession = Depends(get_db)):
    # 1. Verifica se a máquina existe
    machine_result = await db.execute(select(Machine).where(Machine.id == order_in.machine_id))
    machine = machine_result.scalar_one_or_none()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    # 2. Verifica se a ordem já existe (idempotência)
    existing_order = await db.execute(
        select(ProductionOrder).where(ProductionOrder.erp_order_id == order_in.erp_order_id)
    )
    if existing_order.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="ERP Order ID already exists")

    # 3. Cria a ordem no banco
    new_order = ProductionOrder(
        erp_order_id=order_in.erp_order_id,
        product_code=order_in.product_code,
        target_quantity=order_in.target_quantity,
        machine_id=order_in.machine_id,
    )
    db.add(new_order)
    await db.commit()
    await db.refresh(new_order)

    return new_order
