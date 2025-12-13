"""
项目核心配置文件，包含数据库、JWT、CORS、邮件等全局配置，支持从.env文件加载环境变量
backend/app/core/config.py
# 第80轮更新（2025/12/12）：新增全局时区配置，解决updated_at字段时区差8小时问题
#  - 导入ZoneInfo模块，新增DEFAULT_TIMEZONE配置字段（默认Asia/Shanghai）
#  - 导出全局DEFAULT_TZ对象，供Service层统一使用，避免重复定义时区
# 第81轮更新（2025/12/12）：新增日志落文件开关配置，适配日志灵活输出需求
#  - 新增LOG_TO_FILE_FLAG字段，支持从.env加载，开发环境默认True，生产环境默认False
#  - 字段添加env参数，确保.env配置可覆盖默认值，最小化修改原有配置逻辑
"""
import secrets
import warnings
from typing import Annotated, Any, Literal
from pydantic_settings import BaseSettings
from pydantic import Field

from pydantic import (
    AnyUrl,
    BeforeValidator,
    EmailStr,
    HttpUrl,
    PostgresDsn,
    computed_field,
    model_validator,
)
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing_extensions import Self
# 新增SQLAlchemy日志配置（优化：避免重复初始化日志）
import logging
from logging import Logger
# 第80轮新增：导入时区处理模块，用于全局时区配置
from zoneinfo import ZoneInfo

def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    # 密码加密
    BCRYPT_ROUNDS: int = 12
    # 60 minutes * 24 hours * 8 days = 8 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    FRONTEND_HOST: str = "http://localhost:5173"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"

    # 第81轮新增：日志落文件开关，支持从.env配置覆盖，默认逻辑：local=True，其他环境=False
    LOG_TO_FILE_FLAG: bool = Field(
        default_factory=lambda: Settings().ENVIRONMENT == "local",  # 根据环境动态设置默认值
        env="LOG_TO_FILE_FLAG",  # 支持.env文件配置覆盖
        description="日志落文件开关（True：控制台+文件输出；False：仅控制台输出），开发环境默认True，生产/测试环境默认False"
    )

    BACKEND_CORS_ORIGINS: Annotated[
        list[AnyUrl] | str, BeforeValidator(parse_cors)
    ] = []

    @computed_field  # type: ignore[prop-decorator]
    @property
    def all_cors_origins(self) -> list[str]:
        return [str(origin).rstrip("/") for origin in self.BACKEND_CORS_ORIGINS] + [
            self.FRONTEND_HOST
        ]

    PROJECT_NAME: str
    SENTRY_DSN: HttpUrl | None = None
    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""

    # 数据库连接池配置
    DB_POOL_SIZE: int = Field(20, description="数据库连接池大小")
    DB_MAX_OVERFLOW: int = Field(100, description="最大溢出连接数")
    DB_POOL_RECYCLE: int = Field(3600, description="连接回收时间(秒)")
    DB_POOL_PRE_PING: bool = Field(True, description="连接有效性检查")

    # 第62轮调整：简化为字节单位配置（默认2*1024*1024=2MB），移除MB单位字段，减少应用层转换复杂度
    # 第64轮注释：该配置对应的大小校验，已调整至「文件内容为空校验」之后执行，确保先排除空内容场景
    # 第71轮修复：新增env参数，确保.env配置能覆盖默认值（最小化修改）
    DOC_UPLOAD_MAX_SIZE_BYTE: int = Field(
        2 * 1024 * 1024,
        env="DOC_UPLOAD_MAX_SIZE_BYTE",  # 仅新增这一行
        description="文档上传最大大小限制（字节）"
    )

    # 第80轮新增：全局时区配置，默认北京时间（Asia/Shanghai），支持从.env覆盖
    DEFAULT_TIMEZONE: str = Field(
        "Asia/Shanghai",
        env="DEFAULT_TIMEZONE",
        description="项目全局默认时区（如Asia/Shanghai、UTC等）"
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return MultiHostUrl.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_PORT: int = 587
    SMTP_HOST: str | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAILS_FROM_EMAIL: EmailStr | None = None
    EMAILS_FROM_NAME: EmailStr | None = None

    @model_validator(mode="after")
    def _set_default_emails_from(self) -> Self:
        if not self.EMAILS_FROM_NAME:
            self.EMAILS_FROM_NAME = self.PROJECT_NAME
        return self

    EMAIL_RESET_TOKEN_EXPIRE_HOURS: int = 48

    @computed_field  # type: ignore[prop-decorator]
    @property
    def emails_enabled(self) -> bool:
        return bool(self.SMTP_HOST and self.EMAILS_FROM_EMAIL)

    EMAIL_TEST_USER: EmailStr = "test@example.com"
    FIRST_SUPERUSER: EmailStr
    FIRST_SUPERUSER_PASSWORD: str

    def _check_default_secret(self, var_name: str, value: str | None) -> None:
        if value == "changethis":
            message = (
                f'The value of {var_name} is "changethis", '
                "for security, please change it, at least for deployments."
            )
            if self.ENVIRONMENT == "local":
                warnings.warn(message, stacklevel=1)
            else:
                raise ValueError(message)

    @model_validator(mode="after")
    def _enforce_non_default_secrets(self) -> Self:
        self._check_default_secret("SECRET_KEY", self.SECRET_KEY)
        self._check_default_secret("POSTGRES_PASSWORD", self.POSTGRES_PASSWORD)
        self._check_default_secret(
            "FIRST_SUPERUSER_PASSWORD", self.FIRST_SUPERUSER_PASSWORD
        )

        return self


# 全局settings对象，调用语法与main.py完全对齐（如settings.PROJECT_NAME/settings.DOC_UPLOAD_MAX_SIZE_BYTE）
settings = Settings()  # type: ignore

# 第80轮新增：导出全局时区对象，供Service层统一使用，避免重复定义ZoneInfo
DEFAULT_TZ = ZoneInfo(settings.DEFAULT_TIMEZONE)

# 优化：SQLAlchemy日志配置（避免与main.py的日志配置冲突）
def init_sqlalchemy_logger() -> Logger:
    """初始化SQLAlchemy日志（复用全局环境配置）"""
    logger = logging.getLogger('sqlalchemy.engine')
    # 根据环境设置日志级别（本地DEBUG，生产INFO）
    log_level = logging.DEBUG if settings.ENVIRONMENT == "local" else logging.INFO
    logger.setLevel(log_level)
    # 避免重复添加处理器
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S %z"  # 包含时区
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger

# 初始化SQLAlchemy日志（仅执行一次）
sqlalchemy_logger = init_sqlalchemy_logger()

# 第81轮溯源：新增LOG_TO_FILE_FLAG配置字段，支持.env覆盖，适配日志灵活输出需求，无其他配置修改
# 第80轮溯源：新增全局时区配置（DEFAULT_TIMEZONE字段+DEFAULT_TZ对象），解决updated_at时区差8小时问题，无其他配置修改
# 第64轮溯源：create_manual_doc方法新增「文件内容为空校验」并放至最前端，大小校验顺序后移，无配置字段修改，保留所有原有溯源
# 第63轮溯源：文件大小校验逻辑已移至create_manual_doc方法最前端，优先级最高，无配置字段修改，保留所有原有溯源
# 第62轮溯源：替换配置字段为DOC_UPLOAD_MAX_SIZE_BYTE（字节单位），移除MB转字节的转换逻辑，减少应用层代码复杂度，保留所有原有溯源
# 第61轮溯源：补充配置字段的语法对齐注释，验证全局settings对象调用规范，保留所有原有溯源
# 第60轮溯源：新增DOC_UPLOAD_MAX_SIZE_MB配置字段，从.env加载，未篡改原有配置逻辑