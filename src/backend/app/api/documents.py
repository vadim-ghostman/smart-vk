from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.document import (
    SharePointImportRequest,
    SharePointImportResponse,
    PersonDocumentResponse,
)
from app.crud.person import person_crud
from app.crud.document import person_document_crud
from app.utils.auth import require_any_role
from app.utils.sharepoint import sharepoint_client
from app.models.iam import UserAccount
from app.core.config import settings

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/import-sharepoint", response_model=SharePointImportResponse)
async def import_sharepoint_documents(
    import_data: SharePointImportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Import documents from SharePoint for a person (admin only)
    
    The endpoint will:
    1. Find or create a person based on first name and last name
    2. Download all documents from SharePoint folder "Shared Documents/{first_name} {last_name}"
    3. Store documents in local storage
    4. Save document metadata in the database
    """
    # Construct person name
    person_name = f"{import_data.first_name} {import_data.last_name}"
    
    # Find person by name (we search by first_name and last_name)
    # First, try to find existing person
    from sqlalchemy import select
    result = await db.execute(
        select(person_crud.model).where(
            person_crud.model.first_name == import_data.first_name,
            person_crud.model.last_name == import_data.last_name,
        )
    )
    person = result.scalar_one_or_none()
    
    # Create person if doesn't exist
    if not person:
        person = await person_crud.create(
            db,
            {
                "first_name": import_data.first_name,
                "last_name": import_data.last_name,
            },
        )
    
    # Construct SharePoint folder path
    # Format: "Shared Documents/FirstName LastName"
    sharepoint_folder = f"Shared Documents/{person_name}"
    
    # Create local storage folder name (sanitized)
    person_folder_name = f"{import_data.first_name}_{import_data.last_name}".replace(" ", "_")
    
    try:
        # Download documents from SharePoint
        downloaded_files = sharepoint_client.download_folder(
            folder_path=sharepoint_folder,
            local_base_path=settings.storage_base_path,
            person_folder_name=person_folder_name,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download documents from SharePoint: {str(e)}",
        )
    
    # Save documents to database
    created_documents = []
    for file_info in downloaded_files:
        doc_data = {
            "person_id": person.id,
            "file_name": file_info["file_name"],
            "storage_path": file_info["relative_path"],
            "mime_type": file_info.get("mime_type"),
            "size_bytes": file_info.get("size_bytes"),
            "sharepoint_url": file_info.get("sharepoint_url"),
            "imported_by_user_id": current_user.id,
        }
        
        document = await person_document_crud.create(db, doc_data)
        created_documents.append(document)
    
    # Return response
    return SharePointImportResponse(
        person_id=person.id,
        person_name=person_name,
        documents_imported=len(created_documents),
        documents=[PersonDocumentResponse.model_validate(doc) for doc in created_documents],
    )


@router.get("/person/{person_id}", response_model=list[PersonDocumentResponse])
async def get_person_documents(
    person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Get all documents for a person
    """
    documents = await person_document_crud.get_by_person(db, person_id)
    return [PersonDocumentResponse.model_validate(doc) for doc in documents]


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_person_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete a person document
    """
    document = await person_document_crud.get(db, document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # TODO: Also delete the physical file from storage
    import os
    full_path = os.path.join(settings.storage_base_path, document.storage_path)
    if os.path.exists(full_path):
        os.remove(full_path)
    
    await person_document_crud.remove(db, document_id)
