from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class McqPayload(BaseModel):
    type: Literal["mcq"] = "mcq"
    prompt: str
    choices: list[str]
    correctIndex: int = Field(ge=0)
    explanation: str | None = None

    @field_validator("choices")
    @classmethod
    def min_choices(cls, v: list[str]) -> list[str]:
        if len(v) < 2:
            raise ValueError("At least two choices required")
        return v

    @model_validator(mode="after")
    def index_in_range(self):
        if self.correctIndex >= len(self.choices):
            raise ValueError("correctIndex out of range")
        return self


class HiddenTest(BaseModel):
    name: str | None = None
    assertion: str


class PythonTestHarness(BaseModel):
    hiddenTests: list[HiddenTest]
    timeoutSeconds: float = Field(default=5.0, ge=0.5, le=30)


class PythonCodePayload(BaseModel):
    type: Literal["python_code"] = "python_code"
    prompt: str
    starterCode: str = ""
    runtimeProfile: str = "default"
    testHarness: PythonTestHarness


class McqAnswer(BaseModel):
    selectedIndex: int = Field(ge=0)


class PythonCodeAnswer(BaseModel):
    code: str


class GradeResult(BaseModel):
    correct: bool
    score: float = Field(ge=0.0, le=1.0)
    feedback: str | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
