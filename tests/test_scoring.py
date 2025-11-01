import pytest
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.models.scoring_model import BusinessScoringModel
from src.services.scoring_service import ScoringService
from src.models.feature_engineering import FeatureEngineer

class TestScoringModel:
    
    @pytest.fixture
    def sample_application(self):
        return pd.DataFrame({
            'companyName': ['ООО "Тестовая Компания"'],
            'inn': ['1234567890'],
            'businessType': ['LLC'],
            'yearsInBusiness': [3],
            'annualRevenue': [5000000.00],
            'requestedAmount': [1000000.00],
            'employeeCount': [10],
            'hasExistingLoans': [False],
            'existingLoanAmount': [0.00]
        })
    
    @pytest.fixture
    def model(self):
        return BusinessScoringModel()
    
    def test_model_initialization(self, model):
        """Тест инициализации модели"""
        assert model.model is None
        assert not model.is_trained
        assert model.scaler is not None
    
    def test_feature_engineering(self, sample_application):
        """Тест инженерии признаков"""
        engineer = FeatureEngineer()
        features = engineer.create_all_features(sample_application)
        
        assert not features.empty
        assert 'revenue_per_employee' in features.columns
        assert 'loan_to_revenue_ratio' in features.columns
        assert 'business_age_log' in features.columns
        assert 'stability_score' in features.columns
    
    def test_feature_categories(self):
        """Тест категорий признаков"""
        engineer = FeatureEngineer()
        categories = engineer.get_feature_categories()
        
        assert 'financial' in categories
        assert 'stability' in categories
        assert 'industry' in categories
        assert 'interaction' in categories
        assert 'nonlinear' in categories
    
    def test_model_training(self, model):
        """Тест обучения модели"""
        # Генерируем тестовые данные
        np.random.seed(42)
        n_samples = 100
        
        data = {
            'companyName': [f'Company_{i}' for i in range(n_samples)],
            'inn': [f'{i:010d}' for i in range(n_samples)],
            'businessType': np.random.choice(['LLC', 'INDIVIDUAL_ENTREPRENEUR'], n_samples),
            'yearsInBusiness': np.random.randint(1, 10, n_samples),
            'annualRevenue': np.random.uniform(100000, 5000000, n_samples),
            'requestedAmount': np.random.uniform(50000, 1000000, n_samples),
            'employeeCount': np.random.randint(1, 50, n_samples),
            'hasExistingLoans': np.random.choice([True, False], n_samples),
            'existingLoanAmount': np.random.uniform(0, 500000, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Генерируем целевые переменные
        target = (
            df['yearsInBusiness'] * 10 +
            np.log1p(df['annualRevenue']) * 5 +
            (df['hasExistingLoans'] == False) * 50 +
            np.random.normal(0, 20, n_samples)
        )
        target = np.clip(target, 0, 1000)
        
        # Обучаем модель
        model.train(df, target)
        
        assert model.is_trained
        assert model.model is not None
        assert len(model.feature_names) > 0
    
    def test_model_prediction(self, model, sample_application):
        """Тест предсказания модели"""
        # Сначала обучаем модель
        np.random.seed(42)
        n_samples = 50
        
        data = {
            'companyName': [f'Company_{i}' for i in range(n_samples)],
            'inn': [f'{i:010d}' for i in range(n_samples)],
            'businessType': ['LLC'] * n_samples,
            'yearsInBusiness': np.random.randint(1, 5, n_samples),
            'annualRevenue': np.random.uniform(1000000, 5000000, n_samples),
            'requestedAmount': np.random.uniform(500000, 1000000, n_samples),
            'employeeCount': np.random.randint(5, 20, n_samples),
            'hasExistingLoans': [False] * n_samples,
            'existingLoanAmount': [0.0] * n_samples,
        }
        
        df = pd.DataFrame(data)
        target = np.random.randint(500, 800, n_samples)
        
        model.train(df, target)
        
        # Тестируем предсказание
        scores = model.predict_score(sample_application)
        risk_levels = model.calculate_risk_level(scores)
        
        assert len(scores) == 1
        assert 0 <= scores[0] <= 1000
        assert risk_levels[0] in ['VERY_LOW', 'LOW', 'MEDIUM', 'HIGH', 'VERY_HIGH']

class TestScoringService:
    
    @pytest.fixture
    def scoring_service(self):
        service = ScoringService()
        # Не загружаем модель для тестов, чтобы не создавать файлы
        service.model = None
        return service
    
    @pytest.fixture
    def sample_applications(self):
        return pd.DataFrame({
            'companyName': ['ООО "Компания 1"', 'ИП "Предприниматель"'],
            'inn': ['1111111111', '222222222222'],
            'businessType': ['LLC', 'INDIVIDUAL_ENTREPRENEUR'],
            'yearsInBusiness': [5, 1],
            'annualRevenue': [8000000.00, 1000000.00],
            'requestedAmount': [2000000.00, 500000.00],
            'employeeCount': [15, 2],
            'hasExistingLoans': [False, True],
            'existingLoanAmount': [0.00, 300000.00]
        })
    
    def test_decision_making(self, scoring_service):
        """Тест принятия решений"""
        # Тестируем различные сценарии
        test_cases = [
            (800, 5, 0.0, "APPROVED"),
            (700, 1, 0.0, "MANUAL_REVIEW"),
            (650, 3, 0.3, "APPROVED"),
            (500, 1, 0.6, "MANUAL_REVIEW"),
            (400, 2, 0.8, "REJECTED"),
        ]
        
        for score, years, debt_ratio, expected_decision in test_cases:
            application = pd.Series({
                'yearsInBusiness': years,
                'existingLoanAmount': 1000000 * debt_ratio,
                'annualRevenue': 1000000
            })
            
            decision = scoring_service._make_enhanced_decision(score, application)
            assert decision == expected_decision, f"Failed for score {score}, years {years}, debt {debt_ratio}"
    
    def test_interest_rate_calculation(self, scoring_service):
        """Тест расчета процентной ставки"""
        test_cases = [
            (850, 9.0),
            (780, 10.5),
            (680, 12.0),
            (580, 14.0),
            (520, 16.0),
            (450, 20.0),
        ]
        
        for score, expected_rate in test_cases:
            rate = scoring_service._calculate_interest_rate(score)
            assert rate == expected_rate, f"Failed for score {score}"
    
    def test_factors_extraction(self, scoring_service):
        """Тест извлечения факторов"""
        application = pd.Series({
            'yearsInBusiness': 8,
            'annualRevenue': 12000000.00,
            'employeeCount': 25,
            'hasExistingLoans': False,
            'existingLoanAmount': 0.0,
            'requestedAmount': 2000000.00
        })
        
        factors = scoring_service._extract_detailed_factors(application, 750)
        
        assert "established_business" in factors
        assert "high_revenue" in factors
        assert "large_team" in factors
        assert "debt_free" in factors
    
    def test_fallback_response(self, scoring_service):
        """Тест fallback ответа"""
        application = pd.Series({
            'requestedAmount': 1000000.00
        })
        
        response = scoring_service._create_fallback_response(application)
        
        assert response.score == 500
        assert response.decision == "MANUAL_REVIEW"
        assert response.approved_amount == 500000.00

if __name__ == "__main__":
    pytest.main([__file__, "-v"])