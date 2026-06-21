"""
NeoBank Platform - ER Diagram & Class Diagram Generator
Generates high-quality PNG images and PDF documents.
Developer: Ritik Shekhar Parida (ID: 584355)
"""

import os
from PIL import Image, ImageDraw, ImageFont

# ============================================================
# CONFIGURATION
# ============================================================
WORKSPACE = r"c:\Users\ritik\Downloads\ritik-main"

# Colors (RGB)
DEEP_NAVY = (11, 25, 41)
NAVY = (26, 54, 93)
TEAL = (0, 188, 212)
SLATE_BLUE = (43, 108, 176)
WARM_GOLD = (245, 166, 35)
CHARCOAL = (45, 55, 72)
WHITE = (255, 255, 255)
LIGHT_BG = (247, 250, 252)
CARD_BG = (255, 255, 255)
CARD_BORDER = (200, 215, 230)
PK_COLOR = (220, 38, 38)      # Red for PK
FK_COLOR = (37, 99, 235)      # Blue for FK
FIELD_BG = (248, 250, 252)
HEADER_GREEN = (16, 185, 129)  # For entity header
HEADER_PURPLE = (124, 58, 237) # For class header
RELATIONSHIP_LINE = (100, 116, 139)
ENUM_BG = (255, 247, 237)
ENUM_BORDER = (251, 191, 36)

# Try to use a nice font, fallback to default
def get_font(size, bold=False):
    font_names = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()

FONT_TITLE = get_font(42, bold=True)
FONT_SUBTITLE = get_font(24, bold=True)
FONT_TABLE_HEADER = get_font(18, bold=True)
FONT_TABLE_FIELD = get_font(14)
FONT_TABLE_FIELD_BOLD = get_font(14, bold=True)
FONT_SMALL = get_font(12)
FONT_SMALL_BOLD = get_font(12, bold=True)
FONT_LABEL = get_font(16, bold=True)
FONT_REL = get_font(13, bold=True)
FONT_LEGEND = get_font(15)
FONT_LEGEND_BOLD = get_font(15, bold=True)
FONT_WATERMARK = get_font(11)
FONT_SECTION = get_font(28, bold=True)


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def text_width(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def text_height(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[3] - bbox[1]


# ============================================================
# ER DIAGRAM
# ============================================================
def generate_er_diagram():
    print("Generating ER Diagram...")
    
    # Define all entities with their fields
    entities = {
        "users": {
            "color": (16, 185, 129),  # Emerald
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("email", "VARCHAR(255)", "UQ", "NOT NULL"),
                ("password_hash", "VARCHAR(255)", "", "NOT NULL"),
                ("full_name", "VARCHAR(255)", "", "NOT NULL"),
                ("role", "ENUM", "", "'ADMIN','CUSTOMER'"),
                ("is_active", "BOOLEAN", "", "DEFAULT TRUE"),
                ("aadhaar_number", "VARCHAR(12)", "UQ", "NOT NULL"),
                ("pan_number", "VARCHAR(10)", "UQ", "NOT NULL"),
                ("created_at", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "accounts": {
            "color": (37, 99, 235),  # Blue
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("user_id", "BIGINT", "FK", "-> users(id)"),
                ("account_number", "VARCHAR(20)", "UQ", "NOT NULL"),
                ("balance", "DECIMAL(15,2)", "", "DEFAULT 0.00"),
                ("account_type", "ENUM", "", "'SAVINGS','CURRENT'"),
                ("account_status", "VARCHAR(30)", "", "DEFAULT 'PENDING'"),
                ("is_active", "BOOLEAN", "", "DEFAULT FALSE"),
                ("created_at", "TIMESTAMP", "", ""),
            ]
        },
        "transactions": {
            "color": (239, 68, 68),  # Red
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("account_id", "BIGINT", "FK", "-> accounts(id)"),
                ("type", "ENUM", "", "'DEBIT','CREDIT','TRANSFER'"),
                ("amount", "DECIMAL(15,2)", "", "CHECK > 0"),
                ("description", "VARCHAR(500)", "", "NULLABLE"),
                ("balance_after", "DECIMAL(15,2)", "", "NOT NULL"),
                ("transaction_date", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "budgets": {
            "color": (168, 85, 247),  # Purple
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("user_id", "BIGINT", "FK", "-> users(id)"),
                ("category", "ENUM", "", "6 categories"),
                ("budget_month", "DATE", "", "NOT NULL"),
                ("limit_amount", "DECIMAL(15,2)", "", "CHECK > 0"),
                ("created_at", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "bills": {
            "color": (245, 158, 11),  # Amber
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("user_id", "BIGINT", "FK", "-> users(id)"),
                ("biller_name", "VARCHAR(255)", "", "NOT NULL"),
                ("amount", "DECIMAL(15,2)", "", "CHECK > 0"),
                ("due_date", "DATE", "", "NOT NULL"),
                ("status", "ENUM", "", "'PENDING','PAID','OVERDUE'"),
                ("created_at", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "rewards": {
            "color": (236, 72, 153),  # Pink
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("user_id", "BIGINT", "FK,UQ", "-> users(id) UNIQUE"),
                ("points_balance", "INT", "", "DEFAULT 0, CHECK >= 0"),
                ("last_updated", "TIMESTAMP", "", "ON UPDATE NOW()"),
            ]
        },
        "loan_products": {
            "color": (20, 184, 166),  # Teal
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("product_name", "VARCHAR(255)", "UQ", "NOT NULL"),
                ("min_amount", "DECIMAL(15,2)", "", "CHECK > 0"),
                ("max_amount", "DECIMAL(15,2)", "", "CHECK > min"),
                ("annual_interest_rate", "DECIMAL(5,2)", "", "CHECK > 0"),
                ("allowed_tenures", "VARCHAR(255)", "", "NOT NULL"),
                ("created_at", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "loan_applications": {
            "color": (99, 102, 241),  # Indigo
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("user_id", "BIGINT", "FK", "-> users(id)"),
                ("loan_product_id", "BIGINT", "FK", "-> loan_products(id)"),
                ("requested_amount", "DECIMAL(15,2)", "", "NOT NULL"),
                ("requested_tenure", "INT", "", "NOT NULL"),
                ("status", "ENUM", "", "'PENDING','APPROVED','REJECTED'"),
                ("admin_remarks", "VARCHAR(500)", "", "NULLABLE"),
                ("applied_at", "TIMESTAMP", "", "DEFAULT NOW()"),
                ("decided_at", "TIMESTAMP", "", "NULLABLE"),
            ]
        },
        "loan_accounts": {
            "color": (6, 182, 212),  # Cyan
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("loan_application_id", "BIGINT", "FK,UQ", "-> loan_apps(id)"),
                ("user_id", "BIGINT", "FK", "-> users(id)"),
                ("principal_amount", "DECIMAL(15,2)", "", "NOT NULL"),
                ("annual_interest_rate", "DECIMAL(5,2)", "", "NOT NULL"),
                ("tenure_months", "INT", "", "NOT NULL"),
                ("emi_amount", "DECIMAL(15,2)", "", "NOT NULL"),
                ("disbursed_at", "TIMESTAMP", "", "DEFAULT NOW()"),
            ]
        },
        "loan_repayments": {
            "color": (244, 63, 94),  # Rose
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("loan_account_id", "BIGINT", "FK", "-> loan_accounts(id)"),
                ("instalment_number", "INT", "", "NOT NULL"),
                ("due_date", "DATE", "", "NOT NULL"),
                ("emi_amount", "DECIMAL(15,2)", "", "NOT NULL"),
                ("principal_component", "DECIMAL(15,2)", "", "NOT NULL"),
                ("interest_component", "DECIMAL(15,2)", "", "NOT NULL"),
                ("payment_status", "ENUM", "", "'PENDING','PAID','OVERDUE'"),
                ("paid_at", "TIMESTAMP", "", "NULLABLE"),
            ]
        },
        "system_audit_log": {
            "color": (107, 114, 128),  # Gray
            "fields": [
                ("id", "BIGINT", "PK", "AUTO_INCREMENT"),
                ("endpoint", "VARCHAR(500)", "", "NOT NULL"),
                ("http_method", "VARCHAR(10)", "", "NOT NULL"),
                ("response_status", "INT", "", "NOT NULL"),
                ("execution_time_ms", "BIGINT", "", "NOT NULL"),
                ("acting_user_id", "BIGINT", "", "NULLABLE"),
                ("event_timestamp", "TIMESTAMP", "", "DEFAULT NOW()"),
                ("error_message", "VARCHAR(1000)", "", "NULLABLE"),
            ]
        },
    }

    # Relationships: (from_entity, to_entity, label, cardinality_from, cardinality_to)
    relationships = [
        ("accounts", "users", "user_id", "N", "1"),
        ("transactions", "accounts", "account_id", "N", "1"),
        ("budgets", "users", "user_id", "N", "1"),
        ("bills", "users", "user_id", "N", "1"),
        ("rewards", "users", "user_id", "1", "1"),
        ("loan_applications", "users", "user_id", "N", "1"),
        ("loan_applications", "loan_products", "loan_product_id", "N", "1"),
        ("loan_accounts", "loan_applications", "loan_app_id", "1", "1"),
        ("loan_accounts", "users", "user_id", "N", "1"),
        ("loan_repayments", "loan_accounts", "loan_account_id", "N", "1"),
    ]

    # Layout positions (x, y) for each entity box
    # Arrange in a logical layout
    ENTITY_W = 340
    ROW_H_BASE = 22
    HEADER_H = 36
    PADDING = 15

    positions = {
        "users":              (900, 80),
        "accounts":           (460, 80),
        "transactions":       (60, 80),
        "budgets":            (460, 520),
        "bills":              (60, 520),
        "rewards":            (900, 520),
        "loan_products":      (1380, 80),
        "loan_applications":  (1380, 440),
        "loan_accounts":      (1820, 80),
        "loan_repayments":    (1820, 520),
        "system_audit_log":   (60, 920),
    }

    # Calculate entity box heights
    def entity_height(name):
        return HEADER_H + len(entities[name]["fields"]) * ROW_H_BASE + PADDING

    # Image size
    IMG_W = 2520
    IMG_H = 1350

    img = Image.new("RGB", (IMG_W, IMG_H), LIGHT_BG)
    draw = ImageDraw.Draw(img)

    # ---- Background decorations ----
    # Top header bar
    draw.rectangle([0, 0, IMG_W, 60], fill=DEEP_NAVY)
    draw.rectangle([0, 60, IMG_W, 64], fill=TEAL)
    
    # Title
    draw.text((30, 10), "NeoBank Platform - Entity Relationship Diagram", font=FONT_TITLE, fill=WHITE)
    
    # Subtitle line
    draw.text((30, 52), "11 Relational Tables | MySQL 8.0 InnoDB | Developer: Ritik Shekhar Parida (ID: 584355)", 
              font=FONT_SMALL, fill=TEAL)

    # ---- Draw relationship lines FIRST (behind entities) ----
    def get_entity_center(name):
        x, y = positions[name]
        w = ENTITY_W
        h = entity_height(name)
        return (x + w // 2, y + h // 2)

    def get_entity_edge(name, target_name):
        """Get the best edge point to connect to target."""
        x, y = positions[name]
        w = ENTITY_W
        h = entity_height(name)
        cx, cy = x + w // 2, y + h // 2
        tx, ty = get_entity_center(target_name)
        
        # Determine which edge to use
        dx = tx - cx
        dy = ty - cy
        
        if abs(dx) > abs(dy):
            # Horizontal connection
            if dx > 0:
                return (x + w, cy)  # Right edge
            else:
                return (x, cy)      # Left edge
        else:
            # Vertical connection
            if dy > 0:
                return (cx, y + h)  # Bottom edge
            else:
                return (cx, y)      # Top edge

    for from_e, to_e, label, card_from, card_to in relationships:
        p1 = get_entity_edge(from_e, to_e)
        p2 = get_entity_edge(to_e, from_e)
        
        # Draw line with a subtle color
        draw.line([p1, p2], fill=RELATIONSHIP_LINE, width=2)
        
        # Draw cardinality labels
        # Near source
        mx1 = p1[0] + (p2[0] - p1[0]) * 0.15
        my1 = p1[1] + (p2[1] - p1[1]) * 0.15
        card_text_from = "1" if card_from == "1" else "N"
        draw.text((int(mx1) - 5, int(my1) - 18), card_text_from, font=FONT_REL, fill=PK_COLOR)
        
        # Near target
        mx2 = p1[0] + (p2[0] - p1[0]) * 0.85
        my2 = p1[1] + (p2[1] - p1[1]) * 0.85
        card_text_to = "1" if card_to == "1" else "N"
        draw.text((int(mx2) - 5, int(my2) - 18), card_text_to, font=FONT_REL, fill=FK_COLOR)
        
        # Draw small diamond at midpoint
        mx = (p1[0] + p2[0]) // 2
        my = (p1[1] + p2[1]) // 2
        diamond_size = 6
        draw.polygon([
            (mx, my - diamond_size),
            (mx + diamond_size, my),
            (mx, my + diamond_size),
            (mx - diamond_size, my),
        ], fill=WARM_GOLD, outline=CHARCOAL)

    # ---- Draw entity boxes ----
    for name, data in entities.items():
        x, y = positions[name]
        w = ENTITY_W
        h = entity_height(name)
        color = data["color"]
        fields = data["fields"]
        
        # Shadow
        draw_rounded_rect(draw, (x+3, y+3, x+w+3, y+h+3), radius=8, fill=(180, 190, 200))
        
        # Card background
        draw_rounded_rect(draw, (x, y, x+w, y+h), radius=8, fill=CARD_BG, outline=CARD_BORDER, width=1)
        
        # Header bar
        draw_rounded_rect(draw, (x, y, x+w, y+HEADER_H), radius=8, fill=color)
        # Fix bottom corners of header (overlap with rounded rect)
        draw.rectangle([x, y+HEADER_H-8, x+w, y+HEADER_H], fill=color)
        
        # Table icon and name
        draw.text((x + 12, y + 7), name, font=FONT_TABLE_HEADER, fill=WHITE)
        
        # Fields
        for i, (fname, ftype, fkey, fnote) in enumerate(fields):
            fy = y + HEADER_H + i * ROW_H_BASE + 4
            
            # Alternating row background
            if i % 2 == 0:
                draw.rectangle([x+1, fy-2, x+w-1, fy+ROW_H_BASE-4], fill=(248, 250, 252))
            
            # Key badge
            badge_x = x + 10
            if "PK" in fkey:
                draw.rounded_rectangle([badge_x, fy, badge_x+24, fy+15], radius=3, fill=PK_COLOR)
                draw.text((badge_x+3, fy+1), "PK", font=FONT_SMALL_BOLD, fill=WHITE)
                badge_x += 28
            if "FK" in fkey:
                draw.rounded_rectangle([badge_x, fy, badge_x+24, fy+15], radius=3, fill=FK_COLOR)
                draw.text((badge_x+3, fy+1), "FK", font=FONT_SMALL_BOLD, fill=WHITE)
                badge_x += 28
            if "UQ" in fkey:
                draw.rounded_rectangle([badge_x, fy, badge_x+24, fy+15], radius=3, fill=WARM_GOLD)
                draw.text((badge_x+3, fy+1), "UQ", font=FONT_SMALL_BOLD, fill=WHITE)
                badge_x += 28
            
            # Field name
            name_x = x + 78 if fkey else x + 16
            draw.text((name_x, fy), fname, font=FONT_TABLE_FIELD_BOLD, fill=CHARCOAL)
            
            # Type
            type_x = x + 210
            draw.text((type_x, fy+1), ftype, font=FONT_SMALL, fill=(100, 116, 139))

    # ---- Legend ----
    legend_x = 460
    legend_y = 920
    draw_rounded_rect(draw, (legend_x, legend_y, legend_x+500, legend_y+140), radius=8, fill=WHITE, outline=CARD_BORDER, width=1)
    draw.text((legend_x+15, legend_y+8), "LEGEND", font=FONT_LABEL, fill=NAVY)
    draw.rectangle([legend_x+15, legend_y+30, legend_x+485, legend_y+32], fill=TEAL)
    
    # PK badge
    draw.rounded_rectangle([legend_x+15, legend_y+42, legend_x+39, legend_y+57], radius=3, fill=PK_COLOR)
    draw.text((legend_x+18, legend_y+43), "PK", font=FONT_SMALL_BOLD, fill=WHITE)
    draw.text((legend_x+48, legend_y+42), "Primary Key (AUTO_INCREMENT)", font=FONT_LEGEND, fill=CHARCOAL)
    
    # FK badge
    draw.rounded_rectangle([legend_x+15, legend_y+65, legend_x+39, legend_y+80], radius=3, fill=FK_COLOR)
    draw.text((legend_x+18, legend_y+66), "FK", font=FONT_SMALL_BOLD, fill=WHITE)
    draw.text((legend_x+48, legend_y+65), "Foreign Key (Referential Constraint)", font=FONT_LEGEND, fill=CHARCOAL)
    
    # UQ badge
    draw.rounded_rectangle([legend_x+15, legend_y+88, legend_x+39, legend_y+103], radius=3, fill=WARM_GOLD)
    draw.text((legend_x+18, legend_y+89), "UQ", font=FONT_SMALL_BOLD, fill=WHITE)
    draw.text((legend_x+48, legend_y+88), "Unique Constraint", font=FONT_LEGEND, fill=CHARCOAL)
    
    # Relationship line
    draw.line([(legend_x+15, legend_y+118), (legend_x+45, legend_y+118)], fill=RELATIONSHIP_LINE, width=2)
    diamond_x = legend_x + 30
    draw.polygon([
        (diamond_x, legend_y+112), (diamond_x+5, legend_y+118),
        (diamond_x, legend_y+124), (diamond_x-5, legend_y+118)
    ], fill=WARM_GOLD, outline=CHARCOAL)
    draw.text((legend_x+48, legend_y+111), "Relationship (1:N or 1:1)", font=FONT_LEGEND, fill=CHARCOAL)

    # Additional info box
    info_x = 1000
    info_y = 920
    draw_rounded_rect(draw, (info_x, info_y, info_x+700, info_y+140), radius=8, fill=WHITE, outline=CARD_BORDER, width=1)
    draw.text((info_x+15, info_y+8), "DATABASE SPECIFICATIONS", font=FONT_LABEL, fill=NAVY)
    draw.rectangle([info_x+15, info_y+30, info_x+685, info_y+32], fill=TEAL)
    
    specs = [
        "Engine: MySQL 8.0+ InnoDB (ACID Compliant)",
        "Total Tables: 11 Normalized Relational Tables",
        "Indexes: idx_txn_account_date, idx_txn_date, idx_audit_status",
        "Cascading: ON DELETE CASCADE (user-linked), ON DELETE RESTRICT (ledger)",
        "Charset: utf8mb4 / utf8mb4_unicode_ci"
    ]
    for i, spec in enumerate(specs):
        draw.text((info_x+15, info_y+40 + i*20), spec, font=FONT_SMALL, fill=CHARCOAL)

    # Watermark
    draw.text((IMG_W - 450, IMG_H - 25), 
              "NeoBank 360 | Ritik Shekhar Parida | Infosys Bhubaneswar DC Lab 4",
              font=FONT_WATERMARK, fill=(150, 160, 170))

    # Save
    er_path = os.path.join(WORKSPACE, "ER_Diagram.png")
    img.save(er_path, "PNG", quality=95)
    print(f"  ER Diagram saved to: {er_path} ({IMG_W}x{IMG_H}px)")
    return er_path


# ============================================================
# CLASS DIAGRAM
# ============================================================
def generate_class_diagram():
    print("Generating Class Diagram...")
    
    # Define all classes with stereotypes
    classes = {
        # Entities
        "User": {
            "stereotype": "Entity",
            "color": (16, 185, 129),
            "fields": [
                ("- id", "Long"),
                ("- email", "String"),
                ("- passwordHash", "String"),
                ("- fullName", "String"),
                ("- role", "Role"),
                ("- isActive", "Boolean"),
                ("- aadhaarNumber", "String"),
                ("- panNumber", "String"),
                ("- createdAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "Account": {
            "stereotype": "Entity",
            "color": (37, 99, 235),
            "fields": [
                ("- id", "Long"),
                ("- accountNumber", "String"),
                ("- accountType", "AccountType"),
                ("- balance", "BigDecimal"),
                ("- accountStatus", "AccountStatus"),
                ("- isActive", "Boolean"),
                ("- createdAt", "LocalDateTime"),
                ("- user", "User"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
                ("+ getters/setters()", ""),
            ]
        },
        "Transaction": {
            "stereotype": "Entity",
            "color": (239, 68, 68),
            "fields": [
                ("- id", "Long"),
                ("- transactionType", "TransactionType"),
                ("- amount", "BigDecimal"),
                ("- balanceAfter", "BigDecimal"),
                ("- description", "String"),
                ("- transactionDate", "LocalDateTime"),
                ("- account", "Account"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
                ("+ getters/setters()", ""),
            ]
        },
        "Budget": {
            "stereotype": "Entity",
            "color": (168, 85, 247),
            "fields": [
                ("- id", "Long"),
                ("- user", "User"),
                ("- category", "BudgetCategory"),
                ("- budgetMonth", "LocalDate"),
                ("- limitAmount", "BigDecimal"),
                ("- createdAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "Bill": {
            "stereotype": "Entity",
            "color": (245, 158, 11),
            "fields": [
                ("- id", "Long"),
                ("- user", "User"),
                ("- billerName", "String"),
                ("- amount", "BigDecimal"),
                ("- dueDate", "LocalDate"),
                ("- status", "BillStatus"),
                ("- createdAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "Reward": {
            "stereotype": "Entity",
            "color": (236, 72, 153),
            "fields": [
                ("- id", "Long"),
                ("- user", "User"),
                ("- pointsBalance", "Integer"),
                ("- lastUpdated", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
                ("+ preUpdate()", "void"),
            ]
        },
        "LoanProduct": {
            "stereotype": "Entity",
            "color": (20, 184, 166),
            "fields": [
                ("- id", "Long"),
                ("- productName", "String"),
                ("- minAmount", "BigDecimal"),
                ("- maxAmount", "BigDecimal"),
                ("- annualInterestRate", "BigDecimal"),
                ("- allowedTenures", "String"),
                ("- createdAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "LoanApplication": {
            "stereotype": "Entity",
            "color": (99, 102, 241),
            "fields": [
                ("- id", "Long"),
                ("- user", "User"),
                ("- loanProduct", "LoanProduct"),
                ("- requestedAmount", "BigDecimal"),
                ("- requestedTenureMonths", "Integer"),
                ("- status", "LoanStatus"),
                ("- adminRemarks", "String"),
                ("- appliedAt", "LocalDateTime"),
                ("- decidedAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "LoanAccount": {
            "stereotype": "Entity",
            "color": (6, 182, 212),
            "fields": [
                ("- id", "Long"),
                ("- loanApplication", "LoanApplication"),
                ("- user", "User"),
                ("- principalAmount", "BigDecimal"),
                ("- annualInterestRate", "BigDecimal"),
                ("- tenureMonths", "Integer"),
                ("- emiAmount", "BigDecimal"),
                ("- disbursedAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "LoanRepayment": {
            "stereotype": "Entity",
            "color": (244, 63, 94),
            "fields": [
                ("- id", "Long"),
                ("- loanAccount", "LoanAccount"),
                ("- instalmentNumber", "Integer"),
                ("- dueDate", "LocalDate"),
                ("- emiAmount", "BigDecimal"),
                ("- principalComponent", "BigDecimal"),
                ("- interestComponent", "BigDecimal"),
                ("- paymentStatus", "RepaymentStatus"),
                ("- paidAt", "LocalDateTime"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        "SystemAuditLog": {
            "stereotype": "Entity",
            "color": (107, 114, 128),
            "fields": [
                ("- id", "Long"),
                ("- endpoint", "String"),
                ("- httpMethod", "String"),
                ("- responseStatus", "Integer"),
                ("- executionTimeMs", "Long"),
                ("- actingUserId", "Long"),
                ("- eventTimestamp", "LocalDateTime"),
                ("- errorMessage", "String"),
            ],
            "methods": [
                ("+ prePersist()", "void"),
            ]
        },
        # Controllers (compact)
        "AuthController": {
            "stereotype": "RestController",
            "color": (30, 64, 175),
            "fields": [
                ("- authService", "AuthService"),
            ],
            "methods": [
                ("+ register()", "ResponseEntity"),
                ("+ login()", "ResponseEntity"),
            ]
        },
        "AccountController": {
            "stereotype": "RestController",
            "color": (30, 64, 175),
            "fields": [
                ("- accountService", "AccountService"),
            ],
            "methods": [
                ("+ createAccount()", "ResponseEntity"),
                ("+ getAccounts()", "ResponseEntity"),
                ("+ getAccountById()", "ResponseEntity"),
            ]
        },
        "LoanAppController": {
            "stereotype": "RestController",
            "color": (30, 64, 175),
            "fields": [
                ("- loanAppService", "LoanApplicationService"),
            ],
            "methods": [
                ("+ apply()", "ResponseEntity"),
                ("+ decide()", "ResponseEntity"),
                ("+ getByUser()", "ResponseEntity"),
            ]
        },
        "AdminController": {
            "stereotype": "RestController",
            "color": (30, 64, 175),
            "fields": [
                ("- adminService", "AdminService"),
            ],
            "methods": [
                ("+ getDashboard()", "ResponseEntity"),
                ("+ getUsers()", "ResponseEntity"),
                ("+ toggleUser()", "ResponseEntity"),
                ("+ getSystemLogs()", "ResponseEntity"),
            ]
        },
        # Services (compact)
        "AuthService": {
            "stereotype": "Service",
            "color": (5, 150, 105),
            "fields": [
                ("- userRepository", "UserRepository"),
                ("- jwtUtil", "JwtUtil"),
                ("- passwordEncoder", "BCryptPasswordEncoder"),
            ],
            "methods": [
                ("+ register()", "UserDTO"),
                ("+ login()", "JwtResponseDTO"),
            ]
        },
        "AccountService": {
            "stereotype": "Service",
            "color": (5, 150, 105),
            "fields": [
                ("- accountRepo", "AccountRepository"),
            ],
            "methods": [
                ("+ createAccount()", "Account"),
                ("+ getAccounts()", "List<Account>"),
            ]
        },
        "TransactionService": {
            "stereotype": "Service",
            "color": (5, 150, 105),
            "fields": [
                ("- transactionRepo", "TransactionRepository"),
                ("- accountRepo", "AccountRepository"),
            ],
            "methods": [
                ("+ deposit()", "Transaction"),
                ("+ withdraw()", "Transaction"),
            ]
        },
        "EmiCalculatorUtil": {
            "stereotype": "Utility",
            "color": (217, 119, 6),
            "fields": [],
            "methods": [
                ("+ calculateEMI()", "double"),
            ]
        },
        # Security
        "SecurityConfig": {
            "stereotype": "Configuration",
            "color": (127, 29, 29),
            "fields": [
                ("- jwtAuthFilter", "JwtAuthFilter"),
            ],
            "methods": [
                ("+ securityFilterChain()", "SecurityFilterChain"),
                ("+ passwordEncoder()", "BCryptPasswordEncoder"),
            ]
        },
        "JwtAuthFilter": {
            "stereotype": "Component",
            "color": (127, 29, 29),
            "fields": [
                ("- jwtUtil", "JwtUtil"),
                ("- userDetailsService", "UserDetailsService"),
            ],
            "methods": [
                ("# doFilterInternal()", "void"),
            ]
        },
        "JwtUtil": {
            "stereotype": "Component",
            "color": (127, 29, 29),
            "fields": [
                ("- SECRET_KEY", "String"),
            ],
            "methods": [
                ("+ generateToken()", "String"),
                ("+ extractUsername()", "String"),
                ("+ validateToken()", "boolean"),
            ]
        },
        "AuditLogAspect": {
            "stereotype": "Aspect",
            "color": (107, 114, 128),
            "fields": [
                ("- auditLogRepo", "SystemAuditLogRepo"),
            ],
            "methods": [
                ("+ logExecutionTime()", "Object"),
            ]
        },
    }

    # Relationships for class diagram
    class_relationships = [
        # Entity relationships
        ("Account", "User", "@ManyToOne", "composition"),
        ("Transaction", "Account", "@ManyToOne", "composition"),
        ("Budget", "User", "@ManyToOne", "composition"),
        ("Bill", "User", "@ManyToOne", "composition"),
        ("Reward", "User", "@OneToOne", "composition"),
        ("LoanApplication", "User", "@ManyToOne", "composition"),
        ("LoanApplication", "LoanProduct", "@ManyToOne", "association"),
        ("LoanAccount", "LoanApplication", "@OneToOne", "composition"),
        ("LoanAccount", "User", "@ManyToOne", "composition"),
        ("LoanRepayment", "LoanAccount", "@ManyToOne", "composition"),
        # Service -> Repository dependencies
        ("AuthService", "JwtUtil", "uses", "dependency"),
        ("AuthController", "AuthService", "uses", "dependency"),
        ("AccountController", "AccountService", "uses", "dependency"),
        ("LoanAppController", "LoanApplication", "manages", "dependency"),
        ("AdminController", "SystemAuditLog", "reads", "dependency"),
        ("JwtAuthFilter", "JwtUtil", "uses", "dependency"),
        ("SecurityConfig", "JwtAuthFilter", "configures", "dependency"),
        ("AuditLogAspect", "SystemAuditLog", "writes", "dependency"),
    ]

    # Layout positions - grouped by layer
    # Row 1: Entities (top section)
    # Row 2: Controllers + Services + Security
    CLASS_W = 260
    FIELD_H = 17
    METHOD_H = 17
    CLASS_HEADER_H = 40

    def class_height(name):
        data = classes[name]
        fields_count = len(data["fields"])
        methods_count = len(data["methods"])
        h = CLASS_HEADER_H + 2  # header + separator
        h += max(fields_count, 1) * FIELD_H + 4  # fields section
        h += 2  # separator
        h += max(methods_count, 1) * METHOD_H + 4  # methods section
        return h

    # Positions
    class_positions = {
        # Entity Layer - Row 1
        "User":              (780, 80),
        "Account":           (380, 80),
        "Transaction":       (20, 80),
        "Budget":            (380, 380),
        "Bill":              (20, 380),
        "Reward":            (780, 380),
        "LoanProduct":       (1160, 80),
        "LoanApplication":   (1160, 380),
        "LoanAccount":       (1540, 80),
        "LoanRepayment":     (1540, 380),
        "SystemAuditLog":    (1920, 80),
        # Controller Layer - Row 2
        "AuthController":    (20, 690),
        "AccountController": (310, 690),
        "LoanAppController": (610, 690),
        "AdminController":   (910, 690),
        # Service Layer - Row 2
        "AuthService":       (20, 920),
        "AccountService":    (310, 920),
        "TransactionService":(610, 920),
        "EmiCalculatorUtil": (910, 920),
        # Security Layer - Row 2
        "SecurityConfig":    (1220, 690),
        "JwtAuthFilter":     (1520, 690),
        "JwtUtil":           (1820, 690),
        "AuditLogAspect":    (1220, 920),
    }

    IMG_W = 2460
    IMG_H = 1180

    img = Image.new("RGB", (IMG_W, IMG_H), LIGHT_BG)
    draw = ImageDraw.Draw(img)

    # ---- Header ----
    draw.rectangle([0, 0, IMG_W, 60], fill=DEEP_NAVY)
    draw.rectangle([0, 60, IMG_W, 64], fill=TEAL)
    draw.text((30, 10), "NeoBank Platform - UML Class Diagram", font=FONT_TITLE, fill=WHITE)
    draw.text((30, 52), "com.neobank.* | Spring Boot 3.x Architecture | Developer: Ritik Shekhar Parida (ID: 584355)", 
              font=FONT_SMALL, fill=TEAL)

    # ---- Section separators ----
    # Entity section label
    draw.rounded_rectangle([10, 68, 200, 90], radius=4, fill=NAVY)
    draw.text((18, 70), "ENTITY LAYER", font=FONT_SMALL_BOLD, fill=WHITE)

    # Controller/Service section label
    draw.rounded_rectangle([10, 675, 250, 697], radius=4, fill=NAVY)
    draw.text((18, 677), "CONTROLLER / SERVICE / SECURITY LAYER", font=FONT_SMALL_BOLD, fill=WHITE)
    draw.rectangle([0, 670, IMG_W, 672], fill=(220, 230, 240))

    # ---- Draw relationship lines FIRST ----
    for from_c, to_c, label, rel_type in class_relationships:
        if from_c not in class_positions or to_c not in class_positions:
            continue
        
        fx, fy = class_positions[from_c]
        tx, ty = class_positions[to_c]
        fw, fh = CLASS_W, class_height(from_c)
        tw, th = CLASS_W, class_height(to_c)
        
        fcx, fcy = fx + fw//2, fy + fh//2
        tcx, tcy = tx + tw//2, ty + th//2
        
        # Find best edge points
        dx = tcx - fcx
        dy = tcy - fcy
        
        if abs(dx) > abs(dy):
            if dx > 0:
                p1 = (fx + fw, fcy)
                p2 = (tx, tcy)
            else:
                p1 = (fx, fcy)
                p2 = (tx + tw, tcy)
        else:
            if dy > 0:
                p1 = (fcx, fy + fh)
                p2 = (tcx, ty)
            else:
                p1 = (fcx, fy)
                p2 = (tcx, ty + th)
        
        line_color = RELATIONSHIP_LINE if rel_type == "dependency" else (80, 100, 130)
        line_width = 1 if rel_type == "dependency" else 2
        
        draw.line([p1, p2], fill=line_color, width=line_width)
        
        # Draw arrowhead at target
        import math
        angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        arrow_len = 10
        ax1 = p2[0] - arrow_len * math.cos(angle - 0.4)
        ay1 = p2[1] - arrow_len * math.sin(angle - 0.4)
        ax2 = p2[0] - arrow_len * math.cos(angle + 0.4)
        ay2 = p2[1] - arrow_len * math.sin(angle + 0.4)
        draw.polygon([p2, (int(ax1), int(ay1)), (int(ax2), int(ay2))], fill=line_color)

        # Composition diamond at source
        if rel_type == "composition":
            dangle = math.atan2(p2[1]-p1[1], p2[0]-p1[0])
            ds = 7
            dx1 = p1[0] + ds * math.cos(dangle)
            dy1 = p1[1] + ds * math.sin(dangle)
            dx2 = p1[0] + ds * math.cos(dangle + math.pi/2) * 0.5
            dy2 = p1[1] + ds * math.sin(dangle + math.pi/2) * 0.5
            dx3 = p1[0] + ds * math.cos(dangle - math.pi/2) * 0.5
            dy3 = p1[1] + ds * math.sin(dangle - math.pi/2) * 0.5
            draw.polygon([
                p1, (int(dx2), int(dy2)), (int(dx1), int(dy1)), (int(dx3), int(dy3))
            ], fill=NAVY)

    # ---- Draw class boxes ----
    for name, data in classes.items():
        if name not in class_positions:
            continue
        x, y = class_positions[name]
        w = CLASS_W
        h = class_height(name)
        color = data["color"]
        stereotype = data["stereotype"]
        fields = data["fields"]
        methods = data["methods"]

        # Shadow
        draw_rounded_rect(draw, (x+2, y+2, x+w+2, y+h+2), radius=6, fill=(190, 200, 210))
        
        # Card
        draw_rounded_rect(draw, (x, y, x+w, y+h), radius=6, fill=WHITE, outline=CARD_BORDER, width=1)
        
        # Header with color
        draw_rounded_rect(draw, (x, y, x+w, y+CLASS_HEADER_H), radius=6, fill=color)
        draw.rectangle([x, y+CLASS_HEADER_H-6, x+w, y+CLASS_HEADER_H], fill=color)
        
        # Stereotype
        st_text = f"<<{stereotype}>>"
        st_w = text_width(draw, st_text, FONT_SMALL)
        draw.text((x + (w - st_w)//2, y + 2), st_text, font=FONT_SMALL, fill=(220, 230, 255))
        
        # Class name
        cn_w = text_width(draw, name, FONT_TABLE_HEADER)
        draw.text((x + (w - cn_w)//2, y + 16), name, font=FONT_TABLE_HEADER, fill=WHITE)

        # Separator line
        sep_y = y + CLASS_HEADER_H
        draw.line([(x, sep_y), (x+w, sep_y)], fill=CARD_BORDER, width=1)
        
        # Fields section
        fy_start = sep_y + 4
        for i, (fname, ftype) in enumerate(fields):
            fy = fy_start + i * FIELD_H
            # Visibility coloring
            vis_color = PK_COLOR if fname.startswith("-") else (5, 150, 105)
            draw.text((x + 8, fy), fname, font=FONT_SMALL, fill=vis_color)
            draw.text((x + 145, fy), f": {ftype}", font=FONT_SMALL, fill=(100, 116, 139))
        
        # Method separator
        method_sep_y = fy_start + max(len(fields), 1) * FIELD_H + 2
        draw.line([(x, method_sep_y), (x+w, method_sep_y)], fill=CARD_BORDER, width=1)
        
        # Methods section
        my_start = method_sep_y + 4
        for i, (mname, mtype) in enumerate(methods):
            my = my_start + i * METHOD_H
            draw.text((x + 8, my), mname, font=FONT_SMALL, fill=(5, 150, 105))
            if mtype:
                draw.text((x + 145, my), f": {mtype}", font=FONT_SMALL, fill=(100, 116, 139))

    # ---- Legend ----
    lx, ly = 1540, 920
    draw_rounded_rect(draw, (lx, ly, lx+460, ly+100), radius=8, fill=WHITE, outline=CARD_BORDER, width=1)
    draw.text((lx+15, ly+8), "LEGEND", font=FONT_LABEL, fill=NAVY)
    draw.rectangle([lx+15, ly+28, lx+445, ly+30], fill=TEAL)
    
    legend_items = [
        ((16,185,129), "Entity / JPA Domain"),
        ((30,64,175), "REST Controller"),
        ((5,150,105), "Service / Business Logic"),
        ((127,29,29), "Security / Config"),
    ]
    for i, (lc, lt) in enumerate(legend_items):
        liy = ly + 38 + i * 16
        draw.rectangle([lx+15, liy, lx+30, liy+12], fill=lc)
        draw.text((lx+38, liy-1), lt, font=FONT_SMALL, fill=CHARCOAL)

    # Watermark
    draw.text((IMG_W - 450, IMG_H - 22),
              "NeoBank 360 | Ritik Shekhar Parida | Infosys Bhubaneswar DC Lab 4",
              font=FONT_WATERMARK, fill=(150, 160, 170))

    # Save
    class_path = os.path.join(WORKSPACE, "Class_Diagram.png")
    img.save(class_path, "PNG", quality=95)
    print(f"  Class Diagram saved to: {class_path} ({IMG_W}x{IMG_H}px)")
    return class_path


# ============================================================
# PDF WRAPPER (embeds diagrams into printable PDF)
# ============================================================
def generate_diagram_pdf(er_path, class_path):
    print("Generating Diagram PDF...")
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos

    class DiagramPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                return
            self.set_font("helvetica", "B", 8)
            self.set_text_color(26, 54, 93)
            self.cell(0, 8, "NeoBank Platform - System Diagrams", border=0, align="L",
                      new_x=XPos.RIGHT, new_y=YPos.TOP)
            self.set_font("helvetica", "", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, f"Page {self.page_no()}", border=0, align="R",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_draw_color(0, 188, 212)
            self.set_line_width(0.5)
            self.line(10, 12, 287, 12)
            self.ln(3)

        def footer(self):
            self.set_y(-15)
            self.set_font("helvetica", "I", 7)
            self.set_text_color(120, 120, 120)
            self.cell(0, 10, "Developer: Ritik Shekhar Parida (ID: 584355) | Infosys Bhubaneswar DC Lab 4",
                      border=0, align="C")

    pdf = DiagramPDF(orientation="L", format="A4")
    pdf.set_margins(10, 15, 10)
    pdf.set_auto_page_break(True, 15)

    # ---- Cover Page ----
    pdf.add_page()
    pdf.set_fill_color(11, 25, 41)
    pdf.rect(0, 0, 297, 15, "F")
    pdf.set_fill_color(0, 188, 212)
    pdf.rect(0, 15, 297, 2, "F")

    pdf.ln(30)
    pdf.set_font("helvetica", "B", 32)
    pdf.set_text_color(26, 54, 93)
    pdf.cell(0, 15, "NeoBank Platform", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("helvetica", "B", 20)
    pdf.set_text_color(0, 188, 212)
    pdf.cell(0, 12, "System Diagrams", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(5)
    pdf.set_font("helvetica", "I", 14)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "Entity Relationship Diagram & UML Class Diagram", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(20)
    
    # Metadata
    pdf.set_font("helvetica", "", 12)
    pdf.set_text_color(45, 55, 72)
    meta = [
        ("Developer:", "Ritik Shekhar Parida"),
        ("Intern ID:", "584355"),
        ("Location:", "Infosys Bhubaneswar DC (Lab 4)"),
        ("Project:", "NeoBank 360 Digital Banking Suite"),
        ("Date:", "June 2026"),
    ]
    for label, val in meta:
        pdf.set_x(85)
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(40, 8, label)
        pdf.set_font("helvetica", "", 12)
        pdf.cell(0, 8, val, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ---- ER Diagram Page ----
    pdf.add_page()
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(26, 54, 93)
    pdf.cell(0, 10, "Entity Relationship Diagram (ERD)", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "11 Normalized Relational Tables | MySQL 8.0 InnoDB | Referential Integrity Constraints",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    
    # Embed ER diagram image
    if os.path.exists(er_path):
        pdf.image(er_path, x=5, y=pdf.get_y(), w=287)

    # ---- Class Diagram Page ----
    pdf.add_page()
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(26, 54, 93)
    pdf.cell(0, 10, "UML Class Diagram", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "com.neobank.* | Spring Boot 3.x | Entity, Controller, Service, Security Layers",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    
    # Embed Class diagram image
    if os.path.exists(class_path):
        pdf.image(class_path, x=5, y=pdf.get_y(), w=287)

    pdf_path = os.path.join(WORKSPACE, "NeoBank_Diagrams.pdf")
    pdf.output(pdf_path)
    print(f"  Diagram PDF saved to: {pdf_path}")
    return pdf_path


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    er_path = generate_er_diagram()
    class_path = generate_class_diagram()
    pdf_path = generate_diagram_pdf(er_path, class_path)
    print("\nAll diagrams generated successfully!")
    print(f"  - ER Diagram:    {er_path}")
    print(f"  - Class Diagram: {class_path}")
    print(f"  - Combined PDF:  {pdf_path}")
