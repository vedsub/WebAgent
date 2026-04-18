from pydantic_settings import BaseSettings
from pydantic import field_validator


PLANT_LIST: list[str] = [
    "Bhilai Steel Plant",
    "Durgapur Steel Plant",
    "Rourkela Steel Plant",
    "Bokaro Steel Plant",
    "IISCO Steel Plant",
    "Central Marketing Organisation (CMO)",
    "Raw Materials Division (RMD)",
    "Alloy Steels Plant",
    "Salem Steel Plant",
    "Visvesvaraya Iron & Steel Plant",
    "Chandrapur FerroAlloys Plant (CFP)",
    "SAIL REFRACTORY UNIT",
    "Corporate Office",
    "Research & Development Centre for Iron & Steel (RDCIS)",
    "SAIL Safety Organisation (SSO)",
    "Centre for Engineering & Technology (CET)",
    "Management Training Institute (MTI)",
    "SAIL GROWTH WORKS KULTI (SGW)",
    "Environment Management Division (EMD)",
    "Logistics and Infrastructure",
    "Collieries Division",
    "Central Coal Supply Organisation",
    "Growth Division",
    "SAIL Refractory Company Limited (SRCL)",
    "International Coal Ventures Pvt. Ltd.",
]


class Config(BaseSettings):
    BROWSERBASE_API_KEY: str
    BROWSERBASE_PROJECT_ID: str
    OPENAI_API_KEY: str
    TARGET_URL: str = "https://sailtenders.co.in"
    OUTPUT_PATH: str = "output/sail_tenders_output.json"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @field_validator("BROWSERBASE_API_KEY", "BROWSERBASE_PROJECT_ID", "OPENAI_API_KEY")
    @classmethod
    def must_not_be_empty(cls, v: str, info) -> str:
        if not v or not v.strip():
            raise ValueError(f"{info.field_name} must be a non-empty string")
        return v
