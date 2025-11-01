import pandas as pd
import numpy as np
import time
import os
from typing import List, Dict, Any
from datetime import datetime

class BusinessScoringModel:
    """Упрощенная ML модель для скоринга"""
    
    def __init__(self):
        self.is_trained = True
        self.feature_names = ['yearsInBusiness', 'annualRevenue', 'employeeCount', 'hasExistingLoans', 'existingLoanAmount', 'requestedAmount']
    
    def predict_score(self, df):
        """Упрощенный предсказатель на основе бизнес-логики"""
        application = df.iloc[0]
        
        # Базовая логика скоринга
        base_score = 500  # База
        
        # Бонусы
        if application['yearsInBusiness'] > 5:
            base_score += 100
        elif application['yearsInBusiness'] > 2:
            base_score += 50
            
        if application['annualRevenue'] > 10000000:
            base_score += 100
        elif application['annualRevenue'] > 5000000:
            base_score += 50
            
        if application['employeeCount'] > 20:
            base_score += 50
        elif application['employeeCount'] > 10:
            base_score += 25
            
        if not application['hasExistingLoans']:
            base_score += 80
            
        # Штрафы
        debt_ratio = application['existingLoanAmount'] / application['annualRevenue'] if application['annualRevenue'] > 0 else 0
        if debt_ratio > 0.5:
            base_score -= 100
        elif debt_ratio > 0.3:
            base_score -= 50
            
        loan_ratio = application['requestedAmount'] / application['annualRevenue'] if application['annualRevenue'] > 0 else 1
        if loan_ratio > 1:
            base_score -= 80
        elif loan_ratio > 0.8:
            base_score -= 40
            
        # Бонус за тип бизнеса
        if application.get('businessType') == 'JSC':
            base_score += 60
        elif application.get('businessType') == 'LLC':
            base_score += 30
            
        return np.array([max(300, min(900, base_score))])
    
    def calculate_risk_level(self, scores):
        risk_levels = []
        for score in scores:
            if score >= 750:
                risk_levels.append("VERY_LOW")
            elif score >= 650:
                risk_levels.append("LOW")
            elif score >= 550:
                risk_levels.append("MEDIUM")
            elif score >= 450:
                risk_levels.append("HIGH")
            else:
                risk_levels.append("VERY_HIGH")
        return risk_levels

class ScoringService:
    """Сервис для выполнения скоринга"""
    
    def __init__(self):
        self.model = None
        self.model_version = "2.0.0"
        
    def load_model(self):
        """Загрузка упрощенной модели"""
        print("🔄 Loading simplified scoring model...")
        self.model = BusinessScoringModel()
        print("✅ Model loaded successfully")
    
    def predict(self, application_data):
        """Предсказание для одной заявки"""
        start_time = time.time()
        
        try:
            # Предсказание
            scores = self.model.predict_score(application_data)
            risk_levels = self.model.calculate_risk_level(scores)
            
            # Принятие решения
            decision = self._make_decision(scores[0], application_data.iloc[0])
            
            # Расчет дополнительных параметров
            processing_time = int((time.time() - start_time) * 1000)
            
            # Создаем объект ответа
            class ScoringResponse:
                def __init__(self, **kwargs):
                    for key, value in kwargs.items():
                        setattr(self, key, value)
            
            return ScoringResponse(
                application_id=None,
                score=int(scores[0]),
                risk_level=risk_levels[0],
                decision=decision,
                approved_amount=self._calculate_approved_amount(scores[0], application_data.iloc[0]),
                interest_rate=self._calculate_interest_rate(scores[0]),
                term_months=self._calculate_term(scores[0]),
                factors=self._extract_factors(application_data.iloc[0], scores[0]),
                probability_of_default=self._calculate_default_probability(scores[0]),
                processing_time_ms=processing_time,
                model_version=self.model_version,
                timestamp=datetime.utcnow().isoformat()
            )
            
        except Exception as e:
            print(f"Prediction error: {e}")
            # Fallback ответ
            return self._create_fallback_response(application_data.iloc[0])
    
    def batch_predict(self, applications_data):
        """Пакетное предсказание"""
        return [self.predict(pd.DataFrame([row])) for _, row in applications_data.iterrows()]
    
    def _make_decision(self, score, application):
        """Принятие решения на основе скора"""
        if score >= 700:
            return "APPROVED"
        elif score >= 550:
            if application['yearsInBusiness'] < 2:
                return "MANUAL_REVIEW"
            elif application['existingLoanAmount'] > application['annualRevenue'] * 0.5:
                return "MANUAL_REVIEW"
            else:
                return "APPROVED"
        else:
            return "REJECTED"
    
    def _calculate_approved_amount(self, score, application):
        """Расчет одобренной суммы"""
        requested = application['requestedAmount']
        revenue = application['annualRevenue']
        
        if score >= 800:
            return min(requested * 1.2, revenue * 0.8)
        elif score >= 700:
            return min(requested, revenue * 0.6)
        elif score >= 600:
            return min(requested * 0.8, revenue * 0.4)
        elif score >= 550:
            return min(requested * 0.5, revenue * 0.3)
        else:
            return 0.0
    
    def _calculate_interest_rate(self, score):
        """Расчет процентной ставки"""
        if score >= 800:
            return 9.0
        elif score >= 700:
            return 10.5
        elif score >= 600:
            return 12.0
        elif score >= 550:
            return 14.0
        elif score >= 500:
            return 16.0
        else:
            return 20.0
    
    def _calculate_term(self, score):
        """Расчет срока кредита"""
        if score >= 750:
            return 60
        elif score >= 650:
            return 36
        elif score >= 550:
            return 24
        else:
            return 12
    
    def _extract_factors(self, application, score):
        """Извлечение факторов решения"""
        factors = []
        
        # Положительные факторы
        if application['yearsInBusiness'] >= 5:
            factors.append("established_business")
        elif application['yearsInBusiness'] >= 2:
            factors.append("growing_business")
            
        if application['annualRevenue'] > 10000000:
            factors.append("high_revenue")
        elif application['annualRevenue'] > 5000000:
            factors.append("solid_revenue")
            
        if application['employeeCount'] > 20:
            factors.append("large_team")
        elif application['employeeCount'] > 10:
            factors.append("stable_team")
            
        if not application['hasExistingLoans']:
            factors.append("debt_free")
        elif application['existingLoanAmount'] / application['annualRevenue'] < 0.3:
            factors.append("low_debt_burden")
            
        if application.get('businessType') == 'JSC':
            factors.append("corporation_stability")
        elif application.get('businessType') == 'LLC':
            factors.append("legal_structure")
        
        # Негативные факторы
        if application['yearsInBusiness'] < 1:
            factors.append("new_business_risk")
            
        if application['requestedAmount'] / application['annualRevenue'] > 1:
            factors.append("high_loan_request")
            
        if application['existingLoanAmount'] / application['annualRevenue'] > 0.7:
            factors.append("high_existing_debt")
        
        return "; ".join(factors) if factors else "standard_business_profile"
    
    def _calculate_default_probability(self, score):
        """Расчет вероятности дефолта"""
        return max(0.01, (1000 - score) / 1000 * 0.2)
    
    def _create_fallback_response(self, application):
        """Fallback ответ при ошибке"""
        class ScoringResponse:
            def __init__(self, **kwargs):
                for key, value in kwargs.items():
                    setattr(self, key, value)
        
        return ScoringResponse(
            score=500,
            risk_level="MEDIUM",
            decision="MANUAL_REVIEW",
            approved_amount=application['requestedAmount'] * 0.5,
            interest_rate=18.0,
            term_months=24,
            factors="fallback_decision",
            probability_of_default=0.1,
            processing_time_ms=0,
            model_version=self.model_version,
            timestamp=datetime.utcnow().isoformat()
        )
    
    def get_model_info(self):
        """Информация о модели"""
        return {
            "version": self.model_version,
            "is_ready": self.model is not None,
            "feature_count": len(self.model.feature_names) if self.model else 0,
            "model_type": "BusinessLogicModel",
            "training_date": "2024-01-15"
        }