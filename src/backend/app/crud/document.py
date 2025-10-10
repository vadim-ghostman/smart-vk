from typing import Sequence
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import BaseCRUD
from app.models.files import FileAsset, SharepointImport
from app.models.documents import DocumentTemplate, GeneratedDocument, PersonDocument


class FileAssetCRUD(BaseCRUD[FileAsset]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID
    ) -> Sequence[FileAsset]:
        result = await db.execute(
            select(FileAsset).where(FileAsset.organization_id == organization_id)
        )
        return result.scalars().all()

    async def get_by_vk(self, db: AsyncSession, vk_id: UUID) -> Sequence[FileAsset]:
        result = await db.execute(
            select(FileAsset).where(FileAsset.vk_id == vk_id)
        )
        return result.scalars().all()


class SharepointImportCRUD(BaseCRUD[SharepointImport]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID
    ) -> Sequence[SharepointImport]:
        result = await db.execute(
            select(SharepointImport).where(
                SharepointImport.organization_id == organization_id
            )
        )
        return result.scalars().all()

    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID
    ) -> Sequence[SharepointImport]:
        result = await db.execute(
            select(SharepointImport).where(SharepointImport.vk_id == vk_id)
        )
        return result.scalars().all()


class DocumentTemplateCRUD(BaseCRUD[DocumentTemplate]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID, active_only: bool = True
    ) -> Sequence[DocumentTemplate]:
        query = select(DocumentTemplate).where(
            DocumentTemplate.organization_id == organization_id
        )
        if active_only:
            query = query.where(DocumentTemplate.is_active == True)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_by_doc_type(
        self, db: AsyncSession, organization_id: UUID, doc_type: str
    ) -> DocumentTemplate | None:
        result = await db.execute(
            select(DocumentTemplate)
            .where(
                DocumentTemplate.organization_id == organization_id,
                DocumentTemplate.doc_type == doc_type,
                DocumentTemplate.is_active == True,
            )
            .order_by(DocumentTemplate.version.desc())
        )
        return result.scalar_one_or_none()


class GeneratedDocumentCRUD(BaseCRUD[GeneratedDocument]):
    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID
    ) -> Sequence[GeneratedDocument]:
        result = await db.execute(
            select(GeneratedDocument).where(GeneratedDocument.vk_id == vk_id)
        )
        return result.scalars().all()

    async def get_by_candidate(
        self, db: AsyncSession, candidate_id: UUID
    ) -> Sequence[GeneratedDocument]:
        result = await db.execute(
            select(GeneratedDocument).where(
                GeneratedDocument.candidate_id == candidate_id
            )
        )
        return result.scalars().all()


class PersonDocumentCRUD(BaseCRUD[PersonDocument]):
    async def get_by_person(
        self, db: AsyncSession, person_id: UUID
    ) -> Sequence[PersonDocument]:
        result = await db.execute(
            select(PersonDocument).where(PersonDocument.person_id == person_id)
        )
        return result.scalars().all()

    async def get_by_imported_user(
        self, db: AsyncSession, user_id: UUID
    ) -> Sequence[PersonDocument]:
        result = await db.execute(
            select(PersonDocument).where(PersonDocument.imported_by_user_id == user_id)
        )
        return result.scalars().all()


file_asset_crud = FileAssetCRUD(FileAsset)
sharepoint_import_crud = SharepointImportCRUD(SharepointImport)
document_template_crud = DocumentTemplateCRUD(DocumentTemplate)
generated_document_crud = GeneratedDocumentCRUD(GeneratedDocument)
person_document_crud = PersonDocumentCRUD(PersonDocument)
