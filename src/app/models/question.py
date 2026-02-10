"""
Questions table — survey questions managed by admins.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Optional, List

from sqlmodel import Field, SQLModel, Column
from sqlalchemy import Text


class Question(SQLModel, table=True):
    __tablename__ = "questions"

    id: Optional[int] = Field(default=None, primary_key=True)
    question: str
    is_active: bool = Field(default=True)
    # type: "yes/no", "text", "multiple_choice"
    type: str = Field(default="text")
    allows_for_audio: bool = Field(default=True)
    # Stored as JSON string; None for non-multiple-choice questions
    options_json: Optional[str] = Field(default=None, sa_column=Column("options", Text))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # ------------------------------------------------------------------
    # Convenience properties for options list (not persisted as a column)
    # ------------------------------------------------------------------
    @property
    def options(self) -> Optional[List[str]]:
        if self.options_json is None:
            return None
        try:
            return json.loads(self.options_json)
        except (json.JSONDecodeError, TypeError):
            return None

    @options.setter
    def options(self, value: Optional[List[str]]) -> None:
        self.options_json = json.dumps(value) if value is not None else None
