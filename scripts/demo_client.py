"""
Демо-клиент для тестирования BizScore Pro ML API
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Тест health check"""
    print("🩺 Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_single_scoring():
    """Тест скоринга одной заявки"""
    print("🎯 Testing single application scoring...")
    
    test_data = {
        "companyName": "ООО 'ТехноПрогресс'",
        "inn": "1234567890",
        "businessType": "LLC",
        "yearsInBusiness": 4,
        "annualRevenue": 7500000.00,
        "requestedAmount": 1500000.00,
        "employeeCount": 15,
        "hasExistingLoans": True,
        "existingLoanAmount": 500000.00
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/score", json=test_data)
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Scoring successful!")
        print(f"🏢 Company: {test_data['companyName']}")
        print(f"🎯 Score: {result['score']}")
        print(f"⚠️  Risk Level: {result['risk_level']}")
        print(f"📋 Decision: {result['decision']}")
        print(f"💰 Approved Amount: {result['approved_amount']:,.2f} ₽")
        print(f"📈 Interest Rate: {result['interest_rate']}%")
        print(f"⏱️  Term: {result['term_months']} months")
        print(f"🔍 Factors: {result['factors']}")
        print(f"🎲 Default Probability: {result['probability_of_default']:.1%}")
        print(f"⚡ Processing Time: {result['processing_time_ms']}ms")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
    print()

def test_batch_scoring():
    """Тест пакетного скоринга"""
    print("📦 Testing batch scoring...")
    
    test_data = {
        "applications": [
            {
                "companyName": "ООО 'Стабильный Бизнес'",
                "inn": "1111111111",
                "businessType": "LLC",
                "yearsInBusiness": 8,
                "annualRevenue": 12000000.00,
                "requestedAmount": 2000000.00,
                "employeeCount": 25,
                "hasExistingLoans": False,
                "existingLoanAmount": 0.00
            },
            {
                "companyName": "ИП 'Молодой Стартап'",
                "inn": "222222222222",
                "businessType": "INDIVIDUAL_ENTREPRENEUR",
                "yearsInBusiness": 1,
                "annualRevenue": 1000000.00,
                "requestedAmount": 500000.00,
                "employeeCount": 3,
                "hasExistingLoans": True,
                "existingLoanAmount": 200000.00
            },
            {
                "companyName": "АО 'Крупная Корпорация'",
                "inn": "333333333333",
                "businessType": "JSC",
                "yearsInBusiness": 15,
                "annualRevenue": 50000000.00,
                "requestedAmount": 5000000.00,
                "employeeCount": 100,
                "hasExistingLoans": True,
                "existingLoanAmount": 10000000.00
            }
        ]
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/score/batch", json=test_data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Batch scoring successful! Processed {result['processed_count']} applications")
        
        for i, app_result in enumerate(result['results']):
            print(f"\n📄 Application {i+1}:")
            print(f"  🎯 Score: {app_result['score']}")
            print(f"  ⚠️  Risk: {app_result['risk_level']}")
            print(f"  📋 Decision: {app_result['decision']}")
            print(f"  💰 Amount: {app_result['approved_amount']:,.2f} ₽")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
    print()

def test_model_info():
    """Тест информации о модели"""
    print("🤖 Testing model info...")
    
    response = requests.get(f"{BASE_URL}/api/v1/model/info")
    
    if response.status_code == 200:
        info = response.json()
        print("✅ Model info retrieved:")
        print(f"  Version: {info['version']}")
        print(f"  Ready: {info['is_ready']}")
        print(f"  Features: {info['feature_count']}")
        print(f"  Type: {info['model_type']}")
        print(f"  Trained: {info['training_date']}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
    print()

def run_demo_scenarios():
    """Запуск демо-сценариев"""
    print("🚀 BizScore Pro ML Demo Client")
    print("=" * 50)
    
    # Ждем немного чтобы сервис успел запуститься
    print("⏳ Waiting for service to start...")
    time.sleep(2)
    
    # Запускаем тесты
    test_health()
    test_model_info()
    test_single_scoring() 
    test_batch_scoring()
    
    print("🎉 Demo completed!")

if __name__ == "__main__":
    run_demo_scenarios()