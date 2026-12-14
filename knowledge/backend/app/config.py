from pydantic import SecretStr
from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str
    knowledge_storage_bucket: str = "knowledge-source-files"
    max_upload_mb: int = 50
    cors_origins: str = "http://localhost:8000"
    grafana_url: str = ""
    grafana_service_account_token: SecretStr = SecretStr("")
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
