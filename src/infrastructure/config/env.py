from decouple import config

DATABASE_STRING = config(
    "DATABASE_STRING", cast=str, default="sqlite+pysqlite:///./test.db"
)
