from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Настройки приложения"""
    
    app_name: str = "BizScore Pro ML"
    environment: str = "development"
    model_path: str = "models/bizscore_model.pkl"
    
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()