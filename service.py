from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "name": name,
        "user_id": user_id,
        "color_hex": color_hex,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "color_hex": color_hex,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    default_view: str = raw_data.default_view
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    browser_notifications_enabled: Union[int, float] = (
        raw_data.browser_notifications_enabled
    )
    display_name: str = raw_data.display_name
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "id": id,
        "theme": theme,
        "user_id": user_id,
        "default_view": default_view,
        "display_name": display_name,
        "updated_at_dt": updated_at_dt,
        "notifications_enabled": notifications_enabled,
        "browser_notifications_enabled": browser_notifications_enabled,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    default_view: str = raw_data.default_view
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    browser_notifications_enabled: Union[int, float] = (
        raw_data.browser_notifications_enabled
    )
    display_name: str = raw_data.display_name
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "default_view": default_view,
            "display_name": display_name,
            "updated_at_dt": updated_at_dt,
            "notifications_enabled": notifications_enabled,
            "browser_notifications_enabled": browser_notifications_enabled,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def get_daily_analytics_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyAnalyticsSnapshots)

    daily_analytics_snapshots_all = query.all()
    daily_analytics_snapshots_all = (
        [new_data.to_dict() for new_data in daily_analytics_snapshots_all]
        if daily_analytics_snapshots_all
        else daily_analytics_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_analytics_snapshots_all": daily_analytics_snapshots_all},
    }
    return res


async def get_daily_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyAnalyticsSnapshots)
    query = query.filter(and_(models.DailyAnalyticsSnapshots.id == id))

    daily_analytics_snapshots_one = query.first()

    daily_analytics_snapshots_one = (
        (
            daily_analytics_snapshots_one.to_dict()
            if hasattr(daily_analytics_snapshots_one, "to_dict")
            else vars(daily_analytics_snapshots_one)
        )
        if daily_analytics_snapshots_one
        else daily_analytics_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_analytics_snapshots_one": daily_analytics_snapshots_one},
    }
    return res


async def post_daily_analytics_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyAnalyticsSnapshots,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    tasks_completed: Union[int, float] = raw_data.tasks_completed
    tasks_created: Union[int, float] = raw_data.tasks_created
    tasks_overdue: Union[int, float] = raw_data.tasks_overdue
    completion_rate: float = raw_data.completion_rate
    streak_day_count: Union[int, float] = raw_data.streak_day_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "tasks_created": tasks_created,
        "tasks_overdue": tasks_overdue,
        "completion_rate": completion_rate,
        "tasks_completed": tasks_completed,
        "streak_day_count": streak_day_count,
    }
    new_daily_analytics_snapshots = models.DailyAnalyticsSnapshots(**record_to_be_added)
    db.add(new_daily_analytics_snapshots)
    db.commit()
    db.refresh(new_daily_analytics_snapshots)
    daily_analytics_snapshots_inserted_record = new_daily_analytics_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_analytics_snapshots_inserted_record": daily_analytics_snapshots_inserted_record
        },
    }
    return res


async def put_daily_analytics_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyAnalyticsSnapshotsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    tasks_completed: Union[int, float] = raw_data.tasks_completed
    tasks_created: Union[int, float] = raw_data.tasks_created
    tasks_overdue: Union[int, float] = raw_data.tasks_overdue
    completion_rate: float = raw_data.completion_rate
    streak_day_count: Union[int, float] = raw_data.streak_day_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyAnalyticsSnapshots)
    query = query.filter(and_(models.DailyAnalyticsSnapshots.id == id))
    daily_analytics_snapshots_edited_record = query.first()

    if daily_analytics_snapshots_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "tasks_created": tasks_created,
            "tasks_overdue": tasks_overdue,
            "completion_rate": completion_rate,
            "tasks_completed": tasks_completed,
            "streak_day_count": streak_day_count,
        }.items():
            setattr(daily_analytics_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(daily_analytics_snapshots_edited_record)

        daily_analytics_snapshots_edited_record = (
            daily_analytics_snapshots_edited_record.to_dict()
            if hasattr(daily_analytics_snapshots_edited_record, "to_dict")
            else vars(daily_analytics_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_analytics_snapshots_edited_record": daily_analytics_snapshots_edited_record
        },
    }
    return res


async def delete_daily_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyAnalyticsSnapshots)
    query = query.filter(and_(models.DailyAnalyticsSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_analytics_snapshots_deleted = record_to_delete.to_dict()
    else:
        daily_analytics_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_analytics_snapshots_deleted": daily_analytics_snapshots_deleted
        },
    }
    return res


async def get_task_reminders(
    request: Request,
    db: Session,
):

    query = db.query(models.TaskReminders)

    task_reminders_all = query.all()
    task_reminders_all = (
        [new_data.to_dict() for new_data in task_reminders_all]
        if task_reminders_all
        else task_reminders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_all": task_reminders_all},
    }
    return res


async def get_task_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))

    task_reminders_one = query.first()

    task_reminders_one = (
        (
            task_reminders_one.to_dict()
            if hasattr(task_reminders_one, "to_dict")
            else vars(task_reminders_one)
        )
        if task_reminders_one
        else task_reminders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_one": task_reminders_one},
    }
    return res


async def post_task_reminders(
    request: Request,
    db: Session,
    raw_data: schemas.PostTaskReminders,
):
    id: Union[int, float] = raw_data.id
    task_id: Union[int, float] = raw_data.task_id
    user_id: Union[int, float] = raw_data.user_id
    remind_at_dt: str = convert_to_datetime(raw_data.remind_at_dt)
    snoozed_until_dt: str = convert_to_datetime(raw_data.snoozed_until_dt)
    is_sent: Union[int, float] = raw_data.is_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "is_sent": is_sent,
        "task_id": task_id,
        "user_id": user_id,
        "remind_at_dt": remind_at_dt,
        "created_at_dt": created_at_dt,
        "snoozed_until_dt": snoozed_until_dt,
    }
    new_task_reminders = models.TaskReminders(**record_to_be_added)
    db.add(new_task_reminders)
    db.commit()
    db.refresh(new_task_reminders)
    task_reminders_inserted_record = new_task_reminders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_inserted_record": task_reminders_inserted_record},
    }
    return res


async def put_task_reminders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTaskRemindersId,
):
    id: Union[int, float] = raw_data.id
    task_id: Union[int, float] = raw_data.task_id
    user_id: Union[int, float] = raw_data.user_id
    remind_at_dt: str = convert_to_datetime(raw_data.remind_at_dt)
    snoozed_until_dt: str = convert_to_datetime(raw_data.snoozed_until_dt)
    is_sent: Union[int, float] = raw_data.is_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))
    task_reminders_edited_record = query.first()

    if task_reminders_edited_record:
        for key, value in {
            "id": id,
            "is_sent": is_sent,
            "task_id": task_id,
            "user_id": user_id,
            "remind_at_dt": remind_at_dt,
            "created_at_dt": created_at_dt,
            "snoozed_until_dt": snoozed_until_dt,
        }.items():
            setattr(task_reminders_edited_record, key, value)

        db.commit()

        db.refresh(task_reminders_edited_record)

        task_reminders_edited_record = (
            task_reminders_edited_record.to_dict()
            if hasattr(task_reminders_edited_record, "to_dict")
            else vars(task_reminders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_edited_record": task_reminders_edited_record},
    }
    return res


async def delete_task_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TaskReminders)
    query = query.filter(and_(models.TaskReminders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        task_reminders_deleted = record_to_delete.to_dict()
    else:
        task_reminders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"task_reminders_deleted": task_reminders_deleted},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "id": id,
        "title": title,
        "status": status,
        "user_id": user_id,
        "priority": priority,
        "category_id": category_id,
        "description": description,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    priority: str = raw_data.priority
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "priority": priority,
            "category_id": category_id,
            "description": description,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res
