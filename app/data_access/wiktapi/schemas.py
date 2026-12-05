from pydantic import BaseModel, ConfigDict, Field


class WiktApiExample(BaseModel):
    model_config = ConfigDict(extra='ignore')

    text: str | None = None


class WiktApiSense(BaseModel):
    model_config = ConfigDict(extra='ignore')

    glosses: list[str] = Field(default_factory=list)
    examples: list[WiktApiExample] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class WiktApiForm(BaseModel):
    model_config = ConfigDict(extra='ignore')

    form: str
    tags: list[str] = Field(default_factory=list)


class WiktApiEntry(BaseModel):
    model_config = ConfigDict(extra='ignore')

    word: str | None = None
    lang_code: str | None = None
    pos: str | None = None
    senses: list[WiktApiSense] = Field(default_factory=list)
    forms: list[WiktApiForm] = Field(default_factory=list)


class WiktApiWordResponse(BaseModel):
    model_config = ConfigDict(extra='ignore')

    word: str
    entries: list[WiktApiEntry] = Field(default_factory=list)
