from src.core.settings import Settings, StagingEnvironment, APIMetadata


def get_test_settings(api_metadata: APIMetadata):
    return Settings(
        # Environment
        environment=StagingEnvironment.testing,

        # Secret key
        secret_key="secret",

        # Server settings (Use default values)
        # host="localhost",
        # port=8000,

        # Database server settings (Use default values)
        # database_host="localhost",
        # database_port=5432,
        # database_username="postgres",
        # database_password=123456,

        # JWT Expiry (Use default values)
        # jwt_expiry=datetime.timedelta(days=15),

        # API metadata
        api_metadata=api_metadata
    )
