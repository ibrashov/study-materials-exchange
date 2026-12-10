from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Trimmed = lambda maximum: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=maximum)]

class AdminUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    full_name: str
    email: str
    role: Literal['student', 'admin']
    is_active: bool

class AdminUserList(BaseModel):
    items: list[AdminUser]
    total: int
    limit: int
    offset: int

class UserChange(BaseModel):
    model_config = ConfigDict(extra='forbid')
    role: Literal['student', 'admin'] | None = None
    is_active: bool | None = None

    @model_validator(mode='after')
    def require_a_change(self):
        if self.role is None and self.is_active is None:
            raise ValueError('Provide role or is_active')
        return self

class CategoryCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    category_name: Trimmed(100)
    description: Trimmed(500) | None = None

class CourseCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    course_name: Trimmed(150)
    course_code: Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=30)]
    description: Trimmed(500) | None = None

class TaxonomyChange(BaseModel):
    """Partial update: send only the fields that change. Names and codes cannot be cleared."""
    model_config = ConfigDict(extra='forbid')
    _required: tuple[str, ...] = ()

    @model_validator(mode='after')
    def require_a_change(self):
        if not self.model_fields_set:
            raise ValueError('Provide at least one field to change')
        if any(name in self.model_fields_set and getattr(self, name) is None for name in self._required):
            raise ValueError('Names and codes cannot be empty')
        return self

class CategoryUpdate(TaxonomyChange):
    _required = ('category_name',)
    category_name: Trimmed(100) | None = None
    description: Trimmed(500) | None = None

class CourseUpdate(TaxonomyChange):
    _required = ('course_name', 'course_code')
    course_name: Trimmed(150) | None = None
    course_code: Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=30)] | None = None
    description: Trimmed(500) | None = None

class CourseReportRow(BaseModel):
    course_id: int
    course_name: str
    course_code: str
    material_count: int

class CourseReport(BaseModel):
    items: list[CourseReportRow]

class DownloadReportRow(BaseModel):
    material_id: int
    title: str
    course_name: str
    download_count: int

class DownloadReport(BaseModel):
    items: list[DownloadReportRow]
    total_downloads: int

class StorageCheck(BaseModel):
    orphan_files: int
    partial_files: int
    missing_files: int

class BackupItem(BaseModel):
    name: str
    created_at: str | None
    alembic_revision: str | None
    tables: dict[str, int]
    files: int
    verified: bool

class BackupScheduleStatus(BaseModel):
    enabled: bool
    interval_hours: int
    hour_utc: int
    keep: int
    storage_backend: str
    supported: bool
    last_run_at: str | None
    next_run_at: str | None
    last_status: str
    last_backup_name: str | None
    last_error: str | None

class BackupListResponse(BaseModel):
    schedule: BackupScheduleStatus
    items: list[BackupItem]

class BackupScheduleUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    enabled: bool | None = None
    interval_hours: int | None = Field(default=None, ge=1, le=720)
    hour_utc: int | None = Field(default=None, ge=0, le=23)
    keep: int | None = Field(default=None, ge=1, le=365)
