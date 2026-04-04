from decimal import Decimal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "postgresql://user:password@localhost:5432/parking_lot"

    # Hourly rates per vehicle type (currency units)
    RATE_MOTORCYCLE: Decimal = Decimal("20.00")
    RATE_CAR: Decimal = Decimal("50.00")
    RATE_BUS: Decimal = Decimal("100.00")

    # Minimum billable hours
    MIN_HOURS: int = 1


settings = Settings()
