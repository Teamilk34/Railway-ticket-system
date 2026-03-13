from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库配置（Windows 本地身份验证）
    DB_SERVER: str = "localhost"
    DB_NAME: str = "RailwayTicket"
    DB_DRIVER: str = "ODBC Driver 17 for SQL Server"

    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # 应用配置
    APP_NAME: str = "高铁购票系统"
    DEBUG: bool = True
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000"]

    @property
    def DATABASE_URL(self) -> str:
        driver = self.DB_DRIVER.replace(" ", "+")
        return (
            f"mssql+pyodbc://@{self.DB_SERVER}/{self.DB_NAME}"
            f"?driver={driver}&Trusted_Connection=yes"
        )

    class Config:
        env_file = ".env"


settings = Settings()
