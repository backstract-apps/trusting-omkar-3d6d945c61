from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path
from datetime import datetime, timezone, timedelta
from enum import Enum


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    from fastapi import HTTPException

    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail=f"Improper format in datetime: {date_string}",
                )
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            pass

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        raise HTTPException(
            status_code=422,
            detail=f"Improper format in datetime: {date_string}. Expected YYYY-MM-DD or DD-MM-YYYY",
        )


async def get_payments(request: Request, db: Session):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_payments_payment_id(
    request: Request, db: Session, payment_id: Union[int, float]
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.payment_id == payment_id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def get_destinations_destination_id(
    request: Request, db: Session, destination_id: Union[int, float]
):

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.destination_id == destination_id))

    destinations_one = query.first()

    destinations_one = (
        (
            destinations_one.to_dict()
            if hasattr(destinations_one, "to_dict")
            else vars(destinations_one)
        )
        if destinations_one
        else destinations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_one": destinations_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    destination_id: Union[int, float] = raw_data.destination_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_date: datetime.date = convert_to_datetime(raw_data.review_date)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "review_date": review_date,
        "destination_id": destination_id,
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


async def get_reviews(request: Request, db: Session):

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


async def post_trips(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrips,
):
    destination_id: Union[int, float] = raw_data.destination_id
    start_date: datetime.date = convert_to_datetime(raw_data.start_date)
    end_date: datetime.date = convert_to_datetime(raw_data.end_date)
    total_days: Union[int, float] = raw_data.total_days

    record_to_be_added = {
        "end_date": end_date,
        "start_date": start_date,
        "total_days": total_days,
        "destination_id": destination_id,
    }
    new_trips = models.Trips(**record_to_be_added)
    db.add(new_trips)
    db.commit()
    db.refresh(new_trips)
    trips_inserted_record = new_trips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_inserted_record": trips_inserted_record},
    }
    return res


async def get_bookings(request: Request, db: Session):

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


async def get_bookings_booking_id(
    request: Request, db: Session, booking_id: Union[int, float]
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.booking_id == booking_id))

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
    user_id: Union[int, float] = raw_data.user_id
    trip_id: Union[int, float] = raw_data.trip_id
    booking_date: datetime.date = convert_to_datetime(raw_data.booking_date)
    number_of_people: Union[int, float] = raw_data.number_of_people
    total_amount: str = raw_data.total_amount
    status: str = raw_data.status

    record_to_be_added = {
        "status": status,
        "trip_id": trip_id,
        "user_id": user_id,
        "booking_date": booking_date,
        "total_amount": total_amount,
        "number_of_people": number_of_people,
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


async def delete_users_user_id(
    request: Request, db: Session, user_id: Union[int, float]
):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    # Decode JWT
    import jwt

    try:
        decode_jwt = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"decode_jwt": decode_jwt, "users_deleted": users_deleted},
    }
    return res


async def get_reviews_review_id(
    request: Request, db: Session, review_id: Union[int, float]
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.review_id == review_id))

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


async def put_bookings_booking_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsBookingId,
):
    booking_id: Union[int, float] = raw_data.booking_id
    user_id: Union[int, float] = raw_data.user_id
    trip_id: Union[int, float] = raw_data.trip_id
    booking_date: datetime.date = convert_to_datetime(raw_data.booking_date)
    number_of_people: Union[int, float] = raw_data.number_of_people
    total_amount: str = raw_data.total_amount
    status: str = raw_data.status

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.booking_id == booking_id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "status": status,
            "trip_id": trip_id,
            "user_id": user_id,
            "booking_id": booking_id,
            "booking_date": booking_date,
            "total_amount": total_amount,
            "number_of_people": number_of_people,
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


async def delete_bookings_booking_id(
    request: Request, db: Session, booking_id: Union[int, float]
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.booking_id == booking_id))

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


async def get_users(request: Request, db: Session):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    # Decode JWT
    import jwt

    try:
        decode_jwt = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all, "decode_jwt": decode_jwt},
    }
    return res


async def post_destinations(
    request: Request,
    db: Session,
    raw_data: schemas.PostDestinations,
):
    destination_name: str = raw_data.destination_name
    country: str = raw_data.country
    description: str = raw_data.description
    price: str = raw_data.price
    available: str = raw_data.available

    record_to_be_added = {
        "price": price,
        "country": country,
        "available": available,
        "description": description,
        "destination_name": destination_name,
    }
    new_destinations = models.Destinations(**record_to_be_added)
    db.add(new_destinations)
    db.commit()
    db.refresh(new_destinations)
    destinations_inserted_record = new_destinations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_inserted_record": destinations_inserted_record},
    }
    return res


async def put_destinations_destination_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDestinationsDestinationId,
):
    destination_id: Union[int, float] = raw_data.destination_id
    destination_name: str = raw_data.destination_name
    country: str = raw_data.country
    description: str = raw_data.description
    price: str = raw_data.price
    available: str = raw_data.available

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.destination_id == destination_id))
    destinations_edited_record = query.first()

    if destinations_edited_record:
        for key, value in {
            "price": price,
            "country": country,
            "available": available,
            "description": description,
            "destination_id": destination_id,
            "destination_name": destination_name,
        }.items():
            setattr(destinations_edited_record, key, value)

        db.commit()

        db.refresh(destinations_edited_record)

        destinations_edited_record = (
            destinations_edited_record.to_dict()
            if hasattr(destinations_edited_record, "to_dict")
            else vars(destinations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_edited_record": destinations_edited_record},
    }
    return res


async def delete_destinations_destination_id(
    request: Request, db: Session, destination_id: Union[int, float]
):

    query = db.query(models.Destinations)
    query = query.filter(and_(models.Destinations.destination_id == destination_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        destinations_deleted = record_to_delete.to_dict()
    else:
        destinations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_deleted": destinations_deleted},
    }
    return res


async def get_destinations(request: Request, db: Session):

    query = db.query(models.Destinations)

    destinations_all = query.all()
    destinations_all = (
        [new_data.to_dict() for new_data in destinations_all]
        if destinations_all
        else destinations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"destinations_all": destinations_all},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    booking_id: Union[int, float] = raw_data.booking_id
    payment_method: str = raw_data.payment_method
    payment_date: str = convert_to_datetime(raw_data.payment_date)
    amount: str = raw_data.amount
    payment_status: str = raw_data.payment_status

    record_to_be_added = {
        "amount": amount,
        "booking_id": booking_id,
        "payment_date": payment_date,
        "payment_method": payment_method,
        "payment_status": payment_status,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_payment_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsPaymentId,
):
    payment_id: Union[int, float] = raw_data.payment_id
    booking_id: Union[int, float] = raw_data.booking_id
    payment_method: str = raw_data.payment_method
    payment_date: str = convert_to_datetime(raw_data.payment_date)
    amount: str = raw_data.amount
    payment_status: str = raw_data.payment_status

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.payment_id == payment_id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "amount": amount,
            "booking_id": booking_id,
            "payment_id": payment_id,
            "payment_date": payment_date,
            "payment_method": payment_method,
            "payment_status": payment_status,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_payment_id(
    request: Request, db: Session, payment_id: Union[int, float]
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.payment_id == payment_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def get_trips(request: Request, db: Session):

    query = db.query(models.Trips)

    trips_all = query.all()
    trips_all = (
        [new_data.to_dict() for new_data in trips_all] if trips_all else trips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_all": trips_all},
    }
    return res


async def get_trips_trip_id(request: Request, db: Session, trip_id: Union[int, float]):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.trip_id == trip_id))

    trips_one = query.first()

    trips_one = (
        (trips_one.to_dict() if hasattr(trips_one, "to_dict") else vars(trips_one))
        if trips_one
        else trips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_one": trips_one},
    }
    return res


async def delete_trips_trip_id(
    request: Request, db: Session, trip_id: Union[int, float]
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.trip_id == trip_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trips_deleted = record_to_delete.to_dict()
    else:
        trips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_deleted": trips_deleted},
    }
    return res


async def delete_reviews_review_id(
    request: Request, db: Session, review_id: Union[int, float]
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.review_id == review_id))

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


async def put_trips_trip_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripsTripId,
):
    trip_id: Union[int, float] = raw_data.trip_id
    destination_id: Union[int, float] = raw_data.destination_id
    start_date: datetime.date = convert_to_datetime(raw_data.start_date)
    end_date: datetime.date = convert_to_datetime(raw_data.end_date)
    total_days: Union[int, float] = raw_data.total_days

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.trip_id == trip_id))
    trips_edited_record = query.first()

    if trips_edited_record:
        for key, value in {
            "trip_id": trip_id,
            "end_date": end_date,
            "start_date": start_date,
            "total_days": total_days,
            "destination_id": destination_id,
        }.items():
            setattr(trips_edited_record, key, value)

        db.commit()

        db.refresh(trips_edited_record)

        trips_edited_record = (
            trips_edited_record.to_dict()
            if hasattr(trips_edited_record, "to_dict")
            else vars(trips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_edited_record": trips_edited_record},
    }
    return res


async def put_reviews_review_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsReviewId,
):
    review_id: Union[int, float] = raw_data.review_id
    user_id: Union[int, float] = raw_data.user_id
    destination_id: Union[int, float] = raw_data.destination_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_date: datetime.date = convert_to_datetime(raw_data.review_date)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.review_id == review_id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "review_id": review_id,
            "review_date": review_date,
            "destination_id": destination_id,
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


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    name: str = raw_data.name

    header_authorization: str = request.headers.get("header-authorization")
    email: str = raw_data.email

    header_authorization: str = request.headers.get("header-authorization")
    password: str = raw_data.password

    header_authorization: str = request.headers.get("header-authorization")
    phone: str = raw_data.phone

    header_authorization: str = request.headers.get("header-authorization")
    age: Union[int, float] = raw_data.age

    header_authorization: str = request.headers.get("header-authorization")

    # Current Timestamp
    _dt = datetime.now(timezone.utc)
    generate_timestamp_return = _dt

    # Custom Timestamp
    _dt = datetime(
        year=2026, month=1, day=21, hour=12, minute=47, second=49, tzinfo=timezone.utc
    )
    generate_timestamp_custom_timestamp = _dt

    record_to_be_added = {
        "age": age,
        "name": name,
        "email": email,
        "phone": phone,
        "password": password,
        "created_at": generate_timestamp_custom_timestamp,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    # Generate JWT
    import datetime
    import jwt

    secret_key = """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"""
    bs_jwt_payload = {
        "exp": int(
            (
                datetime.datetime.utcnow() + datetime.timedelta(seconds=100000)
            ).timestamp()
        ),
        "data": users_inserted_record,
    }

    jwt_secret_keys = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "jwt_secret_keys": jwt_secret_keys,
            "users_inserted_record": users_inserted_record,
        },
    }
    return res


async def get_users_user_id(request: Request, db: Session, user_id: Union[int, float]):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    # Decode JWT
    import jwt

    try:
        decode_jwt = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one, "decode_jwt": decode_jwt},
    }
    return res


async def put_users_user_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersUserId,
):
    user_id: Union[int, float] = raw_data.user_id

    header_authorization: str = request.headers.get("header-authorization")
    name: str = raw_data.name

    header_authorization: str = request.headers.get("header-authorization")
    email: str = raw_data.email

    header_authorization: str = request.headers.get("header-authorization")
    password: str = raw_data.password

    header_authorization: str = request.headers.get("header-authorization")
    phone: str = raw_data.phone

    header_authorization: str = request.headers.get("header-authorization")
    age: Union[int, float] = raw_data.age

    header_authorization: str = request.headers.get("header-authorization")
    created_at: str = convert_to_datetime(raw_data.created_at)

    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.user_id == user_id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "age": age,
            "name": name,
            "email": email,
            "phone": phone,
            "user_id": user_id,
            "password": password,
            "created_at": created_at,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    # Decode JWT
    import jwt

    try:
        decode_jwt = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"decode_jwt": decode_jwt, "users_edited_record": users_edited_record},
    }
    return res
