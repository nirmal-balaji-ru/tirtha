import os
import time
import uuid
import logging
from typing import Optional, Dict, Any
from urllib.parse import quote
import jwt
import requests

from app.schemas.auth import (
    AuthSignUpRequest,
    AuthLoginRequest,
    AuthMagicLinkRequest,
    AuthUserProfile,
    AuthResponse,
)

logger = logging.getLogger("supabase_auth")

LOCAL_PREVIEW_SECRET = os.environ.get("TIRTHA_AUTH_SECRET", "tirtha-local-preview-secret-key-2026")
_PREVIEW_USERS: Dict[str, Dict[str, Any]] = {}
_REVOKED_PREVIEW_TOKENS: set[str] = set()


def _get_supabase_config() -> tuple[str, str]:
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = (
        os.environ.get("SUPABASE_ANON_KEY")
        or os.environ.get("SUPABASE_KEY")
        or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        or ""
    ).strip()
    return url, key


def is_supabase_auth_configured() -> bool:
    url, key = _get_supabase_config()
    return bool(url and key and "your-project-ref" not in url)


def get_auth_status(redirect_to: Optional[str] = None) -> Dict[str, Any]:
    url, _ = _get_supabase_config()
    configured = is_supabase_auth_configured()
    google_url = None
    if configured:
        dest = redirect_to or "http://127.0.0.1:8000/"
        google_url = f"{url}/auth/v1/authorize?provider=google&redirect_to={quote(dest, safe='')}"
    return {
        "supabase_configured": configured,
        "mode": "supabase" if configured else "local_preview",
        "google_oauth_url": google_url,
        "supported_methods": ["email_password", "magic_link_otp", "google_oauth"],
    }


def _build_profile_from_supabase_user(user_obj: Dict[str, Any], fallback_role: str = "artisan") -> AuthUserProfile:
    meta = user_obj.get("user_metadata") or {}
    role = meta.get("role") or fallback_role
    return AuthUserProfile(
        id=str(user_obj.get("id", "")),
        email=user_obj.get("email") or "",
        full_name=meta.get("full_name") or (user_obj.get("email") or "TIRTHA User").split("@")[0],
        role=role,
        is_deaf_artisan=bool(meta.get("is_deaf_artisan") or role == "hearassist_artisan"),
        craft_category=meta.get("craft_category"),
        mode="supabase",
    )


def _issue_preview_token(profile: AuthUserProfile) -> str:
    payload = profile.model_dump()
    payload["iss"] = "tirtha-local-preview"
    payload["typ"] = "preview_access"
    payload["jti"] = uuid.uuid4().hex
    payload["exp"] = int(time.time()) + 86400
    return jwt.encode(payload, LOCAL_PREVIEW_SECRET, algorithm="HS256")


def signup_user(req: AuthSignUpRequest) -> AuthResponse:
    is_deaf = req.role == "hearassist_artisan"
    if is_supabase_auth_configured():
        url, key = _get_supabase_config()
        headers = {"apikey": key, "Content-Type": "application/json"}
        payload = {
            "email": req.email.strip(),
            "password": req.password,
            "data": {
                "full_name": req.full_name.strip(),
                "role": req.role,
                "is_deaf_artisan": is_deaf,
                "craft_category": req.craft_category,
            },
        }
        try:
            res = requests.post(f"{url}/auth/v1/signup", headers=headers, json=payload, timeout=10)
            body = res.json() if res.content else {}
            if res.status_code in (200, 201):
                user_obj = body.get("user") or body
                access_token = body.get("access_token")
                profile = _build_profile_from_supabase_user(user_obj, fallback_role=req.role)
                return AuthResponse(
                    success=True,
                    message="Account created via Supabase Auth." if access_token else "Check your email to confirm your Supabase account.",
                    mode="supabase",
                    access_token=access_token,
                    refresh_token=body.get("refresh_token"),
                    user=profile,
                    requires_email_confirmation=not bool(access_token),
                )
            err_msg = body.get("msg") or body.get("error_description") or body.get("message") or f"HTTP {res.status_code}"
            return AuthResponse(success=False, message=err_msg, mode="supabase")
        except Exception as e:
            logger.warning(f"Supabase signup error: {e}")
            return AuthResponse(success=False, message=f"Supabase connection error: {e}", mode="supabase")

    # Local preview fallback when .env Supabase keys are not yet configured
    email_norm = req.email.strip().lower()
    profile = AuthUserProfile(
        id=f"preview_{uuid.uuid5(uuid.NAMESPACE_DNS, email_norm).hex[:10]}",
        email=email_norm,
        full_name=req.full_name.strip(),
        role=req.role,
        is_deaf_artisan=is_deaf,
        craft_category=req.craft_category,
        mode="local_preview",
    )
    _PREVIEW_USERS[email_norm] = {"password": req.password, "profile": profile}
    return AuthResponse(
        success=True,
        message="Signed up in Local Preview mode (add SUPABASE_URL & SUPABASE_ANON_KEY to .env for live Supabase).",
        mode="local_preview",
        access_token=_issue_preview_token(profile),
        user=profile,
    )


def login_user(req: AuthLoginRequest) -> AuthResponse:
    if is_supabase_auth_configured():
        url, key = _get_supabase_config()
        headers = {"apikey": key, "Content-Type": "application/json"}
        payload = {"email": req.email.strip(), "password": req.password}
        try:
            res = requests.post(
                f"{url}/auth/v1/token?grant_type=password",
                headers=headers,
                json=payload,
                timeout=10,
            )
            body = res.json() if res.content else {}
            if res.status_code == 200 and body.get("access_token"):
                profile = _build_profile_from_supabase_user(body.get("user") or {})
                return AuthResponse(
                    success=True,
                    message="Signed in via Supabase Auth.",
                    mode="supabase",
                    access_token=body.get("access_token"),
                    refresh_token=body.get("refresh_token"),
                    user=profile,
                )
            err_msg = body.get("error_description") or body.get("msg") or "Invalid email or password."
            return AuthResponse(success=False, message=err_msg, mode="supabase")
        except Exception as e:
            logger.warning(f"Supabase login error: {e}")
            return AuthResponse(success=False, message=f"Supabase connection error: {e}", mode="supabase")

    # Local preview fallback
    email_norm = req.email.strip().lower()
    existing = _PREVIEW_USERS.get(email_norm)
    if existing:
        if existing["password"] != req.password:
            return AuthResponse(success=False, message="Invalid email or password.", mode="local_preview")
        profile = existing["profile"]
    else:
        profile = AuthUserProfile(
            id=f"preview_{uuid.uuid5(uuid.NAMESPACE_DNS, email_norm).hex[:10]}",
            email=email_norm,
            full_name=email_norm.split("@")[0].title(),
            role="artisan",
            is_deaf_artisan=False,
            mode="local_preview",
        )
    return AuthResponse(
        success=True,
        message="Signed in using Local Preview mode.",
        mode="local_preview",
        access_token=_issue_preview_token(profile),
        user=profile,
    )


def send_magic_link(req: AuthMagicLinkRequest) -> AuthResponse:
    if is_supabase_auth_configured():
        url, key = _get_supabase_config()
        headers = {"apikey": key, "Content-Type": "application/json"}
        payload: Dict[str, Any] = {"email": req.email.strip()}
        if req.redirect_to:
            payload["options"] = {"email_redirect_to": req.redirect_to}
        try:
            res = requests.post(f"{url}/auth/v1/otp", headers=headers, json=payload, timeout=10)
            if res.status_code in (200, 201):
                return AuthResponse(
                    success=True,
                    message=f"Magic login link sent to {req.email.strip()}.",
                    mode="supabase",
                )
            body = res.json() if res.content else {}
            return AuthResponse(
                success=False,
                message=body.get("msg") or f"Failed to send magic link (HTTP {res.status_code}).",
                mode="supabase",
            )
        except Exception as e:
            return AuthResponse(success=False, message=f"Supabase OTP error: {e}", mode="supabase")

    return AuthResponse(
        success=False,
        message="Magic Link requires SUPABASE_URL and SUPABASE_ANON_KEY in .env. Use Email + Password for Local Preview.",
        mode="local_preview",
    )


def get_current_user(access_token: str) -> Optional[AuthUserProfile]:
    if not access_token:
        return None
    if is_supabase_auth_configured():
        url, key = _get_supabase_config()
        headers = {"apikey": key, "Authorization": f"Bearer {access_token}"}
        try:
            res = requests.get(f"{url}/auth/v1/user", headers=headers, timeout=8)
            if res.status_code == 200:
                return _build_profile_from_supabase_user(res.json())
        except Exception as e:
            logger.warning(f"Supabase token verification failed: {e}")
        return None

    if access_token in _REVOKED_PREVIEW_TOKENS:
        return None

    try:
        decoded = jwt.decode(
            access_token,
            LOCAL_PREVIEW_SECRET,
            algorithms=["HS256"],
            issuer="tirtha-local-preview",
        )
        if decoded.get("typ") != "preview_access":
            return None
        for claim in ("exp", "iss", "typ", "jti"):
            decoded.pop(claim, None)
        return AuthUserProfile(**decoded)
    except Exception:
        return None


def logout_user(access_token: Optional[str] = None) -> Dict[str, Any]:
    if access_token:
        _REVOKED_PREVIEW_TOKENS.add(access_token)
    if access_token and is_supabase_auth_configured():
        url, key = _get_supabase_config()
        headers = {"apikey": key, "Authorization": f"Bearer {access_token}"}
        try:
            requests.post(f"{url}/auth/v1/logout", headers=headers, timeout=6)
        except Exception:
            pass
    return {"success": True, "message": "Signed out."}
