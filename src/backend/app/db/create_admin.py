"""
Create an initial admin user
Run with: python -m app.db.create_admin
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.crud.user import user_account_crud, role_crud
from app.crud.organization import organization_crud
from app.utils.security import hash_password
from app.models.iam import Role
from sqlalchemy import select


async def create_admin_user():
    """Create initial admin user"""
    async with AsyncSessionLocal() as db:
        # Create default organization if doesn't exist
        orgs = await organization_crud.get_all(db, limit=1)
        if not orgs:
            print("Creating default organization...")
            org = await organization_crud.create(
                db,
                {
                    "name": "Default Organization",
                    "code": "DEFAULT",
                },
            )
            print(f"Created organization: {org.name} (ID: {org.id})")
        else:
            org = orgs[0]
            print(f"Using existing organization: {org.name} (ID: {org.id})")

        # Check if admin user exists
        admin_email = "admin@smartvk.sk"
        existing = await user_account_crud.get_by_email(db, admin_email)

        if existing:
            print(f"Admin user already exists: {admin_email}")
            return

        # Get admin role
        admin_role = await role_crud.get_by_name(db, "admin")
        if not admin_role:
            print("ERROR: Admin role not found. Please run init_db first.")
            return

        # Create admin user
        print("Creating admin user...")
        password = "admin123"  # Change this!
        password_hash = hash_password(password)

        user = await user_account_crud.create(
            db,
            {
                "email": admin_email,
                "password_hash": password_hash,
                "organization_id": org.id,
                "status": "active",
            },
        )

        # Assign admin role
        await user_account_crud.assign_role(db, user.id, admin_role.id)

        print("\n" + "="*60)
        print("Admin user created successfully!")
        print("="*60)
        print(f"Email: {admin_email}")
        print(f"Password: {password}")
        print("="*60)
        print("\n⚠️  IMPORTANT: Change this password after first login!")
        print("\n")


if __name__ == "__main__":
    asyncio.run(create_admin_user())
