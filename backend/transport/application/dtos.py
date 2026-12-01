from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

@dataclass
class CreateUserDTO:
    username: str
    email: str = ""
    password: str = ""
    first_name: str = ""
    last_name: str = ""
    department: str = ""
    cost_center: str = ""
    role: str = "SOLICITANTE"

@dataclass
class UpdateUserDTO:
    user_id: int
    username: Optional[str] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department: Optional[str] = None
    cost_center: Optional[str] = None
    role: Optional[str] = None
    password: Optional[str] = None

@dataclass
class SendEmailDTO:
    request_id: int
    email_to: str
    email_cc: Optional[str] = None
    email_notes: str = ""
