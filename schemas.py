from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookings(BaseModel):
    spot_id: int
    guest_id: int
    start_time_dt: Any
    end_time_dt: Any
    duration_hours: float
    total_price: float
    status: str
    num_dogs: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    spot_id: int
    guest_id: int
    start_time_dt: Any
    end_time_dt: Any
    duration_hours: float
    total_price: float
    status: str
    num_dogs: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Favorites(BaseModel):
    user_id: int
    spot_id: int
    created_at_dt: Optional[Any]=None


class ReadFavorites(BaseModel):
    user_id: int
    spot_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    sender_id: int
    recipient_id: int
    booking_id: Optional[Union[int, float]]=None
    message_content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    sender_id: int
    recipient_id: int
    booking_id: Optional[Union[int, float]]=None
    message_content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    message_content: Optional[str]=None
    related_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    message_content: Optional[str]=None
    related_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    booking_id: int
    reviewer_id: int
    spot_id: int
    rating: int
    comment: Optional[str]=None
    review_type: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    booking_id: int
    reviewer_id: int
    spot_id: int
    rating: int
    comment: Optional[str]=None
    review_type: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SpotAmenities(BaseModel):
    spot_id: int
    amenity_name: str
    created_at_dt: Optional[Any]=None


class ReadSpotAmenities(BaseModel):
    spot_id: int
    amenity_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SpotPhotos(BaseModel):
    spot_id: int
    photo_url: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSpotPhotos(BaseModel):
    spot_id: int
    photo_url: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Spots(BaseModel):
    host_id: int
    title: str
    description: str
    address: str
    latitude: float
    longitude: float
    size_sqft: Optional[Union[int, float]]=None
    price_per_hour: float
    max_dogs: int
    rules: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSpots(BaseModel):
    host_id: int
    title: str
    description: str
    address: str
    latitude: float
    longitude: float
    size_sqft: Optional[Union[int, float]]=None
    price_per_hour: float
    max_dogs: int
    rules: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: str
    profile_photo_url: Optional[str]=None
    bio: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: str
    profile_photo_url: Optional[str]=None
    bio: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    profile_photo_url: Optional[str]=None
    bio: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSpotPhotos(BaseModel):
    spot_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message_content: Optional[str]=None
    related_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message_content: Optional[str]=None
    related_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSpots(BaseModel):
    host_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    address: str = Field(..., max_length=500)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    size_sqft: Optional[Union[int, float]]=None
    price_per_hour: Any = Field(...)
    max_dogs: Union[int, float] = Field(...)
    rules: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpotsId(BaseModel):
    id: str = Field(..., max_length=100)
    host_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    address: str = Field(..., max_length=500)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    size_sqft: Optional[Union[int, float]]=None
    price_per_hour: Any = Field(...)
    max_dogs: Union[int, float] = Field(...)
    rules: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    profile_photo_url: Optional[str]=None
    bio: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpotPhotosId(BaseModel):
    id: str = Field(..., max_length=100)
    spot_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    booking_id: Union[int, float] = Field(...)
    reviewer_id: Union[int, float] = Field(...)
    spot_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    review_type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    reviewer_id: Union[int, float] = Field(...)
    spot_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    review_type: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    message_content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: Union[int, float] = Field(...)
    recipient_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    message_content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSpotAmenities(BaseModel):
    spot_id: Union[int, float] = Field(...)
    amenity_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpotAmenitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    spot_id: Union[int, float] = Field(...)
    amenity_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFavorites(BaseModel):
    user_id: Union[int, float] = Field(...)
    spot_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFavoritesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    spot_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    spot_id: Union[int, float] = Field(...)
    guest_id: Union[int, float] = Field(...)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    duration_hours: Any = Field(...)
    total_price: Any = Field(...)
    status: str = Field(..., max_length=20)
    num_dogs: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    spot_id: Union[int, float] = Field(...)
    guest_id: Union[int, float] = Field(...)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    duration_hours: Any = Field(...)
    total_price: Any = Field(...)
    status: str = Field(..., max_length=20)
    num_dogs: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSpotPhotosIdQueryParams(BaseModel):
    """Query parameter validation for get_spot_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSpotsIdQueryParams(BaseModel):
    """Query parameter validation for get_spots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_spots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpotPhotosIdQueryParams(BaseModel):
    """Query parameter validation for delete_spot_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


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


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSpotAmenitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_spot_amenities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for get_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for delete_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpotAmenitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_spot_amenities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
