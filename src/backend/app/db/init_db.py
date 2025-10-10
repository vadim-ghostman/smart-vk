"""
Initialize default roles and data in the database
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.models.iam import Role
from sqlalchemy import select


DEFAULT_ROLES = [
    "admin",
    "super_admin",
    "candidate",
    "commission",
    "vecny_gestor",
]


async def init_roles():
    """Initialize default roles"""
    async with AsyncSessionLocal() as db:
        for role_name in DEFAULT_ROLES:
            # Check if role exists
            result = await db.execute(select(Role).where(Role.name == role_name))
            existing = result.scalar_one_or_none()

            if not existing:
                role = Role(name=role_name)
                db.add(role)
                print(f"Created role: {role_name}")
            else:
                print(f"Role already exists: {role_name}")

        await db.commit()
        print("Roles initialization completed")


async def init_db():
    """Initialize database with default data"""
    await init_roles()


if __name__ == "__main__":
    import asyncio
    asyncio.run(init_db())
