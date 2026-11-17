from enum import StrEnum


class Importance(StrEnum):
    """How strongly a job offer asks for a skill; the tailoring algorithm weighs must above nice."""

    MUST = "must"
    NICE = "nice"
