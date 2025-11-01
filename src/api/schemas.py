from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

class BusinessType(str, Enum):
    LLC = "LLC"
    INDIVIDUAL_ENTREPRENEUR = "INDIVIDUAL_ENTREPRENEUR"
    JSC = "JSC"

class RiskLevel(str, Enum):
    VERY_LOW = "VERY_LOW"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"

class Decision(str, Enum):
    APPROVED = "APPROVED"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    REJECTED = "REJECTED"

class ScoringRequest(BaseModel):
    companyName: str = Field(..., description="Название компании", example="ООО 'Ромашка'")
    inn: str = Field(..., description="ИНН (10 или 12 цифр)", example="1234567890", min_length=10, max_length=12)
    businessType: BusinessType = Field(..., description="Тип бизнеса", example=BusinessType.LLC)
    yearsInBusiness: int = Field(..., ge=0, le=50, description="Лет в бизнесе", example=3)
    annualRevenue: float = Field(..., ge=0, description="Годовая выручка в рублях", example=5000000.00)
    requestedAmount: float = Field(..., ge=0, description="Запрашиваемая сумма в рублях", example=1000000.00)
    employeeCount: int = Field(..., ge=1, description="Количество сотрудников", example=10)
    hasExistingLoans: bool = Field(..., description="Есть существующие кредиты", example=False)
    existingLoanAmount: float = Field(0.0, ge=0, description="Сумма существующих кредитов в рублях", example=0.00)
    application_id: Optional[int] = Field(None, description="Внутренний ID заявки")

    @validator('inn')
    def validate_inn(cls, v):
        if not v.isdigit():
            raise ValueError('INN must contain only digits')
        if len(v) not in [10, 12]:
            raise ValueError('INN must be 10 or 12 digits long')
        return v

    @validator('requestedAmount')
    def validate_requested_amount(cls, v, values):
        if 'annualRevenue' in values and v > values['annualRevenue'] * 5:
            raise ValueError('Requested amount cannot exceed 5x annual revenue')
        return v

class ScoringResponse(BaseModel):
    application_id: Optional[int] = Field(None, description="ID заявки")
    score: int = Field(..., ge=0, le=1000, description="Скоринговый балл (0-1000)", example=785)
    risk_level: RiskLevel = Field(..., description="Уровень риска", example=RiskLevel.LOW)
    decision: Decision = Field(..., description="Решение", example=Decision.APPROVED)
    approved_amount: float = Field(..., description="Одобренная сумма в рублях", example=900000.00)
    interest_rate: float = Field(..., description="Процентная ставка", example=15.5)
    term_months: int = Field(..., description="Срок кредита в месяцах", example=36)
    factors: str = Field(..., description="Факторы, повлиявшие на решение", example="stable_business; high_revenue")
    probability_of_default: float = Field(..., ge=0, le=1, description="Вероятность дефолта", example=0.045)
    processing_time_ms: int = Field(..., description="Время обработки в миллисекундах", example=150)
    model_version: str = Field(..., description="Версия модели", example="1.0.0")
    timestamp: str = Field(..., description="Время обработки запроса", example="2024-01-15T14:30:25Z")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class BatchScoringRequest(BaseModel):
    applications: List[ScoringRequest] = Field(..., description="Список заявок для скоринга")

class BatchScoringResponse(BaseModel):
    processed_count: int = Field(..., description="Количество обработанных заявок", example=5)
    results: List[ScoringResponse] = Field(..., description="Результаты скоринга")

class ModelInfo(BaseModel):
    version: str = Field(..., description="Версия модели", example="1.0.0")
    is_ready: bool = Field(..., description="Готова ли модель к работе", example=True)
    feature_count: int = Field(..., description="Количество используемых признаков", example=25)
    model_type: str = Field(..., description="Тип модели", example="RandomForest")
    training_date: str = Field(..., description="Дата обучения модели", example="2024-01-15")
    performance_metrics: Optional[Dict[str, float]] = Field(None, description="Метрики производительности")

class HealthCheck(BaseModel):
    status: str = Field(..., description="Статус сервиса", example="healthy")
    service: str = Field(..., description="Название сервиса", example="BizScore Pro ML")
    version: str = Field(..., description="Версия сервиса", example="2.0.0")
    timestamp: str = Field(..., description="Время проверки", example="2024-01-15T14:30:25Z")

class TrainingRequest(BaseModel):
    training_data_url: Optional[str] = Field(None, description="URL тренировочных данных")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Параметры обучения")

class TrainingResponse(BaseModel):
    status: str = Field(..., description="Статус обучения", example="started")
    training_id: str = Field(..., description="ID тренировки", example="train_12345")
    message: str = Field(..., description="Сообщение", example="Training started successfully")
    timestamp: str = Field(..., description="Время начала обучения", example="2024-01-15T14:30:25Z")

class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Описание ошибки", example="Internal server error")
    error_code: Optional[str] = Field(None, description="Код ошибки", example="VALIDATION_ERROR")
    timestamp: str = Field(..., description="Время ошибки", example="2024-01-15T14:30:25Z")