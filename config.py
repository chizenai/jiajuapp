import os

APP_NAME = "家居物品管理系统"
APP_VERSION = "1.0.0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "items.db")

DEFAULT_WINDOW_SIZE = (1000, 700)

IMAGE_MAX_SIZE = (400, 400)
