from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    color_hex = Column(String)
    created_at_dt = Column(String, nullable=True)


class DailyAnalyticsSnapshots(Base):
    __tablename__ = "daily_analytics_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    snapshot_date = Column(String)
    tasks_completed = Column(Integer)
    tasks_created = Column(Integer)
    tasks_overdue = Column(Integer)
    completion_rate = Column(Float, nullable=True)
    streak_day_count = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class TaskReminders(Base):
    __tablename__ = "task_reminders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer)
    user_id = Column(Integer)
    remind_at_dt = Column(String)
    snoozed_until_dt = Column(String, nullable=True)
    is_sent = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class Tasks(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    category_id = Column(Integer, nullable=True)
    title = Column(String)
    description = Column(String, nullable=True)
    status = Column(String)
    priority = Column(String)
    due_date_dt = Column(String, nullable=True)
    completed_at_dt = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)
    updated_at_dt = Column(String, nullable=True)


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    theme = Column(String)
    default_view = Column(String)
    notifications_enabled = Column(Integer)
    browser_notifications_enabled = Column(Integer)
    display_name = Column(String, nullable=True)
    updated_at_dt = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(String, nullable=True)


