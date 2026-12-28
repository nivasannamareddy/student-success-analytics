"""Pydantic request/response models for the FastAPI service."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

Scenario = Literal["early_stage", "later_stage"]


class StudentFeaturesEarly(BaseModel):
    school: Literal["GP", "MS"]
    sex: Literal["F", "M"]
    age: int = Field(ge=15, le=22)
    address: Literal["U", "R"]
    famsize: Literal["LE3", "GT3"]
    Pstatus: Literal["T", "A"]
    Medu: int = Field(ge=0, le=4)
    Fedu: int = Field(ge=0, le=4)
    Mjob: Literal["teacher", "health", "services", "at_home", "other"]
    Fjob: Literal["teacher", "health", "services", "at_home", "other"]
    reason: Literal["home", "reputation", "course", "other"]
    guardian: Literal["mother", "father", "other"]
    traveltime: int = Field(ge=1, le=4)
    studytime: int = Field(ge=1, le=4)
    failures: int = Field(ge=0, le=4)
    schoolsup: Literal["yes", "no"]
    famsup: Literal["yes", "no"]
    paid: Literal["yes", "no"]
    activities: Literal["yes", "no"]
    nursery: Literal["yes", "no"]
    higher: Literal["yes", "no"]
    internet: Literal["yes", "no"]
    romantic: Literal["yes", "no"]
    famrel: int = Field(ge=1, le=5)
    freetime: int = Field(ge=1, le=5)
    goout: int = Field(ge=1, le=5)
    Dalc: int = Field(ge=1, le=5)
    Walc: int = Field(ge=1, le=5)
    health: int = Field(ge=1, le=5)
    absences: int = Field(ge=0, le=93)
    subject: Literal["math", "portuguese"]

    model_config = {
        "json_schema_extra": {
            "example": {
                "school": "GP", "sex": "F", "age": 16, "address": "U", "famsize": "GT3",
                "Pstatus": "T", "Medu": 3, "Fedu": 2, "Mjob": "services", "Fjob": "other",
                "reason": "course", "guardian": "mother", "traveltime": 1, "studytime": 2,
                "failures": 0, "schoolsup": "no", "famsup": "yes", "paid": "no",
                "activities": "yes", "nursery": "yes", "higher": "yes", "internet": "yes",
                "romantic": "no", "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1,
                "Walc": 2, "health": 4, "absences": 4, "subject": "math",
            }
        }
    }


class StudentFeaturesLater(StudentFeaturesEarly):
    G1: int = Field(ge=0, le=20)
    G2: int = Field(ge=0, le=20)


class PredictionRequest(BaseModel):
    scenario: Scenario
    student: dict

    @field_validator("student")
    @classmethod
    def validate_student_schema(cls, value, info):
        scenario = info.data.get("scenario")
        model_cls = StudentFeaturesLater if scenario == "later_stage" else StudentFeaturesEarly
        validated = model_cls(**value)
        return validated.model_dump()


class PredictionResponse(BaseModel):
    scenario: Scenario
    probability_at_risk: float
    predicted_at_risk: int
    support_priority: str
    suggested_support_options: list[str]
    disclaimer: str = (
        "This prediction is a decision-support estimate based on historical "
        "statistical patterns. It is not a diagnosis, a dropout confirmation, "
        "or an automated decision, and should be reviewed by school staff "
        "before any action is taken."
    )


class BatchPredictionSummary(BaseModel):
    scenario: Scenario
    n_records: int
    n_predicted_at_risk: int
    mean_probability_at_risk: float


class HealthResponse(BaseModel):
    status: str
    database_connected: bool


class ModelInfoResponse(BaseModel):
    scenario: Scenario
    model_name: str
    version_tag: str
    cv_pr_auc: float | None = None
    test_pr_auc: float | None = None
