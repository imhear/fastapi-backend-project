"""
核心事件配置文件
backend/app/core/events.py
"""

import logging
from sqlalchemy import event
from sqlalchemy.pool import Pool

logger = logging.getLogger(__name__)

@event.listens_for(Pool, "checkout")
def handle_checkout(dbapi_connection, connection_record, connection_proxy):
    logger.debug(f"Connection checked out: {connection_record.connection}")

@event.listens_for(Pool, "checkin")
def handle_checkin(dbapi_connection, connection_record):
    logger.debug(f"Connection checked in: {connection_record.connection}")

@event.listens_for(Pool, "connect")
def handle_connect(dbapi_connection, connection_record):
    logger.debug(f"New connection created: {connection_record.connection}")