from pydantic import BaseModel, ConfigDict, Field


class ProductionOrderCreate(BaseModel):
    erp_order_id: str = Field(..., description="ID da ordem no ERP (SAP/TOTVS)")
    product_code: str = Field(..., description="Código do produto a ser fabricado")
    target_quantity: float = Field(..., gt=0, description="Quantidade alvo a produzir")
    machine_id: int = Field(..., description="ID da máquina onde será produzido")


class ProductionOrderResponse(BaseModel):
    id: int
    erp_order_id: str
    product_code: str
    target_quantity: float
    status: str
    machine_id: int

    model_config = ConfigDict(from_attributes=True)
