from datetime import datetime, date
from sqlalchemy import inspect


def orm_to_dict(obj, json_safe: bool = False) -> dict:
    d = {c.key: getattr(obj, c.key) for c in inspect(obj).mapper.column_attrs}
    if json_safe:
        for k, v in d.items():
            if isinstance(v, (datetime, date)):
                d[k] = v.isoformat()
    return d
