from pydantic import BaseModel


class EnrollIn(BaseModel):
    courseId: str
    sectionNumber: int


class CatalogCourseIn(BaseModel):
    courseId: str
