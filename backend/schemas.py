from pydantic import BaseModel, EmailStr, ConfigDict, Field
from typing import List, Optional, Any, Dict
from datetime import datetime, date
import enum

# --- ENUMS ---

class LeadSource(str, enum.Enum):
    FACEBOOK = "facebook"
    WHATSAPP = "whatsapp"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    WEB = "web"
    OTHER = "other"

class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    IN_PROCESS = "in_process"
    CREDIT_STUDY = "credit_study"
    APPROVALS = "approvals"
    RESERVED = "reserved"
    PREPARATION = "preparation"
    LOST = "lost"
    SOLD = "sold"

class VehicleStatus(str, enum.Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    SOLD = "sold"

class SaleStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

# --- BASE SCHEMAS ---

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    role_id: int
    company_id: Optional[int] = None
    auto_assign_leads: Optional[bool] = False
    lead_reassignment_enabled: Optional[bool] = False
    advisor_tracking_enabled: Optional[bool] = False
    tracked_advisor_ids: List[int] = []
    ecard_enabled: Optional[bool] = False
    ecard_slug: Optional[str] = None
    ecard_photo_url: Optional[str] = None
    ecard_position: Optional[str] = None
    ecard_display_email: Optional[str] = None
    ecard_display_phone: Optional[str] = None
    ecard_headline: Optional[str] = None
    ecard_headline_highlight: Optional[str] = None
    ecard_subheadline: Optional[str] = None
    ecard_visit_title: Optional[str] = None
    ecard_visit_text: Optional[str] = None
    ecard_footer_label_1: Optional[str] = None
    ecard_footer_label_2: Optional[str] = None
    ecard_footer_label_3: Optional[str] = None
    ecard_show_instagram: Optional[bool] = False
    ecard_instagram_url: Optional[str] = None
    ecard_show_facebook: Optional[bool] = False
    ecard_facebook_url: Optional[str] = None
    ecard_show_tiktok: Optional[bool] = False
    ecard_tiktok_url: Optional[str] = None
    ecard_show_whatsapp: Optional[bool] = True
    ecard_whatsapp_url: Optional[str] = None
    ecard_header_color: Optional[str] = None
    ecard_header_text_color: Optional[str] = None
    ecard_card_color: Optional[str] = None
    ecard_text_color: Optional[str] = None
    ecard_accent_color: Optional[str] = None
    commission_percentage: Optional[float] = 0.0
    base_salary: Optional[int] = None
    payment_dates: Optional[str] = None

class UserCreate(UserBase):
    password: str

class RoleBase(BaseModel):
    label: str
    name: Optional[str] = None
    permissions: List[str] = []
    menu_order: List[str] = []
    auto_assign_leads: Optional[bool] = False
    assignable_role_ids: List[int] = []
    advisor_tracking_enabled: Optional[bool] = False
    tracked_advisor_ids: List[int] = []
    company_id: Optional[int] = None
    is_system: Optional[bool] = False
    base_role_name: Optional[str] = None

class RoleCreate(BaseModel):
    label: str
    permissions: List[str] = []
    menu_order: List[str] = []
    auto_assign_leads: Optional[bool] = False
    assignable_role_ids: List[int] = []
    advisor_tracking_enabled: Optional[bool] = False
    tracked_advisor_ids: List[int] = []

class RoleUpdate(BaseModel):
    label: Optional[str] = None
    permissions: Optional[List[str]] = None
    menu_order: Optional[List[str]] = None
    auto_assign_leads: Optional[bool] = None
    assignable_role_ids: Optional[List[int]] = None
    advisor_tracking_enabled: Optional[bool] = None
    tracked_advisor_ids: Optional[List[int]] = None

class Role(RoleBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    role_id: Optional[int] = None
    company_id: Optional[int] = None
    is_active: Optional[int] = None
    auto_assign_leads: Optional[bool] = None
    lead_reassignment_enabled: Optional[bool] = None
    advisor_tracking_enabled: Optional[bool] = None
    tracked_advisor_ids: Optional[List[int]] = None
    ecard_enabled: Optional[bool] = None
    ecard_slug: Optional[str] = None
    ecard_photo_url: Optional[str] = None
    ecard_position: Optional[str] = None
    ecard_display_email: Optional[str] = None
    ecard_display_phone: Optional[str] = None
    ecard_headline: Optional[str] = None
    ecard_headline_highlight: Optional[str] = None
    ecard_subheadline: Optional[str] = None
    ecard_visit_title: Optional[str] = None
    ecard_visit_text: Optional[str] = None
    ecard_footer_label_1: Optional[str] = None
    ecard_footer_label_2: Optional[str] = None
    ecard_footer_label_3: Optional[str] = None
    ecard_show_instagram: Optional[bool] = None
    ecard_instagram_url: Optional[str] = None
    ecard_show_facebook: Optional[bool] = None
    ecard_facebook_url: Optional[str] = None
    ecard_show_tiktok: Optional[bool] = None
    ecard_tiktok_url: Optional[str] = None
    ecard_show_whatsapp: Optional[bool] = None
    ecard_whatsapp_url: Optional[str] = None
    ecard_header_color: Optional[str] = None
    ecard_header_text_color: Optional[str] = None
    ecard_card_color: Optional[str] = None
    ecard_text_color: Optional[str] = None
    ecard_accent_color: Optional[str] = None
    commission_percentage: Optional[float] = None
    base_salary: Optional[int] = None
    payment_dates: Optional[str] = None

class UserDisableRequest(BaseModel):
    reassign_leads_to_user_id: Optional[int] = None


class UserLeadRedistributeResponse(BaseModel):
    status: str
    message: str
    redistributed_leads: int
    recipient_users: int


class UserLeadSupervisionClearResponse(BaseModel):
    status: str
    message: str
    removed_supervisions: int

class UserCompany(BaseModel):
    id: int
    name: str
    public_domain: Optional[str] = None
    website_url: Optional[str] = None
    logo_url: Optional[str] = None
    contact_address: Optional[str] = None
    contact_phone: Optional[str] = None
    social_instagram: Optional[str] = None
    social_tiktok: Optional[str] = None
    social_facebook: Optional[str] = None
    primary_color: Optional[str] = "#000000"
    secondary_color: Optional[str] = "#ffffff"
    crm_header_color: Optional[str] = None
    crm_header_text_color: Optional[str] = None
    crm_sidebar_color: Optional[str] = None
    crm_sidebar_text_color: Optional[str] = None
    crm_body_color: Optional[str] = None
    crm_body_text_color: Optional[str] = None
    public_header_color: Optional[str] = None
    public_header_text_color: Optional[str] = None
    public_body_color: Optional[str] = None
    public_body_text_color: Optional[str] = None
    max_users: Optional[int] = None
    max_leads: Optional[int] = None
    max_active_accounts: Optional[int] = None
    license_start_date: Optional[date] = None
    license_end_date: Optional[date] = None
    enabled_modules: List[str] = Field(default_factory=list)
    public_credit_requires_email_validation: bool = True

    model_config = ConfigDict(from_attributes=True)

class User(UserBase):
    id: int
    created_at: Optional[datetime] = None
    role: Optional[Role] = None
    company: Optional[UserCompany] = None
    last_active: Optional[datetime] = None
    is_active: Optional[int] = 1
    is_online: Optional[bool] = False
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)

class UserList(BaseModel):
    items: List[User]
    total: int


class PublicTeamCardCompany(BaseModel):
    name: str
    logo_url: Optional[str] = None
    contact_address: Optional[str] = None
    contact_phone: Optional[str] = None
    primary_color: Optional[str] = "#2563eb"
    secondary_color: Optional[str] = "#0f172a"


class PublicTeamCard(BaseModel):
    full_name: str
    email: EmailStr
    display_email: Optional[str] = None
    display_phone: Optional[str] = None
    position: Optional[str] = None
    photo_url: Optional[str] = None
    headline: Optional[str] = None
    headline_highlight: Optional[str] = None
    subheadline: Optional[str] = None
    visit_title: Optional[str] = None
    visit_text: Optional[str] = None
    footer_labels: List[str] = Field(default_factory=list)
    socials: Dict[str, str] = Field(default_factory=dict)
    header_color: Optional[str] = None
    header_text_color: Optional[str] = None
    card_color: Optional[str] = None
    text_color: Optional[str] = None
    accent_color: Optional[str] = None
    company: PublicTeamCardCompany

class Token(BaseModel):
    access_token: str
    token_type: str
    license_status: Optional[str] = None
    license_notice: Optional[str] = None
    license_days_remaining: Optional[int] = None

class TokenData(BaseModel):
    username: Optional[str] = None

# --- COMPANY ---

class CompanyBase(BaseModel):
    name: str
    public_domain: Optional[str] = None
    public_domains: List[str] = Field(default_factory=list)
    website_url: Optional[str] = None
    logo_url: Optional[str] = None
    contact_address: Optional[str] = None
    contact_phone: Optional[str] = None
    social_instagram: Optional[str] = None
    social_tiktok: Optional[str] = None
    social_facebook: Optional[str] = None
    primary_color: Optional[str] = "#000000"
    secondary_color: Optional[str] = "#ffffff"
    crm_header_color: Optional[str] = None
    crm_header_text_color: Optional[str] = None
    crm_sidebar_color: Optional[str] = None
    crm_sidebar_text_color: Optional[str] = None
    crm_body_color: Optional[str] = None
    crm_body_text_color: Optional[str] = None
    public_header_color: Optional[str] = None
    public_header_text_color: Optional[str] = None
    public_body_color: Optional[str] = None
    public_body_text_color: Optional[str] = None
    max_users: Optional[int] = None
    max_leads: Optional[int] = None
    max_active_accounts: Optional[int] = None
    license_start_date: Optional[date] = None
    license_end_date: Optional[date] = None
    enabled_modules: List[str] = Field(default_factory=list)
    public_credit_requires_email_validation: bool = True

class CompanyCreate(CompanyBase):
    pass

class Company(CompanyBase):
    id: int
    finance_password_configured: bool = False

    model_config = ConfigDict(from_attributes=True)

class CompanyList(BaseModel):
    items: List[Company]
    total: int


class FinancePasswordUpdate(BaseModel):
    password: str = Field(min_length=8, max_length=128)


class FinanceUnlockRequest(BaseModel):
    password: str = Field(min_length=1, max_length=128)


class PublicCompanyContext(BaseModel):
    id: Optional[int] = None
    name: str
    public_domain: Optional[str] = None
    public_domains: List[str] = Field(default_factory=list)
    website_url: Optional[str] = None
    logo_url: Optional[str] = None
    contact_address: Optional[str] = None
    contact_phone: Optional[str] = None
    social_instagram: Optional[str] = None
    social_tiktok: Optional[str] = None
    social_facebook: Optional[str] = None
    primary_color: str = "#000000"
    secondary_color: str = "#ffffff"
    crm_header_color: Optional[str] = None
    crm_header_text_color: Optional[str] = None
    crm_sidebar_color: Optional[str] = None
    crm_sidebar_text_color: Optional[str] = None
    crm_body_color: Optional[str] = None
    crm_body_text_color: Optional[str] = None
    public_header_color: Optional[str] = None
    public_header_text_color: Optional[str] = None
    public_body_color: Optional[str] = None
    public_body_text_color: Optional[str] = None
    enabled_modules: List[str] = Field(default_factory=list)
    public_credit_requires_email_validation: bool = True
    license_status: Optional[str] = None
    license_notice: Optional[str] = None
    license_days_remaining: Optional[int] = None


class PublicCreditRequestCreate(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    desired_vehicle: str
    monthly_income: Optional[int] = 0
    other_income: Optional[int] = 0
    down_payment: Optional[int] = 0
    occupation: Optional[str] = "employee"
    city: Optional[str] = None
    message: Optional[str] = None


class PublicCreditRequestResponse(BaseModel):
    status: str
    message: str
    lead_id: int


class PublicCreditVerificationSendRequest(BaseModel):
    email: EmailStr


class PublicCreditVerificationVerifyRequest(BaseModel):
    email: EmailStr
    code: str


class PublicCreditVerificationResponse(BaseModel):
    status: str
    message: str
    verified: bool = False


class PublicCreditSubmissionResponse(BaseModel):
    status: str
    message: str
    lead_id: int
    submission_id: int


class PublicCreditCaptureSessionCreate(BaseModel):
    side: str


class PublicCreditCaptureSessionResponse(BaseModel):
    status: str
    token: str
    side: str
    uploaded: bool = False
    file_url: Optional[str] = None
    file_type: Optional[str] = None
    original_file_name: Optional[str] = None
    expires_at: datetime


class PublicCreditSubmissionItem(BaseModel):
    id: int
    company_id: int
    lead_id: Optional[int] = None
    applicant_name: str
    email: str
    document_number: Optional[str] = None
    phone: Optional[str] = None
    desired_vehicle: Optional[str] = None
    status: str
    verification_verified_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    lead_name: Optional[str] = None
    lead_status: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PublicCreditSubmissionList(BaseModel):
    items: List[PublicCreditSubmissionItem]
    total: int


class PublicCreditSubmissionDetail(PublicCreditSubmissionItem):
    form_payload: Dict[str, Any] = Field(default_factory=dict)
    attachments: Dict[str, Any] = Field(default_factory=dict)
    consent_text: Optional[str] = None


class PublicCreditSubmissionUpdate(BaseModel):
    status: str


class LeadCreditFormUpsert(BaseModel):
    form_payload: Dict[str, Any] = Field(default_factory=dict)

# --- NOTIFICATIONS & REMINDERS ---

class NotificationBase(BaseModel):
    title: str
    message: str
    type: str = "info"
    link: Optional[str] = None

class NotificationCreate(NotificationBase):
    user_id: int

class Notification(NotificationBase):
    id: int
    user_id: int
    is_read: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LeadReminderBase(BaseModel):
    lead_id: int
    reminder_date: datetime
    note: str

class LeadReminderCreate(LeadReminderBase):
    pass

class LeadReminder(LeadReminderBase):
    id: int
    user_id: int
    is_completed: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeadAppointmentBase(BaseModel):
    lead_id: int
    appointment_date: datetime
    title: Optional[str] = None
    note: Optional[str] = None
    status: str = "scheduled"


class LeadAppointmentCreate(BaseModel):
    appointment_date: datetime
    title: Optional[str] = None
    note: Optional[str] = None

class LeadAppointmentUpdate(BaseModel):
    appointment_date: Optional[datetime] = None
    title: Optional[str] = None
    note: Optional[str] = None
    status: Optional[str] = None


class AppointmentLeadInfo(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    status: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class AppointmentUserInfo(BaseModel):
    id: int
    full_name: Optional[str] = None
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class LeadAppointment(LeadAppointmentBase):
    id: int
    user_id: int
    is_notified: int
    created_at: datetime
    updated_at: datetime
    lead: Optional[AppointmentLeadInfo] = None
    user: Optional[AppointmentUserInfo] = None

    model_config = ConfigDict(from_attributes=True)

class AutomationRuleBase(BaseModel):
    name: str
    event_type: str
    condition_value: str
    time_value: int
    time_unit: str
    recipient_type: str
    specific_user_id: Optional[int] = None
    is_repeating: bool = False
    repeat_interval: int = 0
    reassign_after_alerts_enabled: bool = False
    reassign_after_alerts_count: int = 0
    reassign_to_user_id: Optional[int] = None
    is_active: int = 1

class AutomationRuleCreate(AutomationRuleBase):
    pass

class AutomationRule(AutomationRuleBase):
    id: int
    company_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class IntegrationSettingsBase(BaseModel):
    facebook_access_token: Optional[str] = None
    facebook_pixel_id: Optional[str] = None
    instagram_access_token: Optional[str] = None
    tiktok_access_token: Optional[str] = None
    tiktok_pixel_id: Optional[str] = None
    whatsapp_api_key: Optional[str] = None
    whatsapp_phone_number_id: Optional[str] = None
    whatsapp_sales_phone_number_id: Optional[str] = None
    whatsapp_purchases_phone_number_id: Optional[str] = None
    whatsapp_documents_enabled: Optional[bool] = True
    whatsapp_calling_enabled: Optional[bool] = False
    whatsapp_calling_mode: Optional[str] = "whatsapp_link"
    whatsapp_calling_provider_url: Optional[str] = None
    whatsapp_calling_provider_token: Optional[str] = None
    whatsapp_calling_provider_token_configured: Optional[bool] = False
    whatsapp_sales_agent_name: Optional[str] = None
    whatsapp_sales_agent_prompt: Optional[str] = None
    whatsapp_purchases_agent_name: Optional[str] = None
    whatsapp_purchases_agent_prompt: Optional[str] = None
    openai_api_key: Optional[str] = None
    gw_model: Optional[str] = "gpt-4o"
    chatbot_bot_name: Optional[str] = "Jennifer Quimbayo"
    chatbot_typing_min_ms: Optional[int] = 7000
    chatbot_typing_max_ms: Optional[int] = 18000
    gmail_enabled: Optional[bool] = False
    gmail_client_id: Optional[str] = None
    gmail_client_secret: Optional[str] = None
    gmail_redirect_uri: Optional[str] = None
    gmail_refresh_token: Optional[str] = None
    gmail_monitored_sender: Optional[str] = None
    gmail_label: Optional[str] = None
    gmail_sync_days: Optional[int] = 7
    gmail_sync_max_results: Optional[int] = 20
    smtp_enabled: Optional[bool] = False
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_password_configured: Optional[bool] = False
    smtp_from: Optional[str] = None
    smtp_use_tls: Optional[bool] = True
    smtp_always_recipients: Optional[str] = None

class IntegrationSettingsUpdate(IntegrationSettingsBase):
    pass

class IntegrationSettingsSmtpTest(IntegrationSettingsBase):
    test_email: EmailStr

class IntegrationSettings(IntegrationSettingsBase):
    id: int
    company_id: int
    model_config = ConfigDict(from_attributes=True)


class GmailProcessedMessageItem(BaseModel):
    id: int
    company_id: int
    gmail_message_id: str
    gmail_thread_id: Optional[str] = None
    lead_id: Optional[int] = None
    credit_application_id: Optional[int] = None
    sender: Optional[str] = None
    subject: Optional[str] = None
    summary: Optional[str] = None
    quick_status: Optional[str] = None
    quick_analysis: Optional[str] = None
    processed_at: datetime
    lead_name: Optional[str] = None
    credit_client_name: Optional[str] = None


class GmailProcessedMessageList(BaseModel):
    items: List[GmailProcessedMessageItem]
    total: int

# --- MESSAGES & CONVERSATIONS ---

class MessageBase(BaseModel):
    content: Optional[str] = None
    sender_type: str # user, lead
    media_url: Optional[str] = None
    message_type: str = "text"

class MessageCreate(MessageBase):
    conversation_id: int

class Message(MessageBase):
    id: int
    created_at: datetime
    status: str
    
    model_config = ConfigDict(from_attributes=True)

class ConversationBase(BaseModel):
    lead_id: int
    company_id: int

class Conversation(ConversationBase):
    id: int
    last_message_at: datetime
    messages: List[Message] = []
    
    model_config = ConfigDict(from_attributes=True)

# --- LEADS ---

class LeadHistoryBase(BaseModel):
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    comment: Optional[str] = None

class LeadHistory(LeadHistoryBase):
    id: int
    created_at: datetime
    user_id: Optional[int] = None
    user: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

class LeadProcessDetailBase(BaseModel):
    has_vehicle: Optional[bool] = None
    vehicle_id: Optional[int] = None
    desired_vehicle: Optional[str] = None
    business_sheet_url: Optional[str] = None
    reservation_amount: Optional[int] = None
    credit_used_amount: Optional[int] = None
    reservation_payment_method: Optional[str] = None
    delivery_documents_complete: Optional[bool] = None
    delivery_road_kit: Optional[bool] = None
    delivery_basic_tools: Optional[bool] = None
    delivery_credit_disbursement: Optional[bool] = None
    delivery_scheduled_at: Optional[datetime] = None
    delivery_scheduled_note: Optional[str] = None

class LeadProcessDetailCreate(LeadProcessDetailBase):
    pass

class LeadProcessDetail(LeadProcessDetailBase):
    id: int
    lead_id: int
    created_at: datetime
    updated_at: datetime
    business_sheet_url: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

class LeadNoteBase(BaseModel):
    content: str

class LeadNoteCreate(LeadNoteBase):
    pass

class LeadNote(LeadNoteBase):
    id: int
    lead_id: int
    user_id: Optional[int] = None
    created_at: datetime
    user: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

class LeadFileBase(BaseModel):
    file_name: str
    file_type: Optional[str] = None

class LeadFileCreate(LeadFileBase):
    pass

class LeadFile(LeadFileBase):
    id: int
    lead_id: int
    user_id: Optional[int] = None
    file_path: str
    created_at: datetime
    user: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

class LeadFileDeleteRequest(BaseModel):
    reason: str

class PurchaseOptionBase(BaseModel):
    title: str
    description: Optional[str] = None

class PurchaseOption(PurchaseOptionBase):
    id: int
    lead_id: int
    user_id: Optional[int] = None
    photos: List[str] = []
    decision_status: Optional[str] = "pending"
    decision_note: Optional[str] = None
    decision_user_id: Optional[int] = None
    decision_at: Optional[datetime] = None
    created_at: datetime
    user: Optional[User] = None
    decision_user: Optional[User] = None

    model_config = ConfigDict(from_attributes=True)


class PurchaseOptionDecisionUpdate(BaseModel):
    decision_status: str
    decision_note: str

class LeadBase(BaseModel):
    source: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = LeadStatus.NEW
    message: Optional[str] = None
    company_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    supervisor_ids: List[int] = []
    has_unread_reply: Optional[int] = 0
    last_reply_at: Optional[datetime] = None

class LeadCreate(LeadBase):
    board_scope: Optional[str] = None
    created_at: Optional[datetime] = None

class LeadUpdate(BaseModel):
    created_at: Optional[datetime] = None
    board_scope: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None
    message: Optional[str] = None
    assigned_to_id: Optional[int] = None
    supervisor_ids: Optional[List[int]] = None
    comment: Optional[str] = None # Virtual field for history
    process_detail: Optional[LeadProcessDetailCreate] = None # Para recibir los detalles de proceso
    approved_amount: Optional[int] = None
    approval_percentage: Optional[int] = None
    approved_down_payment: Optional[int] = None

class LeadDeleteRequest(BaseModel):
    reason: str


class LeadRecoverCommercialRequest(BaseModel):
    assigned_to_id: Optional[int] = Field(default=None, gt=0)

class BackupRestoreRequest(BaseModel):
    backup_id: str
    password: str
    confirmation: str
    
class LeadBulkAssign(BaseModel):
    lead_ids: List[int]
    assigned_to_id: int

class Lead(LeadBase):
    id: int
    created_at: datetime
    created_by_id: Optional[int] = None
    deleted_at: Optional[datetime] = None
    deleted_reason: Optional[str] = None
    deleted_by_id: Optional[int] = None
    assigned_to: Optional[User] = None
    created_by: Optional[User] = None
    deleted_by: Optional[User] = None
    supervisors: List[User] = []
    credit_application_id: Optional[int] = None
    credit_application_status: Optional[str] = None
    credit_application_updated_at: Optional[datetime] = None
    purchase_request_id: Optional[int] = None
    purchase_request_status: Optional[str] = None
    purchase_request_updated_at: Optional[datetime] = None
    purchase_request_notes: Optional[str] = None
    history: List[LeadHistory] = []
    conversation: Optional[Conversation] = None
    process_detail: Optional[LeadProcessDetail] = None
    notes: List[LeadNote] = []
    files: List[LeadFile] = []
    purchase_options: List[PurchaseOption] = []
    is_duplicate: bool = False
    duplicate_count: int = 0
    duplicate_match: Optional[str] = None
    recontact_requested: bool = False
    recontact_requested_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class LeadList(BaseModel):
    items: List[Lead]
    total: int


class LeadBoardColumn(BaseModel):
    status: str
    label: str
    total: int
    items: List[Lead]


class LeadBoardResponse(BaseModel):
    columns: List[LeadBoardColumn]

# --- VEHICLES ---

class VehicleBase(BaseModel):
    make: str
    model: Optional[str] = None
    year: int
    price: int
    purchase_price: Optional[int] = None
    faseco: Optional[int] = None
    plate: str
    mileage: Optional[int] = 0
    color: Optional[str] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    engine: Optional[str] = None
    soat: Optional[datetime] = None
    tecno: Optional[datetime] = None
    internal_code: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = VehicleStatus.AVAILABLE
    photos: Optional[List[str]] = []
    company_id: Optional[int] = None

class VehicleCreate(VehicleBase):
    pass

class VehicleUpdate(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    price: Optional[int] = None
    purchase_price: Optional[int] = None
    faseco: Optional[int] = None
    plate: Optional[str] = None
    mileage: Optional[int] = None
    color: Optional[str] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    engine: Optional[str] = None
    soat: Optional[datetime] = None
    tecno: Optional[datetime] = None
    internal_code: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    photos: Optional[List[str]] = None
    sold_price: Optional[int] = None
    sold_by_type: Optional[str] = None
    sold_by_internal_user_id: Optional[int] = None
    sold_by_external_name: Optional[str] = None

class Vehicle(VehicleBase):
    # Existing/imported vehicles may not have a plate yet. Response validation
    # must not make an entire sale/receipt/inventory list fail for that reason.
    # Keep VehicleCreate's required string validation unchanged.
    plate: Optional[str] = None
    id: int
    company_id: int
    sold_price: Optional[int] = None
    sold_by_type: Optional[str] = None
    sold_by_name: Optional[str] = None
    sold_by_user: Optional[User] = None
    
    model_config = ConfigDict(from_attributes=True)

class VehicleList(BaseModel):
    items: List[Vehicle]
    total: int

class CarBrandBase(BaseModel):
    name: str
    logo_url: Optional[str] = None

class CarBrand(CarBrandBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class CarModelBase(BaseModel):
    name: str

class CarModel(CarModelBase):
    id: int
    brand_id: int
    model_config = ConfigDict(from_attributes=True)

# --- SALES ---

class SaleBase(BaseModel):
    vehicle_id: Optional[int] = None
    lead_id: Optional[int] = None
    seller_id: Optional[int] = None # Optional override by admin
    sale_price: int
    seller_type: Optional[str] = "internal"
    external_seller_name: Optional[str] = None
    tax_transaction_type: Optional[str] = "intermediacion"
    tax_transfer_to_cars: Optional[str] = None
    tax_seller_name: Optional[str] = None
    tax_seller_document: Optional[str] = None
    tax_seller_email: Optional[str] = None
    tax_seller_address: Optional[str] = None
    tax_seller_phone: Optional[str] = None
    tax_seller_payment_method: Optional[str] = None
    tax_buyer_name: Optional[str] = None
    tax_buyer_document: Optional[str] = None
    tax_buyer_email: Optional[str] = None
    tax_buyer_address: Optional[str] = None
    tax_buyer_phone: Optional[str] = None
    tax_buyer_payment_method: Optional[str] = None
    tax_buyer_financing_entity: Optional[str] = None
    
class SaleCreate(SaleBase):
    pass

class SaleUpdate(BaseModel):
    sale_price: int


class SaleApprovalRequest(BaseModel):
    account_id: Optional[int] = None

class SaleCommissionsUpdate(BaseModel):
    seller_mode: Optional[str] = None
    seller_value: Optional[float] = None
    purchase_mode: Optional[str] = None
    purchase_value: Optional[float] = None
    credit_mode: Optional[str] = None
    credit_value: Optional[float] = None
    sale_price: Optional[int] = None
    seller_id: Optional[int] = None
    purchase_manager_id: Optional[int] = None
    credit_manager_id: Optional[int] = None
    client_name: Optional[str] = None
    client_document: Optional[str] = None
    client_phone: Optional[str] = None
    client_email: Optional[str] = None
    client_address: Optional[str] = None
    client_payment_method: Optional[str] = None
    client_financing_entity: Optional[str] = None
    vehicle_make: Optional[str] = None
    vehicle_model: Optional[str] = None
    vehicle_year: Optional[int] = None
    vehicle_plate: Optional[str] = None
    vehicle_mileage: Optional[int] = None
    vehicle_purchase_price: Optional[int] = None
    vehicle_color: Optional[str] = None
    vehicle_location: Optional[str] = None
    vehicle_fuel_type: Optional[str] = None
    vehicle_transmission: Optional[str] = None
    vehicle_engine: Optional[str] = None
    vehicle_internal_code: Optional[str] = None
    vehicle_soat: Optional[str] = None
    vehicle_tecno: Optional[str] = None
    vehicle_description: Optional[str] = None

class SaleTaxInfoUpdate(BaseModel):
    tax_transaction_type: Optional[str] = None
    tax_transfer_to_cars: Optional[str] = None
    tax_seller_name: Optional[str] = None
    tax_seller_document: Optional[str] = None
    tax_seller_email: Optional[str] = None
    tax_seller_address: Optional[str] = None
    tax_seller_phone: Optional[str] = None
    tax_seller_payment_method: Optional[str] = None
    tax_buyer_name: Optional[str] = None
    tax_buyer_document: Optional[str] = None
    tax_buyer_email: Optional[str] = None
    tax_buyer_address: Optional[str] = None
    tax_buyer_phone: Optional[str] = None
    tax_buyer_payment_method: Optional[str] = None
    tax_buyer_financing_entity: Optional[str] = None

class TaxReportRow(BaseModel):
    source: str = "sale"
    sale_id: Optional[int] = None
    manual_entry_id: Optional[int] = None
    month: Optional[str] = None
    year: Optional[int] = None
    make: Optional[str] = None
    reference: Optional[str] = None
    plate: Optional[str] = None
    model_year: Optional[int] = None
    purchase_price: int = 0
    commission_base: int = 0
    tax_iva: int = 0
    sale_price: int = 0
    iva_base: int = 0
    transaction_type: Optional[str] = None
    transfer_to_cars: Optional[str] = None
    seller_name: Optional[str] = None
    seller_document: Optional[str] = None
    seller_email: Optional[str] = None
    seller_address: Optional[str] = None
    seller_phone: Optional[str] = None
    seller_payment_method: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_document: Optional[str] = None
    buyer_email: Optional[str] = None
    buyer_address: Optional[str] = None
    buyer_phone: Optional[str] = None
    buyer_payment_method: Optional[str] = None
    buyer_financing_entity: Optional[str] = None

class TaxReportList(BaseModel):
    items: List[TaxReportRow]
    total: int

class TaxReportManualEntryCreate(BaseModel):
    month: Optional[str] = None
    year: Optional[int] = None
    make: Optional[str] = None
    reference: Optional[str] = None
    plate: Optional[str] = None
    model_year: Optional[int] = None
    purchase_price: Optional[int] = 0
    sale_price: Optional[int] = 0
    transaction_type: Optional[str] = None
    transfer_to_cars: Optional[str] = None
    seller_name: Optional[str] = None
    seller_document: Optional[str] = None
    seller_email: Optional[str] = None
    seller_address: Optional[str] = None
    seller_phone: Optional[str] = None
    seller_payment_method: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_document: Optional[str] = None
    buyer_email: Optional[str] = None
    buyer_address: Optional[str] = None
    buyer_phone: Optional[str] = None
    buyer_payment_method: Optional[str] = None
    buyer_financing_entity: Optional[str] = None

class Sale(SaleBase):
    id: int
    company_id: int
    status: str
    commission_percentage: float
    commission_amount: int
    net_revenue: int
    sale_date: datetime
    approved_by_id: Optional[int] = None
    purchase_manager_id: Optional[int] = None
    credit_manager_id: Optional[int] = None
    client_document_number: Optional[str] = None
    client_phone: Optional[str] = None
    seller_commission_mode: Optional[str] = None
    purchase_commission_mode: Optional[str] = None
    purchase_commission_percentage: float = 0
    purchase_commission_amount: int = 0
    credit_commission_mode: Optional[str] = None
    credit_commission_percentage: float = 0
    credit_commission_amount: int = 0
    commissions_complete: bool = False
    
    vehicle: Optional[Vehicle] = None
    lea: Optional[Lead] = None # Typo fixed
    lead: Optional[Lead] = None
    seller: Optional[User] = None
    purchase_manager: Optional[User] = None
    credit_manager: Optional[User] = None
    payment_receipts: List["PaymentReceiptMinimal"] = []
    
    model_config = ConfigDict(from_attributes=True)

class SaleList(BaseModel):
    items: List[Sale]
    total: int


class SaleAttachment(BaseModel):
    id: int
    company_id: int
    sale_id: int
    user_id: int
    file_name: str
    file_path: str
    file_type: Optional[str] = None
    note: Optional[str] = None
    created_at: datetime
    user: Optional[User] = None

    model_config = ConfigDict(from_attributes=True)


class SaleAttachmentList(BaseModel):
    items: List[SaleAttachment]
    total: int


class PaymentReceiptBase(BaseModel):
    sale_id: Optional[int] = None
    account_id: Optional[int] = None
    display_name: Optional[str] = None
    customer_name: Optional[str] = None
    customer_document: Optional[str] = None
    concept: Optional[str] = None
    movement_type: Optional[str] = "income"
    receipt_number: Optional[str] = None
    payment_date: Optional[datetime] = None
    amount: int
    category: Optional[str] = "sale_payment"
    notes: Optional[str] = None
    payment_method: Optional[str] = None
    bank: Optional[str] = None

class PaymentReceiptMinimal(PaymentReceiptBase):
    id: int
    company_id: int
    user_id: int
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    file_type: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentReceiptCreate(PaymentReceiptBase):
    pass


class PaymentReceiptUpdate(BaseModel):
    sale_id: Optional[int] = None
    account_id: Optional[int] = None
    display_name: Optional[str] = None
    customer_name: Optional[str] = None
    customer_document: Optional[str] = None
    concept: Optional[str] = None
    movement_type: Optional[str] = "income"
    receipt_number: Optional[str] = None
    payment_date: Optional[datetime] = None
    amount: int
    category: Optional[str] = "sale_payment"
    notes: Optional[str] = None
    payment_method: Optional[str] = None
    bank: Optional[str] = None


class FinancialAccountReference(BaseModel):
    """Account identification for receipts, never wallet balances/details."""
    id: int
    name: str
    account_type: str = "bank"
    institution: Optional[str] = None
    last_four: Optional[str] = None
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)


class PaymentReceipt(PaymentReceiptMinimal):
    sale: Optional[Sale] = None
    user: Optional[User] = None
    resolved_customer_name: Optional[str] = None
    resolved_customer_document: Optional[str] = None
    resolved_customer_email: Optional[str] = None
    resolved_customer_phone: Optional[str] = None
    account: Optional[FinancialAccountReference] = None

    model_config = ConfigDict(from_attributes=True)


class PaymentReceiptList(BaseModel):
    items: List[PaymentReceipt]
    total: int


class FinancialAccountBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    account_type: str = "bank"
    institution: Optional[str] = None
    last_four: Optional[str] = None
    opening_balance: int = 0
    is_active: bool = True


class FinancialAccountCreate(FinancialAccountBase):
    pass


class FinancialAccountUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    account_type: Optional[str] = None
    institution: Optional[str] = None
    last_four: Optional[str] = None
    is_active: Optional[bool] = None


class FinancialAccount(FinancialAccountBase):
    id: int
    company_id: int
    current_balance: int = 0
    income_total: int = 0
    expense_total: int = 0
    movement_count: int = 0
    last_movement_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FinancialAccountAdjustment(BaseModel):
    amount: int = Field(gt=0)
    movement_type: str
    notes: Optional[str] = None


class FinancialAccountLinkReceipts(BaseModel):
    receipt_ids: List[int] = Field(min_length=1, max_length=1000)


class FinancialAccountTransactionCreate(BaseModel):
    concept: str = Field(min_length=1, max_length=200)
    movement_type: str
    amount: int = Field(gt=0)
    payment_date: Optional[datetime] = None
    category: Optional[str] = "otros"
    notes: Optional[str] = None


class FinancialAccountTransfer(BaseModel):
    source_account_id: int
    destination_account_id: int
    amount: int = Field(gt=0)
    payment_date: Optional[datetime] = None
    notes: Optional[str] = None

# --- STATS ---

class DashboardStats(BaseModel):
    companies_count: int
    users_count: int

class RoleDashboardStats(BaseModel):
    management_actions_total: int = 0
    management_leads_total: int = 0
    management_transition_distribution: Dict[str, int] = {}
    management_current_distribution: Dict[str, int] = {}
    management_leads_by_day: Dict[str, int] = {}
    management_source_distribution: Dict[str, int] = {}
    total_leads: int
    leads_new: int
    leads_sold: int
    ally_total: int
    ally_leads_new: int
    ally_leads_sold: int
    ally_new_leads_in_range: int
    ally_status_changes_in_range: int
    new_leads_in_range: int
    status_changes_in_range: int
    conversion_rate: float
    ally_conversion_rate: float
    response_time_min: int
    active_pipeline_count: int
    ally_active_pipeline_count: int
    unread_replies_count: int
    ally_unread_replies_count: int
    unattended_alert_reassigned_leads_total: int
    ally_unattended_alert_reassigned_leads_total: int
    status_distribution: Dict[str, int]
    ally_status_distribution: Dict[str, int]
    source_distribution: Dict[str, int]
    ally_source_distribution: Dict[str, int]
    recent_leads_by_day: Dict[str, int]
    ally_recent_leads_by_day: Dict[str, int]
    unattended_alert_reassignment_distribution: Dict[str, int]
    ally_unattended_alert_reassignment_distribution: Dict[str, int]
    unattended_alert_reassignment_users: List[Dict[str, Any]] = []
    ally_unattended_alert_reassignment_users: List[Dict[str, Any]] = []
    least_managers: List[Dict[str, Any]] = []
    ally_least_managers: List[Dict[str, Any]] = []
    credit_total: int
    credit_status_distribution: Dict[str, int]
    purchase_total: int
    purchase_status_distribution: Dict[str, int]
    purchase_option_decision_distribution: Dict[str, int]
    sales_total: int
    sales_approved: int
    sales_pending: int
    sales_status_distribution: Dict[str, int]
    inventory_total: int
    inventory_status_distribution: Dict[str, int]
    appointments_total: int
    appointments_today: int
    appointments_upcoming: int
    top_managers: List[Dict[str, Any]] = []
    top_status_movers: List[Dict[str, Any]] = []
    ally_top_managers: List[Dict[str, Any]] = []
    appointments_by_user: List[Dict[str, Any]] = []
    supervised_advisors: List[Dict[str, Any]] = []
    personal_leads_total: int = 0
    personal_credit_total: int = 0
    personal_sales_total: int = 0
    personal_sales_approved: int = 0
    personal_sales_pending: int = 0
    personal_appointments_total: int = 0
    personal_appointments_today: int = 0
    personal_appointments_upcoming: int = 0
    goal_month: str = ""
    global_sales_goal_target: int = 0
    global_sales_goal_actual: int = 0
    global_sales_goal_percentage: float = 0
    global_purchase_goal_target: int = 0
    global_purchase_goal_actual: int = 0
    global_purchase_goal_percentage: float = 0
    personal_sales_goal_target: int = 0
    personal_sales_goal_actual: int = 0
    personal_sales_goal_percentage: float = 0
    personal_purchase_goal_target: int = 0
    personal_purchase_goal_actual: int = 0
    personal_purchase_goal_percentage: float = 0

class ReportsStats(BaseModel):
    total_leads: int
    conversion_rate: float
    active_pipeline_count: int
    unread_replies_count: int
    ally_board_count: int
    credit_applications_count: int
    purchase_requests_count: int
    available_inventory_count: int
    approved_sales_count: int
    pending_sales_count: int
    leads_by_status: Dict[str, int]
    leads_by_source: Dict[str, int]
    leads_by_advisor: Dict[str, int]
    recent_leads_by_day: Dict[str, int]
    unread_replies_by_source: Dict[str, int]
    assignment_split: Dict[str, int]
    ally_status_split: Dict[str, int]
    credit_status_split: Dict[str, int]
    purchase_status_split: Dict[str, int]
    purchase_option_decision_split: Dict[str, int]
    vehicle_status_split: Dict[str, int]
    sales_status_split: Dict[str, int]

# --- CREDITS ---

class CreditApplicationBase(BaseModel):
    client_name: str
    phone: str
    email: Optional[str] = None
    desired_vehicle: str
    monthly_income: Optional[int] = 0
    other_income: Optional[int] = 0
    occupation: str 
    application_mode: Optional[str] = "individual"
    down_payment: Optional[int] = 0
    approved_amount: Optional[int] = None
    approval_percentage: Optional[int] = None
    approved_down_payment: Optional[int] = None
    purchase_vehicle_name: Optional[str] = None
    purchase_vehicle_model: Optional[str] = None
    purchase_vehicle_year: Optional[int] = None
    purchase_vehicle_plate: Optional[str] = None
    purchase_vehicle_mileage: Optional[int] = None
    purchase_vehicle_location: Optional[str] = None
    purchase_price: Optional[int] = None
    purchase_sale_price: Optional[int] = None
    purchase_expenses: Optional[List['PurchaseExpenseItem']] = None
    notes: Optional[str] = None
    status: Optional[str] = "pending"

class CreditApplicationCreate(CreditApplicationBase):
    company_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    lead_id: Optional[int] = None

class ManualPurchaseRequestCreate(BaseModel):
    client_name: str
    phone: str
    email: Optional[str] = None
    desired_vehicle: str
    notes: Optional[str] = None

class PurchaseExpenseItem(BaseModel):
    expense_type: str
    amount: int
    notes: Optional[str] = None


# Resolve forward refs (CreditApplicationBase references PurchaseExpenseItem)
CreditApplicationBase.model_rebuild()

class CreditApplicationUpdate(BaseModel):
    lead_id: Optional[int] = None
    client_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    desired_vehicle: Optional[str] = None
    reservation_amount: Optional[int] = None
    credit_used_amount: Optional[int] = None
    reservation_payment_method: Optional[str] = None
    monthly_income: Optional[int] = None
    other_income: Optional[int] = None
    occupation: Optional[str] = None
    application_mode: Optional[str] = None
    down_payment: Optional[int] = None
    approved_amount: Optional[int] = None
    approval_percentage: Optional[int] = None
    approved_down_payment: Optional[int] = None
    purchase_vehicle_name: Optional[str] = None
    purchase_vehicle_model: Optional[str] = None
    purchase_vehicle_year: Optional[int] = None
    purchase_vehicle_plate: Optional[str] = None
    purchase_vehicle_mileage: Optional[int] = None
    purchase_vehicle_location: Optional[str] = None
    purchase_price: Optional[int] = None
    purchase_sale_price: Optional[int] = None
    purchase_expenses: Optional[List[PurchaseExpenseItem]] = None
    notes: Optional[str] = None
    status: Optional[str] = None
    status_note: Optional[str] = None
    assigned_to_id: Optional[int] = None

class CreditNoteCreate(BaseModel):
    content: str

class CreditApplication(CreditApplicationBase):
    id: int
    lead_id: Optional[int] = None
    document_number: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    company_id: int
    assigned_to_id: Optional[int] = None
    assigned_to: Optional[User] = None
    lead: Optional[Lead] = None
    
    model_config = ConfigDict(from_attributes=True)

class CreditApplicationList(BaseModel):
    items: List[CreditApplication]
    total: int

# --- INTERNAL CHAT ---

class InternalMessageBase(BaseModel):
    content: str
    recipient_id: Optional[int] = None

class InternalMessageCreate(InternalMessageBase):
    pass

class InternalMessage(InternalMessageBase):
    id: int
    company_id: int
    sender_id: int
    created_at: datetime
    sender: Optional[User] = None 
    recipient: Optional[User] = None 

    model_config = ConfigDict(from_attributes=True)

class PublicChatSessionCreate(BaseModel):
    source_page: Optional[str] = "/autos"
    company_id: Optional[int] = None

class PublicChatInactiveCheck(BaseModel):
    session_token: str

class PublicChatSession(BaseModel):
    session_token: str
    company_id: Optional[int] = None
    lead_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PublicChatMessageCreate(BaseModel):
    session_token: str
    message: str
    vehicle_id: Optional[int] = None
    source_page: Optional[str] = None

class PublicChatMessageItem(BaseModel):
    role: str
    content: str
    created_at: Optional[datetime] = None

class PublicChatMessageResponse(BaseModel):
    session_token: str
    reply: str
    lead_created: bool = False
    lead_id: Optional[int] = None
    messages: List[PublicChatMessageItem] = []

class SystemLogBase(BaseModel):
    company_id: Optional[int] = None
    user_id: Optional[int] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None

class SystemLog(SystemLogBase):
    id: int
    created_at: datetime
    user: Optional[User] = None

    model_config = ConfigDict(from_attributes=True)

class SystemLogList(BaseModel):
    items: List[SystemLog]
    total: int


class MonthlyGoalUpdate(BaseModel):
    user_id: int
    goal_type: str
    month: str
    target_count: int = Field(ge=0)


class MonthlyGoalItem(BaseModel):
    user_id: int
    full_name: Optional[str] = None
    email: str
    role_name: Optional[str] = None
    role_label: Optional[str] = None
    month: str
    goal_type: str
    target_count: int = 0
    actual_count: int = 0
    completion_percentage: float = 0
    goal_id: Optional[int] = None
    sequence_number: Optional[int] = None
    updated_at: Optional[datetime] = None


class MonthlyGoalList(BaseModel):
    items: List[MonthlyGoalItem]
