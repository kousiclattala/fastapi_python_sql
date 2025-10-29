from pydantic_settings import BaseSettings

class Settings(BaseSettings): # type: ignore
    DATABASE_URL: str
    ENVIRONMENT: str | None = 'prod'

    class Config:
        env_file = '.env'

settings = Settings() # type: ignore
    