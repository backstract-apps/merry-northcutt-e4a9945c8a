from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Categories(BaseModel):
    user_id: int
    name: str
    color_hex: str
    created_at_dt: Optional[str]=None


class ReadCategories(BaseModel):
    user_id: int
    name: str
    color_hex: str
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class DailyAnalyticsSnapshots(BaseModel):
    user_id: int
    snapshot_date: str
    tasks_completed: int
    tasks_created: int
    tasks_overdue: int
    completion_rate: Optional[float]=None
    streak_day_count: int
    created_at_dt: Optional[str]=None


class ReadDailyAnalyticsSnapshots(BaseModel):
    user_id: int
    snapshot_date: str
    tasks_completed: int
    tasks_created: int
    tasks_overdue: int
    completion_rate: Optional[float]=None
    streak_day_count: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class TaskReminders(BaseModel):
    task_id: int
    user_id: int
    remind_at_dt: str
    snoozed_until_dt: Optional[str]=None
    is_sent: int
    created_at_dt: Optional[str]=None


class ReadTaskReminders(BaseModel):
    task_id: int
    user_id: int
    remind_at_dt: str
    snoozed_until_dt: Optional[str]=None
    is_sent: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    status: str
    priority: str
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None


class ReadTasks(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    status: str
    priority: str
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: int
    theme: str
    default_view: str
    notifications_enabled: int
    browser_notifications_enabled: int
    display_name: Optional[str]=None
    updated_at_dt: Optional[str]=None


class ReadUserPreferences(BaseModel):
    user_id: int
    theme: str
    default_view: str
    notifications_enabled: int
    browser_notifications_enabled: int
    display_name: Optional[str]=None
    updated_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[str]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color_hex: str = Field(..., max_length=7)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color_hex: str = Field(..., max_length=7)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=20)
    default_view: str = Field(..., max_length=30)
    notifications_enabled: Union[int, float] = Field(...)
    browser_notifications_enabled: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    theme: str = Field(..., max_length=20)
    default_view: str = Field(..., max_length=30)
    notifications_enabled: Union[int, float] = Field(...)
    browser_notifications_enabled: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyAnalyticsSnapshots(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    tasks_completed: Union[int, float] = Field(...)
    tasks_created: Union[int, float] = Field(...)
    tasks_overdue: Union[int, float] = Field(...)
    completion_rate: Optional[Any]=None
    streak_day_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyAnalyticsSnapshotsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    tasks_completed: Union[int, float] = Field(...)
    tasks_created: Union[int, float] = Field(...)
    tasks_overdue: Union[int, float] = Field(...)
    completion_rate: Optional[Any]=None
    streak_day_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTaskReminders(BaseModel):
    id: Union[int, float] = Field(...)
    task_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    remind_at_dt: str = Field(..., max_length=100)
    snoozed_until_dt: Optional[str]=None
    is_sent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTaskRemindersId(BaseModel):
    id: Union[int, float] = Field(...)
    task_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    remind_at_dt: str = Field(..., max_length=100)
    snoozed_until_dt: Optional[str]=None
    is_sent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=20)
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=20)
    due_date_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTaskRemindersIdQueryParams(BaseModel):
    """Query parameter validation for get_task_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTaskRemindersIdQueryParams(BaseModel):
    """Query parameter validation for delete_task_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
