from fastapi import Header, HTTPException

UPLOADERS = {"admin", "support-team", "trainer", "editor"}

def get_current_user(x_sso_user: str = Header(None)):
    if not x_sso_user:
        raise HTTPException(status_code=401, detail="No SSO user detected")
    return x_sso_user

def allow_upload(user: str):
    return user in UPLOADERS
