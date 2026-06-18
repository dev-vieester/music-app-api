from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Setting(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )
    username: str = Field(validation_alias="DB_USERNAME")
    host: str = Field(validation_alias="DB_HOST")
    password: str = Field(validation_alias="DB_PASSWORD")
    port: int = Field(validation_alias="DB_PORT")
    database: str = Field(validation_alias="DB_DATABASE")
    drivername: str = Field(validation_alias="DB_DRIVERNAME")
    access_token_expire_minutes: int = 3000
    secret_value: str = Field(validation_alias="SECRET_KEY")
    algorithm: str = "HS256"
    db_time_out: int = 10
    cloud_name:  str = Field(validation_alias="CLOUD_NAME")
    api_key : str  = Field(validation_alias="API_KEY")
    api_secret : str = Field(validation_alias="API_SECRET")
    secure: bool = True



settings = Setting() #type: ignore[call-arg]
