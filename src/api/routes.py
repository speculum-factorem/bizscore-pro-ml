from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from typing import List, Optional
import pandas as pd
from loguru import logger

from .schemas import (
    ScoringRequest, 
    ScoringResponse, 
    BatchScoringRequest,
    BatchScoringResponse,
    ModelInfo,
    HealthCheck
)
from ..services.scoring_service import ScoringService
from ..services.training_service import TrainingService
from ..utils.logger import JSONLogger

router = APIRouter(prefix="/api/v1", tags=["scoring"])

# Инициализация сервисов
scoring_service = ScoringService()
training_service = TrainingService()

@router.get("/", response_model=HealthCheck)
async def root():
    """Проверка работоспособности сервиса"""
    return {
        "status": "healthy",
        "service": "BizScore Pro ML", 
        "version": "1.0.0"
    }

@router.get("/health")
async def health_check():
    """Детальная проверка работоспособности"""
    model_health = scoring_service.model is not None and scoring_service.model.is_trained
    
    return {
        "status": "healthy" if model_health else "degraded",
        "model_loaded": model_health,
        "service": "BizScore Pro ML",
        "timestamp": pd.Timestamp.now().isoformat()
    }

@router.post("/score", response_model=ScoringResponse)
async def score_application(
    request: ScoringRequest,
    background_tasks: BackgroundTasks
):
    """
    Скоринг бизнес-заявки
    
    Параметры:
    - **companyName**: Название компании
    - **inn**: ИНН (10 или 12 цифр)
    - **businessType**: Тип бизнеса
    - **yearsInBusiness**: Лет в бизнесе  
    - **annualRevenue**: Годовая выручка
    - **requestedAmount**: Запрашиваемая сумма
    - **employeeCount**: Количество сотрудников
    - **hasExistingLoans**: Есть существующие кредиты
    - **existingLoanAmount**: Сумма существующих кредитов
    """
    try:
        logger.info(f"Scoring application for: {request.companyName}")
        
        # Валидация ИНН
        if not await validate_inn(request.inn):
            raise HTTPException(status_code=400, detail="Invalid INN format")
        
        # Преобразуем в DataFrame для модели
        application_data = pd.DataFrame([request.dict()])
        
        # Получаем предсказание
        result = scoring_service.predict(application_data)
        
        # Логируем в фоне
        background_tasks.add_task(
            JSONLogger.log_prediction,
            getattr(request, 'application_id', 0),
            result.score,
            result.decision,
            result.processing_time_ms
        )
        
        logger.info(f"Scoring completed - Score: {result.score}, Decision: {result.decision}")
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Scoring error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/score/batch", response_model=BatchScoringResponse)
async def score_batch_applications(
    request: BatchScoringRequest,
    background_tasks: BackgroundTasks
):
    """Пакетный скоринг нескольких заявок"""
    try:
        logger.info(f"Batch scoring {len(request.applications)} applications")
        
        # Валидация всех заявок
        for app in request.applications:
            if not await validate_inn(app.inn):
                raise HTTPException(status_code=400, detail=f"Invalid INN: {app.inn}")
        
        applications_data = pd.DataFrame([app.dict() for app in request.applications])
        results = scoring_service.batch_predict(applications_data)
        
        # Логируем batch результат
        background_tasks.add_task(
            lambda: logger.info(f"Batch scoring completed: {len(results)} applications processed")
        )
        
        return BatchScoringResponse(
            processed_count=len(results),
            results=results
        )
        
    except Exception as e:
        logger.error(f"Batch scoring error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/applications/{application_id}/score")
async def get_application_score(
    application_id: int,
    mock: bool = Query(False, description="Use mock data for testing")
):
    """Получить скоринговый результат по ID заявки"""
    try:
        # В реальной системе здесь был бы запрос к БД
        if mock:
            # Mock данные для демонстрации
            return {
                "application_id": application_id,
                "score": 750,
                "decision": "APPROVED",
                "risk_level": "LOW",
                "processed_at": pd.Timestamp.now().isoformat()
            }
        else:
            raise HTTPException(status_code=404, detail="Application not found")
            
    except Exception as e:
        logger.error(f"Error getting application score: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model/info", response_model=ModelInfo)
async def get_model_info():
    """Информация о загруженной модели"""
    if scoring_service.model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return scoring_service.get_model_info()

@router.post("/model/retrain")
async def retrain_model(background_tasks: BackgroundTasks):
    """Переобучение модели в фоновом режиме"""
    try:
        background_tasks.add_task(training_service.retrain_model)
        
        return {
            "status": "retraining_started",
            "message": "Model retraining started in background",
            "timestamp": pd.Timestamp.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error starting model retraining: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics")
async def get_metrics():
    """Метрики производительности системы"""
    try:
        metrics = scoring_service.get_performance_metrics()
        return {
            "timestamp": pd.Timestamp.now().isoformat(),
            "metrics": metrics
        }
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def validate_inn(inn: str) -> bool:
    """Валидация ИНН"""
    if len(inn) not in [10, 12]:
        return False
    
    if not inn.isdigit():
        return False
    
    # Простая проверка контрольной суммы для 10-значного ИНН
    if len(inn) == 10:
        coefficients = [2, 4, 10, 3, 5, 9, 4, 6, 8]
        check_sum = sum(int(inn[i]) * coefficients[i] for i in range(9)) % 11 % 10
        return check_sum == int(inn[9])
    
    return True