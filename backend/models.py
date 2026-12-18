from sqlalchemy import Boolean, Column, Integer, Float, String, ForeignKey, Enum as SqEnum, JSON, DateTime, Text, Date, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from database import Base
import enum
import datetime
import json

class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    INVENTARIO = "inventario"
    ASESOR = "asesor"
    GESTION_CREDITOS = "gestion_creditos"
    USER = "user"
    # Legacy support
    USUARIO = "usuario"
    VENDEDOR = "vendedor"
    COORDINADOR = "coordinador"
    ALIADO = "aliado"
    REACTIVACION = "reactivacion"
    COMPRAS = "compras"

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    backups_enabled = Column(Boolean, nullable=False, default=False)
    public_domain = Column(String(255), nullable=True, unique=True, index=True)
    public_domains_json = Column(Text, nullable=True)
    website_url = Column(String(500), nullable=True)
    logo_url = Column(String(500), nullable=True)
    contact_address = Column(String(500), nullable=True)
    contact_phone = Column(String(80), nullable=True)
    social_instagram = Column(String(255), nullable=True)
    social_tiktok = Column(String(255), nullable=True)
    social_facebook = Column(String(255), nullable=True)
    primary_color = Column(String(50), default="#000000")
    secondary_color = Column(String(50), default="#ffffff")
    crm_header_color = Column(String(50), nullable=True)
    crm_header_text_color = Column(String(50), nullable=True)
    crm_sidebar_color = Column(String(50), nullable=True)
    crm_sidebar_text_color = Column(String(50), nullable=True)
    crm_body_color = Column(String(50), nullable=True)
    crm_body_text_color = Column(String(50), nullable=True)
    public_header_color = Column(String(50), nullable=True)
    public_header_text_color = Column(String(50), nullable=True)
    public_body_color = Column(String(50), nullable=True)
    public_body_text_color = Column(String(50), nullable=True)
    max_users = Column(Integer, nullable=True)
    max_leads = Column(Integer, nullable=True)
    max_active_accounts = Column(Integer, nullable=True)
    license_start_date = Column(Date, nullable=True)
    license_end_date = Column(Date, nullable=True)
    enabled_modules_json = Column(Text, nullable=True)
    public_credit_requires_email_validation = Column(Boolean, default=True)
    finance_password_hash = Column(String(255), nullable=True)
    
    users = relationship("User", back_populates="company")
    integration_settings = relationship("IntegrationSettings", uselist=False, back_populates="company")
    leads = relationship("Lead", back_populates="company")
    vehicles = relationship("Vehicle", back_populates="company")

    @property
    def public_domains(self):
        raw_value = self.public_domains_json
        if not raw_value:
            return [self.public_domain] if self.public_domain else []
        try:
            values = json.loads(raw_value)
        except Exception:
            values = []
        if not isinstance(values, list):
            values = []
        normalized = []
        for value in values:
            if not value:
                continue
            text_value = str(value).strip().lower()
            if not text_value:
                continue
            if text_value.startswith("www."):
                text_value = text_value[4:]
            if text_value not in normalized:
                normalized.append(text_value)
        if self.public_domain and self.public_domain not in normalized:
            normalized.insert(0, self.public_domain)
        return normalized

    @property
    def enabled_modules(self):
        raw_value = self.enabled_modules_json
        if not raw_value:
            return []
        try:
            values = json.loads(raw_value)
        except Exception:
            values = []
        if not isinstance(values, list):
            values = []
        normalized = []
        for value in values:
            if not value:
                continue
            module_id = str(value).strip()
            if not module_id or module_id in normalized:
                continue
            normalized.append(module_id)
        return normalized

    @property
    def finance_password_configured(self):
        return bool(self.finance_password_hash)


class PublicCreditEmailVerification(Base):
    __tablename__ = "public_credit_email_verifications"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    email = Column(String(150), nullable=False, index=True)
    code = Column(String(12), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    company = relationship("Company")


class PublicWebsiteContact(Base):
    __tablename__ = 'public_website_contacts'
    __table_args__ = (
        UniqueConstraint('company_id', 'request_id', name='uq_website_contact_request'),
        Index('ix_website_contact_rate', 'company_id', 'ip_hash', 'created_at'),
    )
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False)
    request_id = Column(String(36), nullable=False)
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(40), nullable=False, default='')
    subject = Column(String(120), nullable=False)
    message = Column(Text, nullable=False)
    ip_hash = Column(String(64), nullable=False)
    state = Column(String(20), nullable=False, default='pending')
    attempts = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)


class PublicCreditSubmission(Base):
    __tablename__ = "public_credit_submissions"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)
    email = Column(String(150), nullable=False, index=True)
    applicant_name = Column(String(180), nullable=False)
    document_number = Column(String(80), nullable=True)
    phone = Column(String(50), nullable=True)
    desired_vehicle = Column(String(200), nullable=True)
    status = Column(String(30), default="submitted", nullable=False)
    verification_code = Column(String(12), nullable=True)
    verification_verified_at = Column(DateTime, nullable=True)
    form_payload = Column(JSON, nullable=True)
    attachments = Column(JSON, nullable=True)
    consent_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    company = relationship("Company")
    lead = relationship("Lead")


class PublicCreditLeadAccess(Base):
    __tablename__ = "public_credit_lead_accesses"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    email = Column(String(150), nullable=False, index=True)
    token = Column(String(120), unique=True, nullable=False, index=True)
    code = Column(String(12), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    company = relationship("Company")
    lead = relationship("Lead")
    created_by = relationship("User")


class PublicCreditCaptureSession(Base):
    __tablename__ = "public_credit_capture_sessions"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    token = Column(String(120), unique=True, nullable=False, index=True)
    side = Column(String(20), nullable=False)
    file_path = Column(String(500), nullable=True)
    file_type = Column(String(120), nullable=True)
    original_file_name = Column(String(255), nullable=True)
    expires_at = Column(DateTime, nullable=False)
    uploaded_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    company = relationship("Company")


class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True) # e.g. "super_admin"
    label = Column(String(50)) # e.g. "Super Admin Global"
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, index=True)
    permissions_json = Column(Text, nullable=True)
    menu_order_json = Column(Text, nullable=True)
    is_system = Column(Boolean, default=False)
    base_role_name = Column(String(50), nullable=True, index=True)
    auto_assign_leads = Column(Boolean, default=False)
    assignable_role_ids_json = Column(Text, nullable=True)
    advisor_tracking_enabled = Column(Boolean, default=False)
    tracked_advisor_ids_json = Column(Text, nullable=True)

class CarBrand(Base):
    __tablename__ = "car_brands"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    logo_url = Column(String(500), nullable=True)
    
    models = relationship("CarModel", back_populates="brand")

class CarModel(Base):
    __tablename__ = "car_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    brand_id = Column(Integer, ForeignKey("car_brands.id"))
    
    brand = relationship("CarBrand", back_populates="models")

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

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    source = Column(String(50), default=LeadSource.WEB) 
    status = Column(String(50), default=LeadStatus.NEW)
    status_updated_at = Column(DateTime, default=datetime.datetime.utcnow) # Track when status changed
    message = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    has_unread_reply = Column(Integer, default=0)
    last_reply_at = Column(DateTime, nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    deleted_reason = Column(Text, nullable=True)
    deleted_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    company_id = Column(Integer, ForeignKey("companies.id"))
    company = relationship("Company", back_populates="leads")
    
    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_to = relationship("User", foreign_keys=[assigned_to_id], back_populates="leads")
    
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by = relationship("User", foreign_keys=[created_by_id], back_populates="leads_created")
    deleted_by = relationship("User", foreign_keys=[deleted_by_id])

    history = relationship("LeadHistory", back_populates="lead")
    conversation = relationship("Conversation", back_populates="lead", uselist=False)
    process_detail = relationship("LeadProcessDetail", back_populates="lead", uselist=False)
    notes = relationship("LeadNote", back_populates="lead", cascade="all, delete-orphan")
    files = relationship("LeadFile", back_populates="lead", cascade="all, delete-orphan")
    purchase_options = relationship("PurchaseOption", back_populates="lead", cascade="all, delete-orphan")
    supervisor_links = relationship("LeadSupervisor", back_populates="lead", cascade="all, delete-orphan")
    supervisors = relationship(
        "User",
        secondary="lead_supervisors",
        primaryjoin="Lead.id == LeadSupervisor.lead_id",
        secondaryjoin="User.id == LeadSupervisor.user_id",
        back_populates="supervised_leads",
        overlaps="supervisor_links,lead,supervisor,assigned_by"
    )

    @property
    def supervisor_ids(self):
        return [user.id for user in (self.supervisors or [])]


class LeadSupervisor(Base):
    __tablename__ = "lead_supervisors"

    lead_id = Column(Integer, ForeignKey("leads.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    assigned_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    lead = relationship("Lead", back_populates="supervisor_links", overlaps="supervisors")
    supervisor = relationship("User", foreign_keys=[user_id], overlaps="supervised_leads,supervisors")
    assigned_by = relationship("User", foreign_keys=[assigned_by_id])

class LeadNote(Base):
    __tablename__ = "lead_notes"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    lead = relationship("Lead", back_populates="notes")
    user = relationship("User")

class LeadFile(Base):
    __tablename__ = "lead_files"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_type = Column(String(50), nullable=True) # e.g., image/png, application/pdf
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    lead = relationship("Lead", back_populates="files")
    user = relationship("User")

class LeadHistory(Base):
    __tablename__ = "lead_history"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # changes can be system too
    previous_status = Column(String(50))
    new_status = Column(String(50))
    comment = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    lead = relationship("Lead", back_populates="history")
    user = relationship("User")

class LeadProcessDetail(Base):
    __tablename__ = "lead_process_details"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True)
    has_vehicle = Column(Boolean, default=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True) # Si tiene el vehículo
    desired_vehicle = Column(String(200), nullable=True) # Si no lo tiene
    business_sheet_url = Column(String(500), nullable=True) # Ruta del archivo
    reservation_amount = Column(Integer, nullable=True)
    credit_used_amount = Column(Integer, nullable=True)
    reservation_payment_method = Column(String(50), nullable=True)
    delivery_documents_complete = Column(Boolean, default=False, nullable=False)
    delivery_road_kit = Column(Boolean, default=False, nullable=False)
    delivery_basic_tools = Column(Boolean, default=False, nullable=False)
    delivery_credit_disbursement = Column(Boolean, default=False, nullable=False)
    delivery_scheduled_at = Column(DateTime, nullable=True)
    delivery_scheduled_note = Column(String(255), nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    lead = relationship("Lead", back_populates="process_detail")
    vehicle = relationship("Vehicle")

class PurchaseOption(Base):
    __tablename__ = "purchase_options"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    photos = Column(JSON, nullable=True)
    decision_status = Column(String(30), default="pending")
    decision_note = Column(Text, nullable=True)
    decision_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    decision_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    lead = relationship("Lead", back_populates="purchase_options")
    user = relationship("User", foreign_keys=[user_id])
    decision_user = relationship("User", foreign_keys=[decision_user_id])

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True)
    full_name = Column(String(150), nullable=True) # Nombre Completo
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True, nullable=False)
    # role = Column(String(50)) # Deprecated in favor of role_id
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    is_active = Column(Integer, default=1)
    auto_assign_leads = Column(Boolean, default=False, nullable=False)
    lead_reassignment_enabled = Column(Boolean, default=False, nullable=False)
    advisor_tracking_enabled = Column(Boolean, default=False, nullable=False)
    tracked_advisor_ids_json = Column(Text, nullable=True)
    ecard_enabled = Column(Boolean, default=False, nullable=False)
    ecard_slug = Column(String(120), nullable=True, index=True)
    ecard_photo_url = Column(String(500), nullable=True)
    ecard_position = Column(String(120), nullable=True)
    ecard_display_email = Column(String(150), nullable=True)
    ecard_display_phone = Column(String(80), nullable=True)
    ecard_headline = Column(String(180), nullable=True)
    ecard_headline_highlight = Column(String(80), nullable=True)
    ecard_subheadline = Column(String(250), nullable=True)
    ecard_visit_title = Column(String(160), nullable=True)
    ecard_visit_text = Column(String(250), nullable=True)
    ecard_footer_label_1 = Column(String(80), nullable=True)
    ecard_footer_label_2 = Column(String(80), nullable=True)
    ecard_footer_label_3 = Column(String(80), nullable=True)
    ecard_show_instagram = Column(Boolean, default=False, nullable=False)
    ecard_instagram_url = Column(String(500), nullable=True)
    ecard_show_facebook = Column(Boolean, default=False, nullable=False)
    ecard_facebook_url = Column(String(500), nullable=True)
    ecard_show_tiktok = Column(Boolean, default=False, nullable=False)
    ecard_tiktok_url = Column(String(500), nullable=True)
    ecard_show_whatsapp = Column(Boolean, default=True, nullable=False)
    ecard_whatsapp_url = Column(String(500), nullable=True)
    ecard_header_color = Column(String(50), nullable=True)
    ecard_header_text_color = Column(String(50), nullable=True)
    ecard_card_color = Column(String(50), nullable=True)
    ecard_text_color = Column(String(50), nullable=True)
    ecard_accent_color = Column(String(50), nullable=True)
    commission_percentage = Column(Integer, default=0) # e.g. 5 for 5%
    
    # New fields
    base_salary = Column(Integer, nullable=True) # Sueldo base
    payment_dates = Column(String(100), nullable=True) # Fechas de pago e.g. "15 y 30"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_active = Column(DateTime, default=datetime.datetime.utcnow)
    
    company = relationship("Company", back_populates="users")
    role = relationship("Role") # Relationship to Role model
    leads = relationship("Lead", foreign_keys="[Lead.assigned_to_id]", back_populates="assigned_to")
    leads_created = relationship("Lead", foreign_keys="[Lead.created_by_id]", back_populates="created_by")
    supervised_leads = relationship(
        "Lead",
        secondary="lead_supervisors",
        primaryjoin="User.id == LeadSupervisor.user_id",
        secondaryjoin="Lead.id == LeadSupervisor.lead_id",
        back_populates="supervisors",
        overlaps="supervisor_links,lead,supervisor,assigned_by"
    )
    sales = relationship("Sale", foreign_keys="[Sale.seller_id]", back_populates="seller")

class SaleStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), unique=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    purchase_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    credit_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    seller_type = Column(String(20), default="internal")
    external_seller_name = Column(String(150), nullable=True)
    tax_transaction_type = Column(String(50), default="intermediacion")
    tax_transfer_to_cars = Column(String(20), nullable=True)
    tax_seller_name = Column(String(180), nullable=True)
    tax_seller_document = Column(String(60), nullable=True)
    tax_seller_email = Column(String(150), nullable=True)
    tax_seller_address = Column(String(250), nullable=True)
    tax_seller_phone = Column(String(60), nullable=True)
    tax_seller_payment_method = Column(String(120), nullable=True)
    tax_buyer_name = Column(String(180), nullable=True)
    tax_buyer_document = Column(String(60), nullable=True)
    tax_buyer_email = Column(String(150), nullable=True)
    tax_buyer_address = Column(String(250), nullable=True)
    tax_buyer_phone = Column(String(60), nullable=True)
    tax_buyer_payment_method = Column(String(120), nullable=True)
    tax_buyer_financing_entity = Column(String(150), nullable=True)
    
    sale_price = Column(Integer) # Final price sold
    seller_commission_mode = Column(String(20), nullable=True)
    commission_percentage = Column(Float, default=0) # Snapshot of % at time of sale
    commission_amount = Column(Integer) # Calculated amount
    purchase_commission_mode = Column(String(20), nullable=True)
    purchase_commission_percentage = Column(Float, default=0)
    purchase_commission_amount = Column(Integer, default=0)
    credit_commission_mode = Column(String(20), nullable=True)
    credit_commission_percentage = Column(Float, default=0)
    credit_commission_amount = Column(Integer, default=0)
    net_revenue = Column(Integer) # sale_price - commission_amount
    
    status = Column(String(50), default=SaleStatus.PENDING)
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    sale_date = Column(DateTime, default=datetime.datetime.utcnow)
    
    vehicle = relationship("Vehicle")
    lead = relationship("Lead")
    seller = relationship("User", foreign_keys=[seller_id], back_populates="sales")
    purchase_manager = relationship("User", foreign_keys=[purchase_manager_id])
    credit_manager = relationship("User", foreign_keys=[credit_manager_id])
    company = relationship("Company")
    approved_by = relationship("User", foreign_keys=[approved_by_id])
    payment_receipts = relationship("PaymentReceipt", back_populates="sale", cascade="all, delete-orphan")
    attachments = relationship("SaleAttachment", back_populates="sale", cascade="all, delete-orphan")


class CompanyBackupJob(Base):
    __tablename__ = 'company_backup_jobs'
    id = Column(String(32), primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    kind = Column(String(20), nullable=False)
    state = Column(String(20), nullable=False, default='queued', index=True)
    backup_id = Column(String(40), nullable=True)
    requested_by = Column(Integer, nullable=True)
    worker_token = Column(String(32), nullable=True)
    message = Column(String(1000), nullable=False, default='En cola')
    attempts = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    heartbeat_at = Column(DateTime, nullable=True)
    lease_expires_at = Column(DateTime, nullable=True, index=True)


class CompanyWebsiteContent(Base):
    __tablename__ = 'company_website_content'
    company_id = Column(Integer, ForeignKey('companies.id'), primary_key=True)
    website_content = Column(JSON, nullable=False, default=dict)
    revision = Column(Integer, nullable=False, default=0)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_by_id = Column(Integer, nullable=True)


class FinanceCatalogEntry(Base):
    __tablename__ = "finance_catalog_entries"
    __table_args__ = (UniqueConstraint('company_id', 'kind', 'code', name='uq_finance_catalog_code'),)
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    kind = Column(String(20), nullable=False)
    code = Column(String(200), nullable=False)
    label = Column(String(180), nullable=False)
    category_code = Column(String(50), nullable=True)
    movement_type = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)


class FinancialAccount(Base):
    __tablename__ = "financial_accounts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    name = Column(String(120), nullable=False)
    account_type = Column(String(30), nullable=False, default="bank")
    institution = Column(String(120), nullable=True)
    last_four = Column(String(4), nullable=True)
    opening_balance = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    company = relationship("Company")
    receipts = relationship("PaymentReceipt", back_populates="account")


class PaymentReceipt(Base):
    __tablename__ = "payment_receipts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    sale_id = Column(Integer, ForeignKey("sales.id"), index=True, nullable=True)
    account_id = Column(Integer, ForeignKey("financial_accounts.id"), index=True, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    display_name = Column(String(180), nullable=True)
    customer_name = Column(String(180), nullable=True)
    customer_document = Column(String(80), nullable=True)
    concept = Column(String(200), nullable=True)
    movement_type = Column(String(20), default="income")
    receipt_number = Column(String(120), nullable=True)
    payment_date = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    amount = Column(Integer, nullable=False, default=0)
    category = Column(String(50), default="sale_payment")
    notes = Column(Text, nullable=True)
    payment_method = Column(String(30), nullable=True)
    bank = Column(String(80), nullable=True)
    file_name = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)
    file_type = Column(String(120), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    sale = relationship("Sale", back_populates="payment_receipts")
    company = relationship("Company")
    user = relationship("User")
    account = relationship("FinancialAccount", back_populates="receipts")


class SaleAttachment(Base):
    __tablename__ = "sale_attachments"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    sale_id = Column(Integer, ForeignKey("sales.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(120), nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    sale = relationship("Sale", back_populates="attachments")
    company = relationship("Company")
    user = relationship("User")


class TaxReportEntry(Base):
    __tablename__ = "tax_report_entries"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    month = Column(String(20), nullable=True)
    year = Column(Integer, nullable=True)
    make = Column(String(120), nullable=True)
    reference = Column(String(160), nullable=True)
    plate = Column(String(30), nullable=True)
    model_year = Column(Integer, nullable=True)
    purchase_price = Column(Integer, default=0)
    sale_price = Column(Integer, default=0)
    transaction_type = Column(String(50), nullable=True)
    transfer_to_cars = Column(String(20), nullable=True)
    seller_name = Column(String(180), nullable=True)
    seller_document = Column(String(60), nullable=True)
    seller_email = Column(String(150), nullable=True)
    seller_address = Column(String(250), nullable=True)
    seller_phone = Column(String(60), nullable=True)
    seller_payment_method = Column(String(120), nullable=True)
    buyer_name = Column(String(180), nullable=True)
    buyer_document = Column(String(60), nullable=True)
    buyer_email = Column(String(150), nullable=True)
    buyer_address = Column(String(250), nullable=True)
    buyer_phone = Column(String(60), nullable=True)
    buyer_payment_method = Column(String(120), nullable=True)
    buyer_financing_entity = Column(String(150), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    company = relationship("Company")

class NotificationType(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    SUCCESS = "success"
    ERROR = "error"

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(100))
    message = Column(String(500))
    type = Column(String(20), default=NotificationType.INFO)
    is_read = Column(Integer, default=0) # 0: unread, 1: read
    link = Column(String(200), nullable=True) # Optional link to resource
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", backref="notifications")

class LeadReminder(Base):
    __tablename__ = "lead_reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    lead_id = Column(Integer, ForeignKey("leads.id"))
    reminder_date = Column(DateTime)
    note = Column(String(500))
    is_completed = Column(Integer, default=0) # 0: pending, 1: completed/notified
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", backref="reminders")
    lead = relationship("Lead", backref="reminders")


class LeadAppointment(Base):
    __tablename__ = "lead_appointments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    appointment_date = Column(DateTime, nullable=False, index=True)
    title = Column(String(200), nullable=True)
    note = Column(String(500), nullable=True)
    status = Column(String(30), default="scheduled", nullable=False)
    is_notified = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", backref="appointments")
    lead = relationship("Lead", backref="appointments")

class AutomationRule(Base):
    __tablename__ = "automation_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    event_type = Column(String(50)) # 'time_in_status', 'status_change', 'general'
    condition_value = Column(String(50)) # e.g. 'new', 'contacted' (the status to watch)
    time_value = Column(Integer, default=0)
    time_unit = Column(String(20), default='minutes') # 'minutes', 'hours', 'days'
    
    recipient_type = Column(String(50)) # 'assigned_advisor', 'all_admins', 'specific_user'
    specific_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    company_id = Column(Integer, ForeignKey("companies.id")) # specific to company
    
    is_repeating = Column(Boolean, default=False)
    repeat_interval = Column(Integer, default=0) # in minutes
    reassign_after_alerts_enabled = Column(Boolean, default=False)
    reassign_after_alerts_count = Column(Integer, default=0)
    reassign_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    is_active = Column(Integer, default=1) # 1: active, 0: inactive
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class SentAlertLog(Base):
    __tablename__ = "sent_alert_logs"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("automation_rules.id"))
    lead_id = Column(Integer, ForeignKey("leads.id"))
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)


class AlertRuleProgress(Base):
    """Operational cursor, committed atomically with each alert batch.

    No foreign keys: restoring/deleting business records must not be blocked by
    transient worker state. IDs are always checked against the live rule.
    """
    __tablename__ = "alert_rule_progress"
    rule_id = Column(Integer, primary_key=True)
    company_id = Column(Integer, nullable=False, index=True)
    last_lead_id = Column(Integer, nullable=False, default=0)
    cycle_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)
    processed_count = Column(Integer, nullable=False, default=0)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)



class IntegrationSettings(Base):
    __tablename__ = "integration_settings"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), unique=True)
    
    # Facebook
    facebook_access_token = Column(Text, nullable=True)
    facebook_pixel_id = Column(String(100), nullable=True)
    
    # Instagram
    instagram_access_token = Column(Text, nullable=True)
    
    # TikTok
    tiktok_access_token = Column(Text, nullable=True)
    tiktok_pixel_id = Column(String(100), nullable=True)
    
    # WhatsApp
    whatsapp_api_key = Column(Text, nullable=True)
    whatsapp_phone_number_id = Column(String(100), nullable=True)
    whatsapp_sales_phone_number_id = Column(String(100), nullable=True)
    whatsapp_purchases_phone_number_id = Column(String(100), nullable=True)
    whatsapp_documents_enabled = Column(Boolean, default=True)
    whatsapp_calling_enabled = Column(Boolean, default=False)
    whatsapp_calling_mode = Column(String(40), default="whatsapp_link")
    whatsapp_calling_provider_url = Column(String(500), nullable=True)
    whatsapp_calling_provider_token = Column(Text, nullable=True)
    whatsapp_sales_agent_name = Column(String(120), nullable=True)
    whatsapp_sales_agent_prompt = Column(Text, nullable=True)
    whatsapp_purchases_agent_name = Column(String(120), nullable=True)
    whatsapp_purchases_agent_prompt = Column(Text, nullable=True)
    
    # ChatGPT
    openai_api_key = Column(Text, nullable=True)
    gw_model = Column(String(50), default="gpt-4o")
    chatbot_bot_name = Column(String(120), default="Jennifer Quimbayo")
    chatbot_typing_min_ms = Column(Integer, default=7000)
    chatbot_typing_max_ms = Column(Integer, default=18000)

    # Gmail
    gmail_enabled = Column(Boolean, default=False)
    gmail_client_id = Column(Text, nullable=True)
    gmail_client_secret = Column(Text, nullable=True)
    gmail_redirect_uri = Column(String(500), nullable=True)
    gmail_refresh_token = Column(Text, nullable=True)
    gmail_monitored_sender = Column(String(255), nullable=True)
    gmail_label = Column(String(120), nullable=True)
    gmail_sync_days = Column(Integer, default=7)
    gmail_sync_max_results = Column(Integer, default=20)
    smtp_enabled = Column(Boolean, default=False)
    smtp_host = Column(String(255), nullable=True)
    smtp_port = Column(Integer, default=587)
    smtp_username = Column(String(255), nullable=True)
    smtp_password = Column(Text, nullable=True)
    smtp_from = Column(String(255), nullable=True)
    smtp_use_tls = Column(Boolean, default=True)
    smtp_always_recipients = Column(Text, nullable=True)

    company = relationship("Company", back_populates="integration_settings")


class GmailProcessedMessage(Base):
    __tablename__ = "gmail_processed_messages"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    gmail_message_id = Column(String(255), unique=True, index=True, nullable=False)
    gmail_thread_id = Column(String(255), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    credit_application_id = Column(Integer, ForeignKey("credit_applications.id"), nullable=True)
    sender = Column(String(255), nullable=True)
    subject = Column(String(500), nullable=True)
    summary = Column(Text, nullable=True)
    processed_at = Column(DateTime, default=datetime.datetime.utcnow)

    company = relationship("Company")
    lead = relationship("Lead")
    credit_application = relationship("CreditApplication")




class VehicleStatus(str, enum.Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    SOLD = "sold"

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    make = Column(String(100)) # Marca o (Marca y Modelo combinados)
    model = Column(String(100), nullable=True) # Modelo (ahora opcional)
    year = Column(Integer) # Año
    price = Column(Integer) # Precio de Venta
    purchase_price = Column(Integer, nullable=True) # PRECIO COMPRA
    faseco = Column(Integer, nullable=True) # FASECO
    plate = Column(String(20), index=True) # Placa
    mileage = Column(Integer, nullable=True) # Kilómetros
    color = Column(String(50), nullable=True) # Color
    fuel_type = Column(String(50), nullable=True) # Combustible
    transmission = Column(String(50), nullable=True) # Transmisión
    engine = Column(String(50), nullable=True) # Motor
    soat = Column(DateTime, nullable=True) # Soat (Vencimiento)
    tecno = Column(DateTime, nullable=True) # Tecno (Vencimiento)
    internal_code = Column(String(50), nullable=True) # Cod
    location = Column(String(100), nullable=True) # Ubicación
    description = Column(Text, nullable=True)
    status = Column(String(50), default="available") # available, reserved, sold
    photos = Column(JSON, nullable=True) # List of image URLs
    
    company_id = Column(Integer, ForeignKey("companies.id"))
    company = relationship("Company", back_populates="vehicles")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    last_message_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    lead = relationship("Lead", back_populates="conversation")
    company = relationship("Company")
    messages = relationship("Message", back_populates="conversation")

class MessageType(str, enum.Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    document = "document"
    AUDIO = "audio"
    OTHER = "other"

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    sender_type = Column(String(50)) # 'user' or 'lead'
    content = Column(String(2000), nullable=True) # Text content or Caption
    media_url = Column(String(1000), nullable=True)
    message_type = Column(String(20), default=MessageType.TEXT) # text, image, etc
    whatsapp_message_id = Column(String(100), nullable=True)
    status = Column(String(20), default="sent") # sent, delivered, read
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="messages")


class CreditStatus(str, enum.Enum):
    PENDING = "pending" # Solicitud Recibida
    IN_REVIEW = "in_review" # En Estudio
    APPROVED = "approved" # Aprobado
    REJECTED = "rejected" # Rechazado
    COMPLETED = "completed" # Finalizado/Vendido

class CreditApplication(Base):
    __tablename__ = "credit_applications"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)
    client_name = Column(String(100))
    phone = Column(String(50))
    email = Column(String(100), nullable=True)
    
    # Financial Profile
    desired_vehicle = Column(Text, nullable=True) # e.g. "Mazda 3 2020"
    monthly_income = Column(Integer, nullable=True)
    other_income = Column(Integer, default=0)
    occupation = Column(String(50)) # Empleado, Independiente, Pensionado
    application_mode = Column(String(50), default="individual") # Individual, Conjoint
    down_payment = Column(Integer, default=0) # Cuota inicial disponible
    approved_amount = Column(Integer, nullable=True)
    approval_percentage = Column(Integer, nullable=True)
    approved_down_payment = Column(Integer, nullable=True)
    purchase_vehicle_name = Column(String(120), nullable=True)
    purchase_vehicle_model = Column(String(120), nullable=True)
    purchase_vehicle_year = Column(Integer, nullable=True)
    purchase_vehicle_plate = Column(String(30), nullable=True)
    purchase_vehicle_mileage = Column(Integer, nullable=True)
    purchase_vehicle_location = Column(String(120), nullable=True)
    purchase_price = Column(Integer, nullable=True)
    purchase_sale_price = Column(Integer, nullable=True)
    purchase_expenses = Column(JSON, nullable=True)
    
    status = Column(String(50), default=CreditStatus.PENDING)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    company_id = Column(Integer, ForeignKey("companies.id"))
    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    lead = relationship("Lead")
    company = relationship("Company")
    assigned_to = relationship("User")

class InternalMessage(Base):
    __tablename__ = "internal_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    sender_id = Column(Integer, ForeignKey("users.id"))
    recipient_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Valid for DMs, Null for Broadcast
    content = Column(String(2000))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    company = relationship("Company")
    sender = relationship("User", foreign_keys=[sender_id])
    recipient = relationship("User", foreign_keys=[recipient_id])

class PublicChatSession(Base):
    __tablename__ = "public_chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_token = Column(String(120), unique=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    source_page = Column(String(200), nullable=True)  # e.g. "/autos", "/autos/12"
    status = Column(String(30), default="active")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    company = relationship("Company")
    lead = relationship("Lead")
    messages = relationship("PublicChatMessage", back_populates="session", cascade="all, delete-orphan")

class PublicChatMessage(Base):
    __tablename__ = "public_chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("public_chat_sessions.id"))
    role = Column(String(20))  # system, user, assistant
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("PublicChatSession", back_populates="messages")


class ChannelChatSession(Base):
    __tablename__ = "channel_chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    source = Column(String(50), nullable=False, index=True)
    external_user_id = Column(String(120), nullable=False, index=True)
    recipient_id = Column(String(120), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    last_message_at = Column(DateTime, default=datetime.datetime.utcnow)

    company = relationship("Company")
    lead = relationship("Lead")
    conversation = relationship("Conversation")

class WhatsappHumanHandoff(Base):
    __tablename__ = "whatsapp_human_handoffs"
    __table_args__ = (UniqueConstraint("company_id", "phone", name="uq_whatsapp_human_company_phone"),)

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    phone = Column(String(120), nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)


class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Que usuario hizo la accion. Null = Sistema
    action = Column(String(50)) # e.g. "LOGIN", "CREATE_VEHICLE", "UPDATE_LEAD", "DELETE_USER"
    entity_type = Column(String(50), nullable=True) # e.g. "Vehicle", "Lead", "User", "Auth"
    entity_id = Column(Integer, nullable=True) # El ID del registro afectado
    details = Column(Text, nullable=True) # Descripcion libre o JSON stringified con los cambios
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User")
    company = relationship("Company")


class MonthlyGoal(Base):
    __tablename__ = "monthly_goals"
    __table_args__ = (
        UniqueConstraint("company_id", "user_id", "goal_type", "goal_month", name="uq_monthly_goal_user_period"),
    )

    id = Column(Integer, primary_key=True, index=True)
    sequence_number = Column(Integer, nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    goal_type = Column(String(30), nullable=False, index=True)
    goal_month = Column(Date, nullable=False, index=True)
    target_count = Column(Integer, nullable=False, default=0)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

    company = relationship("Company", foreign_keys=[company_id])
    user = relationship("User", foreign_keys=[user_id])
    created_by = relationship("User", foreign_keys=[created_by_id])
    updated_by = relationship("User", foreign_keys=[updated_by_id])
