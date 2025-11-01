import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.main import app

client = TestClient(app)

def test_health_check():
    """Тест health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "BizScore Pro ML"

def test_scoring_endpoint():
    """Тест endpoint скоринга"""
    test_data = {
        "companyName": "ООО 'Тестовая Компания'",
        "inn": "1234567890",
        "businessType": "LLC",
        "yearsInBusiness": 3,
        "annualRevenue": 5000000.00,
        "requestedAmount": 1000000.00,
        "employeeCount": 10,
        "hasExistingLoans": False,
        "existingLoanAmount": 0.00
    }
    
    response = client.post("/api/v1/score", json=test_data)
    
    # Может быть 200 или 503 если модель еще не загружена
    assert response.status_code in [200, 503]
    
    if response.status_code == 200:
        data = response.json()
        assert "score" in data
        assert "decision" in data
        assert 0 <= data["score"] <= 1000
        assert data["decision"] in ["APPROVED", "MANUAL_REVIEW", "REJECTED"]

def test_model_info():
    """Тест информации о модели"""
    response = client.get("/api/v1/model/info")
    assert response.status_code in [200, 503]

def test_batch_scoring():
    """Тест пакетного скоринга"""
    test_data = {
        "applications": [
            {
                "companyName": "ООО 'Компания 1'",
                "inn": "1111111111", 
                "businessType": "LLC",
                "yearsInBusiness": 5,
                "annualRevenue": 8000000.00,
                "requestedAmount": 2000000.00,
                "employeeCount": 15,
                "hasExistingLoans": False,
                "existingLoanAmount": 0.00
            },
            {
                "companyName": "ИП 'Предприниматель'",
                "inn": "222222222222",
                "businessType": "INDIVIDUAL_ENTREPRENEUR", 
                "yearsInBusiness": 1,
                "annualRevenue": 1000000.00,
                "requestedAmount": 500000.00,
                "employeeCount": 2,
                "hasExistingLoans": False,
                "existingLoanAmount": 0.00
            }
        ]
    }
    
    response = client.post("/api/v1/score/batch", json=test_data)
    assert response.status_code in [200, 503]