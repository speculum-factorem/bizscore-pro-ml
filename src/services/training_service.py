import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from loguru import logger
from typing import Dict, Any

from ..models.scoring_model import BusinessScoringModel

class TrainingService:
    """Сервис для обучения и переобучения моделей"""
    
    def __init__(self):
        self.model = None
        self.training_history = []
    
    def retrain_model(self):
        """Переобучение модели на новых данных"""
        try:
            logger.info("Starting model retraining...")
            
            # Создаем новую модель
            self.model = BusinessScoringModel()
            
            # Генерируем обновленные тренировочные данные
            training_data, target_scores = self._generate_training_data()
            
            # Обучаем модель
            self.model.train(training_data, target_scores)
            
            # Сохраняем модель
            model_path = f"models/bizscore_model_v{len(self.training_history) + 1}.pkl"
            self.model.save(model_path)
            
            # Обновляем текущую модель
            latest_model_path = "models/bizscore_model.pkl"
            self.model.save(latest_model_path)
            
            # Сохраняем историю обучения
            training_record = {
                "timestamp": datetime.now().isoformat(),
                "model_version": f"1.0.{len(self.training_history) + 1}",
                "training_samples": len(training_data),
                "model_path": model_path,
                "features_used": len(self.model.feature_names)
            }
            self.training_history.append(training_record)
            
            logger.info(f"Model retraining completed. Version: {training_record['model_version']}")
            
            return training_record
            
        except Exception as e:
            logger.error(f"Model retraining failed: {e}")
            raise
    
    def _generate_training_data(self, n_samples: int = 2000) -> tuple:
        """Генерация тренировочных данных"""
        np.random.seed(42)
        
        # Базовые данные
        data = {
            'companyName': [f'Company_{i}' for i in range(n_samples)],
            'inn': [f'{i:010d}' for i in range(n_samples)],
            'businessType': np.random.choice(['LLC', 'INDIVIDUAL_ENTREPRENEUR', 'JSC'], n_samples, p=[0.6, 0.3, 0.1]),
            'yearsInBusiness': np.random.randint(0, 25, n_samples),
            'annualRevenue': np.random.lognormal(14, 1.2, n_samples),  # Логнормальное распределение
            'requestedAmount': np.random.lognormal(12, 1.5, n_samples),
            'employeeCount': np.random.poisson(15, n_samples) + 1,
            'hasExistingLoans': np.random.choice([True, False], n_samples, p=[0.4, 0.6]),
            'existingLoanAmount': np.random.exponential(500000, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Генерация целевых переменных с более сложной логикой
        target_scores = self._calculate_target_scores(df)
        
        return df, target_scores
    
    def _calculate_target_scores(self, df: pd.DataFrame) -> np.ndarray:
        """Расчет целевых скоринговых баллов"""
        
        # Базовый скор
        base_score = (
            df['yearsInBusiness'] * 8 +  # +8 за каждый год
            np.log1p(df['annualRevenue']) * 6 +  # Логарифм выручки
            np.sqrt(df['employeeCount']) * 15 +  # Корень от количества сотрудников
            (df['businessType'] == 'LLC') * 30 +  # Бонус для ООО
            (df['businessType'] == 'JSC') * 50 +  # Бонус для АО
            (df['hasExistingLoans'] == False) * 80  # Бонус за отсутствие кредитов
        )
        
        # Штраф за высокую долговую нагрузку
        debt_ratio = df['existingLoanAmount'] / df['annualRevenue']
        debt_penalty = np.where(debt_ratio > 0.5, (debt_ratio - 0.5) * 100, 0)
        
        # Штраф за слишком большую запрашиваемую сумму
        loan_to_revenue = df['requestedAmount'] / df['annualRevenue']
        loan_penalty = np.where(loan_to_revenue > 1, (loan_to_revenue - 1) * 50, 0)
        
        # Итоговый скор
        final_score = base_score - debt_penalty - loan_penalty
        
        # Добавляем шум и нормализуем
        noise = np.random.normal(0, 30, len(df))
        final_score = np.clip(final_score + noise, 0, 1000)
        
        return final_score.astype(int)
    
    def get_training_history(self) -> list:
        """Получить историю обучения"""
        return self.training_history
    
    def evaluate_model(self, test_data: pd.DataFrame = None) -> Dict[str, Any]:
        """Оценка качества модели"""
        try:
            if test_data is None:
                test_data, test_target = self._generate_training_data(500)
            else:
                test_target = self._calculate_target_scores(test_data)
            
            predictions = self.model.predict_score(test_data)
            
            # Метрики качества
            mae = np.mean(np.abs(predictions - test_target))
            rmse = np.sqrt(np.mean((predictions - test_target) ** 2))
            r2 = 1 - np.sum((predictions - test_target) ** 2) / np.sum((test_target - np.mean(test_target)) ** 2)
            
            return {
                "mae": float(mae),
                "rmse": float(rmse), 
                "r2_score": float(r2),
                "samples": len(test_data),
                "evaluation_date": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Model evaluation failed: {e}")
            return {}