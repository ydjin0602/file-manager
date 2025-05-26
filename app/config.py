import os

from typing import Any

from dotenv import find_dotenv
from dotenv import load_dotenv
from pydantic import AmqpDsn
from pydantic import BaseModel
from pydantic import Field
from pydantic import model_validator
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict
from sqlalchemy import URL

from app.api.utils.enums.env_enum import EnvEnum
from app.api.utils.enums.log_level_enum import LogLevelEnum


class CommonSettings(BaseModel):
    main_process: bool = True
    environment: EnvEnum
    human_readable_logs: bool = False
    log_level: LogLevelEnum = LogLevelEnum.INFO
    disabled_log_endpoint: list[str] = [
        '/health',
        '/liveness',
        '/metrics',
        '/openapi.json',
        '/docs',
    ]
    logger_body_content_max_size: int = 2500

    backend_cors_origins: list[str] = []
    project_name: str = 'ruds'
    project_path: str = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

    prometheus_enabled: bool = True
    struct_log: bool = True

    pagination_limit: int = 20
    delete_temp_files_limit: int = 1000


class SwaggerSettings(BaseModel):
    openapi_uri: str = '/openapi.json'


class PostgresSettings(BaseModel):
    host: str = 'localhost'
    port: int = 5432
    user: str | None = 'postgres'
    password: str | None = 'example'
    db: str | None = 'ruds'
    database_uri: Any | None
    pool_size: int = 10  # Размер пула соединений алхимии
    overflow_pool_size: int = 20  # Размер очереди соединений

    @model_validator(mode='before')
    @classmethod
    def database_uri_validator(cls, data: dict) -> Any:
        """Собираем PG-URI."""

        sqlalchemy_db_uri = URL.create(
            drivername='postgresql+asyncpg',
            username=data.get('user'),
            password=data.get('password'),
            host=data.get('host'),
            port=int(data.get('port', 5432)),
            database=data.get('db', ''),
        )

        data.update(
            {'database_uri': sqlalchemy_db_uri},
        )

        return data


class S3Settings(BaseModel):
    host: str = 'localhost'
    host_alias: str = 'localhost'
    access_key_id: str = 'heheboi'
    secret_access_key: str = 'heheboi'
    region_name: str = 'ru-1'
    signature_version: str = 's3v4'
    verify: bool = True
    secure: bool = True

    bucket_name: str = 'heheboi'

    max_file_size: int = 2**31  # 2GB in bytes
    url_ttl: int = 3600  # 1 hour
    chunk_size: int = Field(default=1000, ge=1, le=1000)

    @property
    def url(self) -> str:
        """Получение ссылки сервиса."""
        return f'https://{self.host}'

    @property
    def file_url_template(self) -> str:
        """Шаблон ссылки на файл."""
        return ''.join([f'https://{self.host_alias}/', '{file_id}'])


class RabbitMQSettings(BaseModel):
    host: str = 'localhost'
    port: int = 5672
    username: str | None = None
    password: str | None = None

    queue: str = 'ruds-files'

    @property
    def url(self) -> str:
        """Формируем URL для подключения к RabbitMQ."""
        return str(
            AmqpDsn.build(
                scheme='amqp',
                username=self.username,
                password=self.password,
                host=self.host,
                port=self.port,
            )
        )


class AuthSettings(BaseModel):
    api_key: str


class CRONSettings(BaseModel):
    delete_pipeline_cron: str = '0 0 * * *'


class Settings(BaseSettings):
    def __init__(self, **values: Any) -> None:
        load_dotenv(find_dotenv())
        super().__init__(**values)

    model_config = SettingsConfigDict(
        env_nested_delimiter='__',
        env_file='.env',
        env_file_encoding='UTF-8',
        arbitrary_types_allowed=True,
    )

    common: CommonSettings
    swagger: SwaggerSettings = SwaggerSettings()
    auth: AuthSettings
    postgres: PostgresSettings = PostgresSettings()
    rabbitmq: RabbitMQSettings = RabbitMQSettings()
    s3: S3Settings = S3Settings()

    cron: CRONSettings = CRONSettings()


config = Settings()
