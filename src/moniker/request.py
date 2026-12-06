"""Request definitions for the Moniker API."""

from pydantic import BaseModel, ConfigDict

from moniker.domain import NonEmptyString, Source


class NameCreate(BaseModel):
    """Request to create a catalogue name."""

    model_config = ConfigDict(frozen=True)

    value: NonEmptyString
    sources: list[Source] = []
    description: str | None = None
    tags: list[NonEmptyString] = []
    enabled: bool = True

    def __post_init__(self) -> None:
        """Model post-init hook.

        Actions:
          - De-duplicate sources and tags.
        """
        self.sources = list(set(self.sources))
        self.tags = list(set(self.tags))


class NameUpdate(BaseModel):
    """Request to update a catalogue name."""

    model_config = ConfigDict(frozen=True)

    value: NonEmptyString | None = None
    sources: list[Source] = []
    description: str | None = None
    tags: list[NonEmptyString] = []
    enabled: bool | None = None

    def __post_init__(self) -> None:
        """Model post-init hook.

        Actions:
          - De-duplicate sources and tags.
        """
        self.sources = list(set(self.sources))
        self.tags = list(set(self.tags))


class AssignmentRequest(BaseModel):
    """Request to assign or reserve a name."""

    model_config = ConfigDict(frozen=True)

    assigned_to: NonEmptyString
