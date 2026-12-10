from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "UBIKAIS FPL API"
    host: str = "0.0.0.0"
    port: int = 8081

    ubikais_base_url: str = "https://ubikais.fois.go.kr:8030"
    ubikais_list_path: str = "/sysUbikais/biz/fpl/selectDep.fois"
    ubikais_view_path: str = "/sysUbikais/biz/fpl/selectViewFpl.fois"
    ubikais_referer: str = "https://ubikais.fois.go.kr:8030/sysUbikais/biz/fpl/dep"
    ubikais_timeout_seconds: float = 30.0
    ubikais_verify_ssl: bool = False
    ubikais_user_agent: str = (
        "Mozilla/5.0 (compatible; ubikais-fpl-api/0.1; +https://github.com/)"
    )


settings = Settings()