from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from loguru import logger
import pandas as pd
from typing import List
import os
from datetime import datetime

from .api.schemas import ScoringRequest, ScoringResponse, BatchScoringRequest, HealthCheck
from .services.scoring_service import ScoringService

# Настройка логгера
logger.add("logs/bizscore.log", rotation="10 MB", level="INFO")

app = FastAPI(
    title="BizScore Pro ML",
    description="ML сервис для скоринга бизнесов",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Глобальный сервис скоринга
scoring_service = ScoringService()

@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске"""
    logger.info("🚀 Starting BizScore Pro ML Service...")
    try:
        scoring_service.load_model()
        logger.info("✅ Model loaded successfully")
    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")

@app.get("/", response_model=HealthCheck)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "service": "BizScore Pro ML",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    model_loaded = scoring_service.model is not None and scoring_service.model.is_trained
    return {
        "status": "healthy" if model_loaded else "degraded",
        "model_loaded": model_loaded,
        "service": "BizScore Pro ML",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/score", response_model=ScoringResponse)
async def score_application(request: ScoringRequest):
    """
    Скоринг бизнес-заявки
    
    - **companyName**: Название компании
    - **inn**: ИНН (10 или 12 цифр)
    - **businessType**: Тип бизнеса (LLC, INDIVIDUAL_ENTREPRENEUR, JSC)
    - **yearsInBusiness**: Лет в бизнесе
    - **annualRevenue**: Годовая выручка
    - **requestedAmount**: Запрашиваемая сумма
    - **employeeCount**: Количество сотрудников
    - **hasExistingLoans**: Есть существующие кредиты
    - **existingLoanAmount**: Сумма существующих кредитов
    """
    try:
        logger.info(f"Scoring application for: {request.companyName}")
        
        # Проверяем загружена ли модель
        if scoring_service.model is None:
            raise HTTPException(status_code=503, detail="Model not loaded. Please wait for startup or check logs.")
        
        # Преобразуем в DataFrame для модели
        application_data = pd.DataFrame([request.dict()])
        
        # Получаем предсказание
        result = scoring_service.predict(application_data)
        
        logger.info(f"Scoring completed - Score: {result.score}, Decision: {result.decision}")
        
        return result
        
    except Exception as e:
        logger.error(f"Scoring error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/score/batch")
async def score_batch_applications(request: BatchScoringRequest):
    """Пакетный скоринг нескольких заявок"""
    try:
        if scoring_service.model is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
            
        applications_data = pd.DataFrame([app.dict() for app in request.applications])
        results = scoring_service.batch_predict(applications_data)
        
        return {
            "processed_count": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Batch scoring error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/model/info")
async def get_model_info():
    """Информация о загруженной модели"""
    if scoring_service.model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return scoring_service.get_model_info()

@app.post("/api/v1/model/retrain")
async def retrain_model():
    """Переобучение модели"""
    try:
        from .services.training_service import TrainingService
        training_service = TrainingService()
        result = training_service.retrain_model()
        return result
    except Exception as e:
        logger.error(f"Retraining error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # Создаем необходимые директории
    os.makedirs("logs", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )