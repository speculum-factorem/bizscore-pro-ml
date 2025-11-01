#!/usr/bin/env python3
"""
Скрипт для обучения модели BizScore Pro ML
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.models.scoring_model import BusinessScoringModel
from src.services.scoring_service import ScoringService
import pandas as pd
import numpy as np

def main():
    print("🎯 Training BizScore Pro ML Model...")
    
    # Создаем сервис и обучаем модель
    service = ScoringService()
    service.load_model()
    
    print("✅ Model training completed!")
    print(f"📊 Model info: {service.get_model_info()}")

if __name__ == "__main__":
    main()