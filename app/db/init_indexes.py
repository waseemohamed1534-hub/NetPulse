from app.config import get_settings
from app.db.collections import ensure_indexes
from app.db.mongo import create_client, get_db


def main() -> None:
    settings = get_settings()
    client = create_client(settings)
    try:
        db = get_db(client, settings)
        ensure_indexes(db, settings)
        print("Collections:", db.list_collection_names())
        print("Device indexes:", db[settings.devices_collection].index_information())
        print("Alert indexes:", db[settings.alerts_collection].index_information())
    finally:
        client.close()


if __name__ == "__main__":
    main()
