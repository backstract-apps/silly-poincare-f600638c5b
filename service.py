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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    profile_photo_url: str = raw_data.profile_photo_url
    bio: str = raw_data.bio
    phone: str = raw_data.phone
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "profile_photo_url": profile_photo_url,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def get_spot_photos(
    request: Request,
    db: Session,
):

    query = db.query(models.SpotPhotos)

    spot_photos_all = query.all()
    spot_photos_all = (
        [new_data.to_dict() for new_data in spot_photos_all]
        if spot_photos_all
        else spot_photos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_photos_all": spot_photos_all},
    }
    return res


async def get_spot_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SpotPhotos)
    query = query.filter(and_(models.SpotPhotos.id == id))

    spot_photos_one = query.first()

    spot_photos_one = (
        (
            spot_photos_one.to_dict()
            if hasattr(spot_photos_one, "to_dict")
            else vars(spot_photos_one)
        )
        if spot_photos_one
        else spot_photos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_photos_one": spot_photos_one},
    }
    return res


async def post_spot_photos(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpotPhotos,
):
    spot_id: Union[int, float] = raw_data.spot_id
    photo_url: str = raw_data.photo_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "spot_id": spot_id,
        "photo_url": photo_url,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_spot_photos = models.SpotPhotos(**record_to_be_added)
    db.add(new_spot_photos)
    db.commit()
    db.refresh(new_spot_photos)
    spot_photos_inserted_record = new_spot_photos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_photos_inserted_record": spot_photos_inserted_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    message_content: str = raw_data.message_content
    related_id: Union[int, float] = raw_data.related_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "related_id": related_id,
        "created_at_dt": created_at_dt,
        "message_content": message_content,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    message_content: str = raw_data.message_content
    related_id: Union[int, float] = raw_data.related_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "related_id": related_id,
            "created_at_dt": created_at_dt,
            "message_content": message_content,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_spots(
    request: Request,
    db: Session,
):

    query = db.query(models.Spots)

    spots_all = query.all()
    spots_all = (
        [new_data.to_dict() for new_data in spots_all] if spots_all else spots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spots_all": spots_all},
    }
    return res


async def get_spots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Spots)
    query = query.filter(and_(models.Spots.id == id))

    spots_one = query.first()

    spots_one = (
        (spots_one.to_dict() if hasattr(spots_one, "to_dict") else vars(spots_one))
        if spots_one
        else spots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spots_one": spots_one},
    }
    return res


async def post_spots(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpots,
):
    host_id: Union[int, float] = raw_data.host_id
    title: str = raw_data.title
    description: str = raw_data.description
    address: str = raw_data.address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    size_sqft: Union[int, float] = raw_data.size_sqft
    price_per_hour: float = raw_data.price_per_hour
    max_dogs: Union[int, float] = raw_data.max_dogs
    rules: str = raw_data.rules
    is_active: Union[int, float] = raw_data.is_active
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rules": rules,
        "title": title,
        "address": address,
        "host_id": host_id,
        "latitude": latitude,
        "max_dogs": max_dogs,
        "is_active": is_active,
        "longitude": longitude,
        "size_sqft": size_sqft,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "price_per_hour": price_per_hour,
    }
    new_spots = models.Spots(**record_to_be_added)
    db.add(new_spots)
    db.commit()
    db.refresh(new_spots)
    spots_inserted_record = new_spots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spots_inserted_record": spots_inserted_record},
    }
    return res


async def put_spots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpotsId,
):
    id: str = raw_data.id
    host_id: Union[int, float] = raw_data.host_id
    title: str = raw_data.title
    description: str = raw_data.description
    address: str = raw_data.address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    size_sqft: Union[int, float] = raw_data.size_sqft
    price_per_hour: float = raw_data.price_per_hour
    max_dogs: Union[int, float] = raw_data.max_dogs
    rules: str = raw_data.rules
    is_active: Union[int, float] = raw_data.is_active
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Spots)
    query = query.filter(and_(models.Spots.id == id))
    spots_edited_record = query.first()

    if spots_edited_record:
        for key, value in {
            "id": id,
            "rules": rules,
            "title": title,
            "address": address,
            "host_id": host_id,
            "latitude": latitude,
            "max_dogs": max_dogs,
            "is_active": is_active,
            "longitude": longitude,
            "size_sqft": size_sqft,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "price_per_hour": price_per_hour,
        }.items():
            setattr(spots_edited_record, key, value)

        db.commit()

        db.refresh(spots_edited_record)

        spots_edited_record = (
            spots_edited_record.to_dict()
            if hasattr(spots_edited_record, "to_dict")
            else vars(spots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spots_edited_record": spots_edited_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    profile_photo_url: str = raw_data.profile_photo_url
    bio: str = raw_data.bio
    phone: str = raw_data.phone
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def delete_spots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Spots)
    query = query.filter(and_(models.Spots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        spots_deleted = record_to_delete.to_dict()
    else:
        spots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spots_deleted": spots_deleted},
    }
    return res


async def put_spot_photos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpotPhotosId,
):
    id: str = raw_data.id
    spot_id: Union[int, float] = raw_data.spot_id
    photo_url: str = raw_data.photo_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SpotPhotos)
    query = query.filter(and_(models.SpotPhotos.id == id))
    spot_photos_edited_record = query.first()

    if spot_photos_edited_record:
        for key, value in {
            "id": id,
            "spot_id": spot_id,
            "photo_url": photo_url,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(spot_photos_edited_record, key, value)

        db.commit()

        db.refresh(spot_photos_edited_record)

        spot_photos_edited_record = (
            spot_photos_edited_record.to_dict()
            if hasattr(spot_photos_edited_record, "to_dict")
            else vars(spot_photos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_photos_edited_record": spot_photos_edited_record},
    }
    return res


async def delete_spot_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SpotPhotos)
    query = query.filter(and_(models.SpotPhotos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        spot_photos_deleted = record_to_delete.to_dict()
    else:
        spot_photos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_photos_deleted": spot_photos_deleted},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    booking_id: Union[int, float] = raw_data.booking_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    spot_id: Union[int, float] = raw_data.spot_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_type: str = raw_data.review_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "spot_id": spot_id,
        "booking_id": booking_id,
        "review_type": review_type,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    spot_id: Union[int, float] = raw_data.spot_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_type: str = raw_data.review_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "spot_id": spot_id,
            "booking_id": booking_id,
            "review_type": review_type,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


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
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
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
    id: str = raw_data.id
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


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    booking_id: Union[int, float] = raw_data.booking_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "sender_id": sender_id,
        "booking_id": booking_id,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "message_content": message_content,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    booking_id: Union[int, float] = raw_data.booking_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "sender_id": sender_id,
            "booking_id": booking_id,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "message_content": message_content,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_spot_amenities(
    request: Request,
    db: Session,
):

    query = db.query(models.SpotAmenities)

    spot_amenities_all = query.all()
    spot_amenities_all = (
        [new_data.to_dict() for new_data in spot_amenities_all]
        if spot_amenities_all
        else spot_amenities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_amenities_all": spot_amenities_all},
    }
    return res


async def get_spot_amenities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SpotAmenities)
    query = query.filter(and_(models.SpotAmenities.id == id))

    spot_amenities_one = query.first()

    spot_amenities_one = (
        (
            spot_amenities_one.to_dict()
            if hasattr(spot_amenities_one, "to_dict")
            else vars(spot_amenities_one)
        )
        if spot_amenities_one
        else spot_amenities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_amenities_one": spot_amenities_one},
    }
    return res


async def post_spot_amenities(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpotAmenities,
):
    spot_id: Union[int, float] = raw_data.spot_id
    amenity_name: str = raw_data.amenity_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "spot_id": spot_id,
        "amenity_name": amenity_name,
        "created_at_dt": created_at_dt,
    }
    new_spot_amenities = models.SpotAmenities(**record_to_be_added)
    db.add(new_spot_amenities)
    db.commit()
    db.refresh(new_spot_amenities)
    spot_amenities_inserted_record = new_spot_amenities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_amenities_inserted_record": spot_amenities_inserted_record},
    }
    return res


async def put_spot_amenities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpotAmenitiesId,
):
    id: str = raw_data.id
    spot_id: Union[int, float] = raw_data.spot_id
    amenity_name: str = raw_data.amenity_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SpotAmenities)
    query = query.filter(and_(models.SpotAmenities.id == id))
    spot_amenities_edited_record = query.first()

    if spot_amenities_edited_record:
        for key, value in {
            "id": id,
            "spot_id": spot_id,
            "amenity_name": amenity_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(spot_amenities_edited_record, key, value)

        db.commit()

        db.refresh(spot_amenities_edited_record)

        spot_amenities_edited_record = (
            spot_amenities_edited_record.to_dict()
            if hasattr(spot_amenities_edited_record, "to_dict")
            else vars(spot_amenities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_amenities_edited_record": spot_amenities_edited_record},
    }
    return res


async def get_favorites(
    request: Request,
    db: Session,
):

    query = db.query(models.Favorites)

    favorites_all = query.all()
    favorites_all = (
        [new_data.to_dict() for new_data in favorites_all]
        if favorites_all
        else favorites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_all": favorites_all},
    }
    return res


async def get_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    favorites_one = query.first()

    favorites_one = (
        (
            favorites_one.to_dict()
            if hasattr(favorites_one, "to_dict")
            else vars(favorites_one)
        )
        if favorites_one
        else favorites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_one": favorites_one},
    }
    return res


async def post_favorites(
    request: Request,
    db: Session,
    raw_data: schemas.PostFavorites,
):
    user_id: Union[int, float] = raw_data.user_id
    spot_id: Union[int, float] = raw_data.spot_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "spot_id": spot_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_favorites = models.Favorites(**record_to_be_added)
    db.add(new_favorites)
    db.commit()
    db.refresh(new_favorites)
    favorites_inserted_record = new_favorites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_inserted_record": favorites_inserted_record},
    }
    return res


async def put_favorites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFavoritesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    spot_id: Union[int, float] = raw_data.spot_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))
    favorites_edited_record = query.first()

    if favorites_edited_record:
        for key, value in {
            "id": id,
            "spot_id": spot_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(favorites_edited_record, key, value)

        db.commit()

        db.refresh(favorites_edited_record)

        favorites_edited_record = (
            favorites_edited_record.to_dict()
            if hasattr(favorites_edited_record, "to_dict")
            else vars(favorites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_edited_record": favorites_edited_record},
    }
    return res


async def delete_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        favorites_deleted = record_to_delete.to_dict()
    else:
        favorites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_deleted": favorites_deleted},
    }
    return res


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    spot_id: Union[int, float] = raw_data.spot_id
    guest_id: Union[int, float] = raw_data.guest_id
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_hours: float = raw_data.duration_hours
    total_price: float = raw_data.total_price
    status: str = raw_data.status
    num_dogs: Union[int, float] = raw_data.num_dogs
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "spot_id": spot_id,
        "guest_id": guest_id,
        "num_dogs": num_dogs,
        "end_time_dt": end_time_dt,
        "total_price": total_price,
        "created_at_dt": created_at_dt,
        "start_time_dt": start_time_dt,
        "updated_at_dt": updated_at_dt,
        "duration_hours": duration_hours,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    spot_id: Union[int, float] = raw_data.spot_id
    guest_id: Union[int, float] = raw_data.guest_id
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_hours: float = raw_data.duration_hours
    total_price: float = raw_data.total_price
    status: str = raw_data.status
    num_dogs: Union[int, float] = raw_data.num_dogs
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "spot_id": spot_id,
            "guest_id": guest_id,
            "num_dogs": num_dogs,
            "end_time_dt": end_time_dt,
            "total_price": total_price,
            "created_at_dt": created_at_dt,
            "start_time_dt": start_time_dt,
            "updated_at_dt": updated_at_dt,
            "duration_hours": duration_hours,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def delete_spot_amenities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SpotAmenities)
    query = query.filter(and_(models.SpotAmenities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        spot_amenities_deleted = record_to_delete.to_dict()
    else:
        spot_amenities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"spot_amenities_deleted": spot_amenities_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJvYXV0aHRlc3QxOTg1QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImUyZjE5Zjg2MzUyZjRjYjM4NDVhNWU0NDM3NmIyYzFlIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImF1dGhhY2NvdW50IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg3NTUyNDQ1LCAiZXhwaXJ5X3RpbWUiOiAxNzg3NTUyNDQ1fWjrRDreu2APCpIE_ooerWx8IDpg_4RzRrbuTX7DpUiJKowHL16zOceoqDzcW4kKV2MJqNJBeZ24f9l6bfT1nAU",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ba6db09a92eb43a782e589261ddc91a4",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """OYQaNNuw1Kldbf0JYjJ2bmPHCCTBtCPh6AoS6XO-quk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """OYQaNNuw1Kldbf0JYjJ2bmPHCCTBtCPh6AoS6XO-quk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """OYQaNNuw1Kldbf0JYjJ2bmPHCCTBtCPh6AoS6XO-quk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
