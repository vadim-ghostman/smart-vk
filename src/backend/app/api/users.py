from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.user import (
    UserAccountCreate,
    UserAccountUpdate,
    UserAccountResponse,
    UserAccountBulkCreate,
)
from app.models.people import Person
from app.crud.user import user_account_crud, role_crud
from app.utils.auth import get_current_user, require_any_role
from app.utils.security import hash_password, generate_token
from app.models.iam import UserAccount
from sqlalchemy import select

router = APIRouter(prefix="/users", tags=["Users"])


async def add_person_data_to_user(user: UserAccount, db: AsyncSession) -> dict:
    """Helper function to add person data to user dict"""
    person_result = await db.execute(
        select(Person).where(Person.email == user.email)
    )
    person = person_result.scalar_one_or_none()

    user_dict = {
        "id": user.id,
        "email": user.email,
        "status": user.status,
        "organization_id": user.organization_id,
        "roles": user.roles,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
    }

    if person:
        user_dict["person"] = {
            "first_name": person.first_name,
            "last_name": person.last_name,
            "phone": person.phone,
        }

    return user_dict


@router.post("", response_model=UserAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserAccountCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create a new user account
    """
    # Check if email already exists
    existing = await user_account_crud.get_by_email(db, user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash password
    password_hash = hash_password(user_data.password)

    # Create user
    user_dict = user_data.model_dump(exclude={"password", "role_names", "first_name", "last_name"})
    user_dict["password_hash"] = password_hash

    user = await user_account_crud.create(db, user_dict)

    if hasattr(user_data, 'first_name') and hasattr(user_data, 'last_name') and user_data.first_name and user_data.last_name:
        person = Person(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            email=user_data.email
        )
        db.add(person)
        await db.commit()
        await db.refresh(person)

    # Assign roles
    if user_data.role_names:
        roles = await role_crud.get_by_names(db, user_data.role_names)
        for role in roles:
            await user_account_crud.assign_role(db, user.id, role.id)

    # Reload user with roles
    user = await user_account_crud.get_with_roles(db, user.id)
    return await add_person_data_to_user(user, db)


@router.post("/bulk", response_model=list[UserAccountResponse])
async def create_users_bulk(
    bulk_data: UserAccountBulkCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create multiple users at once (CSV import)
    """
    created_users = []

    for user_data in bulk_data.users:
        # Check if email already exists
        existing = await user_account_crud.get_by_email(db, user_data.email)
        if existing:
            continue  # Skip existing users

        # Hash password
        password_hash = hash_password(user_data.password)

        # Create user
        user_dict = user_data.model_dump(exclude={"password", "role_names"})
        user_dict["password_hash"] = password_hash

        user = await user_account_crud.create(db, user_dict)

        # Assign roles
        if user_data.role_names:
            roles = await role_crud.get_by_names(db, user_data.role_names)
            for role in roles:
                await user_account_crud.assign_role(db, user.id, role.id)

        # Reload user with roles
        user = await user_account_crud.get_with_roles(db, user.id)
        user_with_person = await add_person_data_to_user(user, db)
        created_users.append(user_with_person)

    return created_users


@router.get("", response_model=list[UserAccountResponse])
async def list_users(
    organization_id: UUID | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List users with person data
    """
    if organization_id:
        users = await user_account_crud.get_by_organization(
            db, organization_id, skip=skip, limit=limit
        )
    else:
        users = await user_account_crud.get_all_with_roles(db, skip=skip, limit=limit)

    users_with_person = []
    for user in users:
        user_with_person = await add_person_data_to_user(user, db)
        users_with_person.append(user_with_person)

    return users_with_person


@router.get("/{user_id}", response_model=UserAccountResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get user by ID with person data
    """
    user = await user_account_crud.get_with_roles(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return await add_person_data_to_user(user, db)


@router.patch("/{user_id}", response_model=UserAccountResponse)
async def update_user(
    user_id: UUID,
    user_update: UserAccountUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Update user
    """
    user = await user_account_crud.get(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    update_data = user_update.model_dump(exclude_unset=True, exclude={"role_names", "first_name", "last_name"})

    if update_data:
        await user_account_crud.update(db, user_id, update_data)

    if user_update.first_name is not None or user_update.last_name is not None:
        person_result = await db.execute(
            select(Person).where(Person.email == user.email)
        )
        person = person_result.scalar_one_or_none()

        if person:
            person_update_data = {}
            if user_update.first_name is not None:
                person_update_data["first_name"] = user_update.first_name
            if user_update.last_name is not None:
                person_update_data["last_name"] = user_update.last_name
            if user_update.email is not None:
                person_update_data["email"] = user_update.email

            for key, value in person_update_data.items():
                setattr(person, key, value)
            await db.commit()
        else:
            person = Person(
                first_name=user_update.first_name or "",
                last_name=user_update.last_name or "",
                email=user_update.email or user.email
            )
            db.add(person)
            await db.commit()

    # Update roles if provided
    if user_update.role_names is not None:
        # Remove existing roles
        user_with_roles = await user_account_crud.get_with_roles(db, user_id)
        if user_with_roles:
            for user_role in user_with_roles.roles:
                await user_account_crud.remove_role(db, user_id, user_role.role_id)

        # Add new roles
        roles = await role_crud.get_by_names(db, user_update.role_names)
        for role in roles:
            await user_account_crud.assign_role(db, user_id, role.id)

    user = await user_account_crud.get_with_roles(db, user_id)
    return await add_person_data_to_user(user, db)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete user
    """
    user = await user_account_crud.get(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    await user_account_crud.remove(db, user_id)
