from pydantic import BaseModel


class FaceConsentResponse(BaseModel):
    consent_given: bool
    consent_version: str


class FaceStatusResponse(BaseModel):
    registered: bool
    status: str
    sample_count: int
    consent_given: bool


class FaceRegistrationResponse(BaseModel):
    success: bool
    message: str
    sample_count: int
    status: str


class FaceWithdrawalResponse(BaseModel):
    success: bool
    message: str


class FaceChallengeResponse(BaseModel):
    challenge_id: str
    action: str
    instruction: str
    expires_in_seconds: int