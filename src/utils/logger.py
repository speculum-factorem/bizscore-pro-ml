import logging
import sys
from loguru import logger
import json
from datetime import datetime

class InterceptHandler(logging.Handler):
    def emit(self, record):
        # Получаем соответствующий уровень Loguru, если он существует
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Находим вызывающий код, откуда пришло сообщение
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )

def setup_logging():
    """Настройка конфигурации логирования"""
    
    # Перехватываем стандартное логирование
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    
    # Удаляем обработчик по умолчанию
    logger.remove()
    
    # Добавляем консольный обработчик
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # Добавляем файловый обработчик
    logger.add(
        "logs/bizscore_{time:YYYY-MM-DD}.log",
        rotation="10 MB",
        retention="30 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        compression="zip"
    )
    
    # Добавляем обработчик для ошибок
    logger.add(
        "logs/errors_{time:YYYY-MM-DD}.log",
        rotation="10 MB",
        retention="30 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        compression="zip"
    )

class JSONLogger:
    """JSON формат логгер для структурированного логирования"""
    
    @staticmethod
    def log_prediction(application_id: int, score: int, decision: str, processing_time: float):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "service": "bizscore_ml",
            "event": "prediction",
            "application_id": application_id,
            "score": score,
            "decision": decision,
            "processing_time_ms": processing_time,
            "model_version": "1.0.0"
        }
        logger.info(json.dumps(log_entry))
    
    @staticmethod
    def log_error(error_type: str, message: str, context: dict = None):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "ERROR",
            "service": "bizscore_ml",
            "event": "error",
            "error_type": error_type,
            "message": message,
            "context": context or {}
        }
        logger.error(json.dumps(log_entry))