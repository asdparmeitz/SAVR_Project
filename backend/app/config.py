from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Blockchain
    etherscan_api_key: str = ""
    alchemy_api_key: str = ""
    moralis_api_key: str = ""

    # AI
    anthropic_api_key: str = ""

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "savrpassword123"

    # App
    environment: str = "development"
    log_level: str = "INFO"


settings = Settings()
