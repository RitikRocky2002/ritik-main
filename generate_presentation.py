import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

# ============================================================
# PREMIUM COLOR PALETTE
# ============================================================
DEEP_NAVY      = RGBColor(11, 25, 41)       # #0B1929 - Header bars, title bg
NAVY           = RGBColor(26, 54, 93)        # #1A365D - Primary dark
ELECTRIC_TEAL  = RGBColor(0, 188, 212)       # #00BCD4 - Accent lines
SLATE_BLUE     = RGBColor(43, 108, 176)      # #2B6CB0 - Secondary accent
WARM_GOLD      = RGBColor(245, 166, 35)      # #F5A623 - Gold accent
CHARCOAL       = RGBColor(45, 55, 72)        # #2D3748 - Body text
DARK_CHARCOAL  = RGBColor(30, 39, 50)        # #1E2732 - Darker text
WHITE          = RGBColor(255, 255, 255)
CARD_BG        = RGBColor(240, 244, 248)     # #F0F4F8 - Card background
CARD_BORDER    = RGBColor(200, 215, 230)     # #C8D7E6 - Card border
SLIDE_BG       = RGBColor(247, 250, 252)     # #F7FAFC - Slide background
FOOTER_BG      = RGBColor(26, 54, 93)        # Same as NAVY
LIGHT_TEAL     = RGBColor(224, 247, 250)     # #E0F7FA - Light teal tint
CIRCLE_BG      = RGBColor(0, 151, 170)       # #0097AA - Numbered circle bg
HEADER_ACCENT  = RGBColor(15, 35, 60)        # #0F233C - Slightly lighter navy layer

# ============================================================
# HELPER: Add shape with no border
# ============================================================
def _no_border(shape):
    shape.line.fill.background()

# ============================================================
# SLIDE BACKGROUND
# ============================================================
def apply_background(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = SLIDE_BG

# ============================================================
# FADE TRANSITION
# ============================================================
def add_transition(slide):
    xml = '''
    <p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow">
      <p:fade />
    </p:transition>
    '''
    slide.element.insert(-1, parse_xml(xml))

# ============================================================
# DARK HEADER BAR (top of every content slide)
# ============================================================
def add_header_bar(slide, title_text):
    # Main dark navy header rectangle
    hdr = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.2)
    )
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = DEEP_NAVY
    _no_border(hdr)
    hdr.rotation = 0.0

    # Title text inside header
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.25), Inches(8.8), Inches(0.75))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Arial"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Small category badge
    cat_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.05), Inches(3), Inches(0.25))
    tf_cat = cat_box.text_frame
    p_cat = tf_cat.paragraphs[0]
    p_cat.text = "NEOBANK PLATFORM"
    p_cat.font.name = "Arial"
    p_cat.font.size = Pt(8)
    p_cat.font.bold = True
    p_cat.font.color.rgb = ELECTRIC_TEAL

    # Thin teal accent line below header
    accent_line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.2), Inches(10), Pt(3)
    )
    accent_line.fill.solid()
    accent_line.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(accent_line)

    # Subtle gold accent dash
    gold_dash = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.2), Inches(1.2), Pt(3)
    )
    gold_dash.fill.solid()
    gold_dash.fill.fore_color.rgb = WARM_GOLD
    _no_border(gold_dash)

# ============================================================
# FOOTER BAR
# ============================================================
def add_footer_bar(slide):
    # Dark footer bar
    ftr = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.05), Inches(10), Inches(0.45)
    )
    ftr.fill.solid()
    ftr.fill.fore_color.rgb = NAVY
    _no_border(ftr)

    # Footer text
    ftr_box = slide.shapes.add_textbox(Inches(0.5), Inches(7.08), Inches(6), Inches(0.35))
    tf = ftr_box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = "Developer: Ritik Shekhar Parida  |  Intern ID: 584355  |  Infosys Bhubaneswar DC Lab 4"
    p.font.name = "Arial"
    p.font.size = Pt(8)
    p.font.color.rgb = RGBColor(180, 200, 220)
    p.alignment = PP_ALIGN.LEFT

    # Right side branding
    brand_box = slide.shapes.add_textbox(Inches(7.5), Inches(7.08), Inches(2.2), Inches(0.35))
    tf_b = brand_box.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_b = tf_b.paragraphs[0]
    p_b.text = "NeoBank 360"
    p_b.font.name = "Arial"
    p_b.font.size = Pt(9)
    p_b.font.bold = True
    p_b.font.color.rgb = ELECTRIC_TEAL
    p_b.alignment = PP_ALIGN.RIGHT

# ============================================================
# SETUP CONTENT SLIDE (background + header + footer + transition)
# ============================================================
def setup_content_slide(slide, title_text):
    apply_background(slide)
    add_transition(slide)
    add_header_bar(slide, title_text)
    add_footer_bar(slide)

# ============================================================
# CARD: Rounded rectangle with title and bullet points
# ============================================================
def add_card(slide, left, top, width, height, title, points, number=None):
    # Card shadow (subtle offset rectangle)
    shadow = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left + Pt(3), top + Pt(3), width, height
    )
    shadow.fill.solid()
    shadow.fill.fore_color.rgb = RGBColor(210, 218, 226)
    _no_border(shadow)

    # Card background
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1)

    # Colored top edge on card
    top_edge = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left + Inches(0.15), top, width - Inches(0.3), Pt(4)
    )
    top_edge.fill.solid()
    top_edge.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(top_edge)

    # Column title
    title_box = slide.shapes.add_textbox(
        left + Inches(0.25), top + Inches(0.2), width - Inches(0.5), Inches(0.4)
    )
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.text = title
    p_t.font.name = "Arial"
    p_t.font.size = Pt(14)
    p_t.font.bold = True
    p_t.font.color.rgb = NAVY

    # Thin separator line under title
    sep = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        left + Inches(0.25), top + Inches(0.6),
        width - Inches(0.5), Pt(1.5)
    )
    sep.fill.solid()
    sep.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(sep)

    # Bullet points with numbered circles
    y_offset = top + Inches(0.75)
    for i, pt_text in enumerate(points):
        # Numbered circle
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            left + Inches(0.25), y_offset + Pt(1),
            Inches(0.22), Inches(0.22)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = CIRCLE_BG
        _no_border(circle)
        # Number inside circle
        circle.text_frame.paragraphs[0].text = str(i + 1)
        circle.text_frame.paragraphs[0].font.size = Pt(8)
        circle.text_frame.paragraphs[0].font.bold = True
        circle.text_frame.paragraphs[0].font.color.rgb = WHITE
        circle.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        circle.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

        # Text
        txt_box = slide.shapes.add_textbox(
            left + Inches(0.55), y_offset,
            width - Inches(0.8), Inches(0.9)
        )
        tf_pt = txt_box.text_frame
        tf_pt.word_wrap = True
        p_pt = tf_pt.paragraphs[0]
        p_pt.text = pt_text
        p_pt.font.name = "Arial"
        p_pt.font.size = Pt(11)
        p_pt.font.color.rgb = CHARCOAL
        p_pt.space_after = Pt(2)

        # Calculate line count for spacing
        chars_per_line = max(1, int((width - Inches(0.8)) / Inches(0.08)))
        num_lines = max(1, (len(pt_text) + chars_per_line - 1) // chars_per_line)
        line_height = Inches(0.18)
        y_offset += line_height * num_lines + Inches(0.08)

# ============================================================
# TWO-COLUMN CARD LAYOUT
# ============================================================
def add_two_column_cards(slide, left_title, left_pts, right_title, right_pts):
    card_top = Inches(1.5)
    card_height = Inches(5.2)
    card_width = Inches(4.3)

    add_card(slide, Inches(0.3), card_top, card_width, card_height, left_title, left_pts)
    add_card(slide, Inches(5.3), card_top, card_width, card_height, right_title, right_pts)

# ============================================================
# MAIN GENERATION
# ============================================================
def generate_presentation(filepath):
    print("Building Premium NeoBank Presentation...")
    prs = Presentation()
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # ================================================================
    # SLIDE 1: TITLE SLIDE
    # ================================================================
    slide1 = prs.slides.add_slide(blank_layout)
    apply_background(slide1)
    add_transition(slide1)

    # Full-slide dark navy background
    bg_rect = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(7.5)
    )
    bg_rect.fill.solid()
    bg_rect.fill.fore_color.rgb = DEEP_NAVY
    _no_border(bg_rect)

    # Gradient-like overlay layers for depth
    overlay1 = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(3.5)
    )
    overlay1.fill.solid()
    overlay1.fill.fore_color.rgb = HEADER_ACCENT
    _no_border(overlay1)

    # Left sidebar accent (narrow teal bar)
    sidebar = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.15), Inches(7.5)
    )
    sidebar.fill.solid()
    sidebar.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(sidebar)

    # Second thin gold sidebar
    sidebar2 = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.15), Inches(0), Inches(0.05), Inches(7.5)
    )
    sidebar2.fill.solid()
    sidebar2.fill.fore_color.rgb = WARM_GOLD
    _no_border(sidebar2)

    # Decorative bottom teal bar
    bottom_bar = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.8), Inches(10), Inches(0.08)
    )
    bottom_bar.fill.solid()
    bottom_bar.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(bottom_bar)

    # Decorative geometric accent - top right corner
    corner_accent = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(8.5), Inches(0), Inches(1.5), Inches(0.08)
    )
    corner_accent.fill.solid()
    corner_accent.fill.fore_color.rgb = WARM_GOLD
    _no_border(corner_accent)

    corner_accent_v = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(9.92), Inches(0), Inches(0.08), Inches(1.2)
    )
    corner_accent_v.fill.solid()
    corner_accent_v.fill.fore_color.rgb = WARM_GOLD
    _no_border(corner_accent_v)

    # Main title
    title_box = slide1.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(8.5), Inches(1.0))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = "NEOBANK PLATFORM"
    p_title.font.name = "Arial"
    p_title.font.size = Pt(44)
    p_title.font.bold = True
    p_title.font.color.rgb = WHITE

    # NeoBank 360 label
    label_box = slide1.shapes.add_textbox(Inches(0.7), Inches(2.2), Inches(8.5), Inches(0.5))
    tf_label = label_box.text_frame
    p_label = tf_label.paragraphs[0]
    p_label.text = "NEOBANK 360"
    p_label.font.name = "Arial"
    p_label.font.size = Pt(20)
    p_label.font.bold = True
    p_label.font.color.rgb = ELECTRIC_TEAL

    # Subtitle
    sub_box = slide1.shapes.add_textbox(Inches(0.7), Inches(2.8), Inches(8.5), Inches(0.6))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "Next-Generation Digital Banking & Personal Finance Suite"
    p_sub.font.name = "Arial"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = RGBColor(180, 210, 230)

    # Horizontal divider line
    divider = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(3.6), Inches(3.0), Pt(2)
    )
    divider.fill.solid()
    divider.fill.fore_color.rgb = WARM_GOLD
    _no_border(divider)

    # Metadata card area
    meta_card = slide1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(4.0), Inches(9.0), Inches(2.6)
    )
    meta_card.fill.solid()
    meta_card.fill.fore_color.rgb = RGBColor(18, 38, 60)
    meta_card.line.color.rgb = RGBColor(40, 70, 110)
    meta_card.line.width = Pt(1)

    meta_lines = [
        "Program: PMIS Internship - Infosys Limited",
        "Development Facility: Bhubaneswar Development Centre (Lab 4 & Lab 5)",
        "Lead Developer: Ritik Shekhar Parida",
        "Intern Identification ID: 584355",
        "Technology Stack: Angular 21, Spring Boot, MySQL, REST, JWT, Spring AOP",
        "Evaluation Status: Project Completed & Signed-Off (Deployment Skipped)"
    ]

    meta_icons = [">>", ">>", ">>", ">>", ">>", ">>"]

    for i, line in enumerate(meta_lines):
        y_pos = Inches(4.15) + Inches(0.36) * i

        # Small teal indicator dot
        dot = slide1.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(0.8), y_pos + Pt(4), Inches(0.1), Inches(0.1)
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = ELECTRIC_TEAL
        _no_border(dot)

        # Meta text
        m_box = slide1.shapes.add_textbox(Inches(1.05), y_pos, Inches(8.0), Inches(0.35))
        tf_m = m_box.text_frame
        p_m = tf_m.paragraphs[0]
        p_m.text = line
        p_m.font.name = "Arial"
        p_m.font.size = Pt(12)
        p_m.font.color.rgb = RGBColor(200, 215, 235)

    # Title slide footer
    ftr_line = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.9), Inches(10), Inches(0.6)
    )
    ftr_line.fill.solid()
    ftr_line.fill.fore_color.rgb = RGBColor(8, 18, 32)
    _no_border(ftr_line)

    ftr_txt = slide1.shapes.add_textbox(Inches(0.7), Inches(6.95), Inches(8.5), Inches(0.4))
    tf_ftr = ftr_txt.text_frame
    tf_ftr.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_ftr = tf_ftr.paragraphs[0]
    p_ftr.text = "Ritik Shekhar Parida  |  ID: 584355  |  Infosys Bhubaneswar DC  |  PMIS Internship 2025"
    p_ftr.font.name = "Arial"
    p_ftr.font.size = Pt(9)
    p_ftr.font.color.rgb = RGBColor(130, 160, 190)
    p_ftr.alignment = PP_ALIGN.CENTER

    # ================================================================
    # SLIDE 2: Problem Statement
    # ================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide2, "Problem Statement")
    add_two_column_cards(
        slide2,
        "Fragmented Financial Views",
        [
            "Customers hold checking accounts, savings plans, bills, and credit facilities in separate banking systems.",
            "Navigating multiple siloed web interfaces prevents a consolidated view of cash flows.",
            "Manual tracking leads to uncoordinated budgets, unrecognized expenses, and late bill payments."
        ],
        "Slow Legacy Credit Pipelines",
        [
            "Traditional personal credit evaluation relies on manual underwriting, physical documents, and wet signatures.",
            "Long processing cycles prevent prompt access to short-term credit lines.",
            "Amortization schedule updates and rounding residual calculations are prone to manual ledger entry defects."
        ]
    )

    # ================================================================
    # SLIDE 3: Solution Overview
    # ================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide3, "Solution Overview: NeoBank 360")
    add_two_column_cards(
        slide3,
        "Centralized Digital Ledger",
        [
            "Consolidates checking, savings, deposits, withdrawals, and peer-to-peer transfers into a unified ledger.",
            "Provides real-time balance calculations with strict overdraft checking to prevent negative balances.",
            "Authenticates all transactions securely via stateless JWT headers."
        ],
        "Integrated Credit & Finance",
        [
            "Enables instant loan applications processed directly against admin-configured terms.",
            "Generates detailed amortization tables with interest/principal splits on the fly on loan approvals.",
            "Surfaces comprehensive expense trackers, category limits, and net worth progress dashboards."
        ]
    )

    # ================================================================
    # SLIDE 4: Key Features - Customer Portal
    # ================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide4, "Key Features - Customer Portal")
    add_two_column_cards(
        slide4,
        "Transactions & Ledgers",
        [
            "Self-onboarding with government Aadhaar and PAN verification.",
            "SAVINGS/CURRENT account creation and balance tracking.",
            "Atomic transaction logging (credit, debit, peer transfer) with overdraft checks."
        ],
        "Budgets, Bills & Rewards",
        [
            "Customer-defined monthly category budget limits with color-coded utilization percentages.",
            "Recurring bill scheduler with alerts due within 3 days.",
            "Rewards ledger showing points balance accumulated from payments."
        ]
    )

    # ================================================================
    # SLIDE 5: Key Features - Admin Portal
    # ================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide5, "Key Features - Admin Portal")
    add_two_column_cards(
        slide5,
        "System KPI Dashboards",
        [
            "Consolidated platform metrics: total users, active accounts, loan amounts, transaction counts.",
            "Live system status monitor showing database connections and system uptime.",
            "User activation status controls (activate/deactivate) to manage customer profiles."
        ],
        "Credit Underwriting & Audits",
        [
            "Pending Loan Applications grid displaying principal requests and term length details.",
            "Admin decision workspace (approval, rejection, remarks, and audit trail).",
            "System Audit Logs grid recording API response times, errors, and endpoints."
        ]
    )

    # ================================================================
    # SLIDE 6: Technology Stack
    # ================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide6, "Technology Stack & Development Tools")
    add_two_column_cards(
        slide6,
        "Backend & Database",
        [
            "Spring Boot v3.x - Micro-framework built on Java JDK 17.",
            "Spring Security - RBAC and JWT stateless authorization.",
            "Spring Data JPA / Hibernate - Relational mapping.",
            "MySQL 8.0+ - ACID-compliant InnoDB transactional engine.",
            "Caffeine Cache - High-performance local caching."
        ],
        "Frontend & Libraries",
        [
            "Angular CLI v21.0.4 - Component-based framework.",
            "TypeScript & RxJS - Asynchronous API streams.",
            "Angular Material - Pre-styled components (tables, steppers).",
            "Chart.js / ng2-charts - Visual charts.",
            "Vanilla CSS3 - Styling and loading shimmers."
        ]
    )

    # ================================================================
    # SLIDE 7: System Architecture
    # ================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide7, "System Architecture: Decoupled 3-Tier Design")

    # Architecture tiers as styled cards
    tiers = [
        ("Presentation Layer (Angular SPA)", "Renders responsive pages and manages routing, auth guards, and HttpClient interceptors.", ELECTRIC_TEAL),
        ("API Security Gateway (Spring Security)", "Authenticates requests on-the-fly using JWT Bearer headers and checks roles.", SLATE_BLUE),
        ("Service Business Logic", "Java services processing ledgers, EMI calculations, and budgets.", WARM_GOLD),
        ("Persistence Layer (MySQL Database)", "Relational InnoDB storage engine enforcing integrity constraints.", CIRCLE_BG),
    ]

    y_start = Inches(1.5)
    for i, (tier_name, tier_desc, color) in enumerate(tiers):
        y_pos = y_start + Inches(0.7) * i

        # Tier color indicator
        indicator = slide7.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), y_pos, Inches(0.12), Inches(0.5)
        )
        indicator.fill.solid()
        indicator.fill.fore_color.rgb = color
        _no_border(indicator)

        # Tier card
        tier_card = slide7.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), y_pos, Inches(8.8), Inches(0.55)
        )
        tier_card.fill.solid()
        tier_card.fill.fore_color.rgb = WHITE
        tier_card.line.color.rgb = CARD_BORDER
        tier_card.line.width = Pt(0.75)

        # Tier text
        tier_box = slide7.shapes.add_textbox(Inches(0.9), y_pos + Pt(2), Inches(8.5), Inches(0.5))
        tf_tier = tier_box.text_frame
        tf_tier.word_wrap = True
        p_tier_name = tf_tier.paragraphs[0]
        p_tier_name.text = tier_name + ": " + tier_desc
        p_tier_name.font.name = "Arial"
        p_tier_name.font.size = Pt(11)
        p_tier_name.font.color.rgb = CHARCOAL

        # Make tier name bold via run
        tf_tier.clear()
        p_new = tf_tier.paragraphs[0]
        run_bold = p_new.add_run()
        run_bold.text = tier_name + ": "
        run_bold.font.name = "Arial"
        run_bold.font.size = Pt(11)
        run_bold.font.bold = True
        run_bold.font.color.rgb = NAVY
        run_desc = p_new.add_run()
        run_desc.text = tier_desc
        run_desc.font.name = "Arial"
        run_desc.font.size = Pt(11)
        run_desc.font.color.rgb = CHARCOAL

        # Arrow connector between tiers (except last)
        if i < len(tiers) - 1:
            arrow_y = y_pos + Inches(0.55)
            arrow = slide7.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(4.9), arrow_y, Pt(3), Inches(0.15)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = ELECTRIC_TEAL
            _no_border(arrow)

            # Arrow head (small triangle-like shape)
            arrow_head = slide7.shapes.add_shape(
                MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(4.8), arrow_y + Inches(0.1), Inches(0.25), Inches(0.12)
            )
            arrow_head.fill.solid()
            arrow_head.fill.fore_color.rgb = ELECTRIC_TEAL
            _no_border(arrow_head)

    # Flow diagram in styled box
    diagram_card = slide7.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(4.4), Inches(9.0), Inches(2.4)
    )
    diagram_card.fill.solid()
    diagram_card.fill.fore_color.rgb = DEEP_NAVY
    diagram_card.line.color.rgb = ELECTRIC_TEAL
    diagram_card.line.width = Pt(1)

    # Label for diagram
    diag_label = slide7.shapes.add_textbox(Inches(0.7), Inches(4.45), Inches(3), Inches(0.3))
    tf_dl = diag_label.text_frame
    p_dl = tf_dl.paragraphs[0]
    p_dl.text = "DATA FLOW"
    p_dl.font.name = "Arial"
    p_dl.font.size = Pt(9)
    p_dl.font.bold = True
    p_dl.font.color.rgb = WARM_GOLD

    diagram_box = slide7.shapes.add_textbox(Inches(0.7), Inches(4.7), Inches(8.5), Inches(2.0))
    tf_d = diagram_box.text_frame
    tf_d.word_wrap = True
    p_d = tf_d.paragraphs[0]
    p_d.text = (
        "                    [ Angular 21 Single Page App ]\n"
        "                                  |\n"
        "                                  |  HTTP Async Requests (JSON Payload + JWT)\n"
        "                                  v\n"
        "          [ Spring Security Gateway (JwtAuthFilter & RBAC) ]\n"
        "                                  |\n"
        "                                  v\n"
        "            [ Spring Boot Services & Spring Data JPA ]\n"
        "                                  |\n"
        "                                  v\n"
        "             [ MySQL Database (ACID InnoDB ledgers) ]"
    )
    p_d.font.name = "Courier New"
    p_d.font.size = Pt(10)
    p_d.font.bold = True
    p_d.font.color.rgb = ELECTRIC_TEAL

    # ================================================================
    # SLIDE 8: Database Design
    # ================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide8, "Database Design & Relational Schema")
    add_two_column_cards(
        slide8,
        "Core Banking & Finance Tables",
        [
            "users: Login details, role ENUMs, pan_number, aadhaar_number.",
            "accounts: account_number, current balance, account_type.",
            "transactions: Immutable ledger details (DEBIT, CREDIT, TRANSFER).",
            "budgets: monthly category limit, date range constraints.",
            "bills: biller details, amount, status, due_date.",
            "rewards: points balance linked one-to-one to users."
        ],
        "Credit & Monitoring Tables",
        [
            "loan_products: configured rates, allowed terms, amount ranges.",
            "loan_applications: requested amount, term, status details.",
            "loan_accounts: principal, locked rate, terms, emi_amount.",
            "loan_repayments: detailed amortization schedule records.",
            "system_audit_log: AOP-intercepted API metrics, status codes."
        ]
    )

    # ================================================================
    # SLIDE 9: Core Financial Algorithms
    # ================================================================
    slide9 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide9, "Core Financial Algorithms")
    add_two_column_cards(
        slide9,
        "Reducing Balance EMI Formula",
        [
            "Calculated via standard reducing balance formula:\nEMI = [P x r x (1+r)^n] / [((1+r)^n) - 1]",
            "P = principal, r = monthly interest rate (annual / 12 / 100), n = term in months.",
            "EMI calculations rounded to 2 decimal places using HALF_UP rounding rules.",
            "Rounding Absorption: The final installment in the schedule absorbs rounding residuals, reducing the outstanding principal exactly to zero."
        ],
        "Real-time Expense Mapping",
        [
            "budgetSummary aggregates linked transactions by matching transaction descriptions to categories.",
            "Unrecognized transaction codes default to 'OTHER'.",
            "Active aggregations filter out transactions belonging to deactivated accounts (is_active = false).",
            "Spring AOP aspects capture API metrics asynchronously, avoiding thread blocks."
        ]
    )

    # ================================================================
    # SLIDE 10: Performance & Security
    # ================================================================
    slide10 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide10, "Performance & Security Enhancements")
    add_two_column_cards(
        slide10,
        "Performance Optimization",
        [
            "N+1 Query Elimination: Entity Graphs and JOIN FETCH queries avoid sequential lazy-loading queries.",
            "Composite Indexing: B-Tree indexes added on (account_id, transaction_date) to accelerate ledger lookups.",
            "Spring Cache: Caffeine Cache manager caches slow-changing API results (e.g. loan products)."
        ],
        "Application Security Boundaries",
        [
            "Role-Based Access: Security configurations enforce admin-only boundaries (@PreAuthorize).",
            "BCrypt Encryption: Passwords stored strictly as secure hashes; plain text never logged.",
            "Data Leakage Guard: DTO mappings exclude sensitive fields (e.g. user passwords) from API payloads."
        ]
    )

    # ================================================================
    # SLIDE 11: QA & Testing
    # ================================================================
    slide11 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide11, "Quality Assurance & Testing Framework")
    add_two_column_cards(
        slide11,
        "Backend & UI Testing",
        [
            "JUnit & Mockito: Backend unit tests cover security, validations, calculations, and caching rules.",
            "Jasmine & Karma: Frontend unit tests cover UI forms, charts, and interceptor behaviors.",
            "E2E Lifecycle: Integration workflows verify the journey: Register -> Login -> Account -> Budget -> Transaction -> Insights."
        ],
        "Performance Load Metrics",
        [
            "Postman Runner / JMeter: Simulates concurrent users on key API routes.",
            "Target response limits: Login API p95 < 300ms, Transaction API p95 < 500ms.",
            "Database Profiling: SQL logs analyzed using MySQL EXPLAIN queries to optimize aggregates."
        ]
    )

    # ================================================================
    # SLIDE 12: Implementation Timeline
    # ================================================================
    slide12 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide12, "Implementation Timeline & Sprints")
    add_two_column_cards(
        slide12,
        "Sprints 1 - 3 (Days 1 - 30)",
        [
            "Sprint 1: Foundation. Set up environments, Git, DDL tables, user registration, JWT auth, and account ledgers.",
            "Sprint 2: Finance. Implemented budgets, bills scheduler, reminders, and rewards balance accrual.",
            "Sprint 3: Credit. Added loan products, customer requests, admin approval flows, and amortization tables."
        ],
        "Sprints 4 - 5 (Days 31 - 60)",
        [
            "Sprint 4: Intelligence. Built financial summaries, savings history charts, and admin dashboards.",
            "Sprint 5: Polish & Handover. Implemented advanced charts, AOP audit logging, indexing, and documentation."
        ]
    )

    # ================================================================
    # SLIDE 13: Intern Contributions
    # ================================================================
    slide13 = prs.slides.add_slide(blank_layout)
    setup_content_slide(slide13, "Intern Contributions & Key Learnings")
    add_two_column_cards(
        slide13,
        "Project Contributions",
        [
            "Lead Developer: Ritik Shekhar Parida (Intern ID: 584355).",
            "Designed all 11 database relational schemas and Cascading DDL constraints.",
            "Developed the Java EMI Reducing Balance Calculator and Amortization Schedule generator.",
            "Implemented the Spring AOP asynchronous audit logger aspect."
        ],
        "Key Engineering Learnings",
        [
            "Experienced end-to-end full-stack integration connecting Angular to Spring Boot REST APIs.",
            "Acquired practical knowledge of securing APIs using JWT stateless authentication.",
            "Mastered optimizing relational database performance using indexing and profiling.",
            "Learned to manage structured team code bases using Git workflows."
        ]
    )

    # ================================================================
    # SLIDE 14: Conclusion & Q&A
    # ================================================================
    slide14 = prs.slides.add_slide(blank_layout)
    apply_background(slide14)
    add_transition(slide14)

    # Full dark background
    bg14 = slide14.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(7.5)
    )
    bg14.fill.solid()
    bg14.fill.fore_color.rgb = DEEP_NAVY
    _no_border(bg14)

    # Top teal accent bar
    top_accent = slide14.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.08)
    )
    top_accent.fill.solid()
    top_accent.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(top_accent)

    # Left sidebar accent
    sidebar14 = slide14.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.12), Inches(7.5)
    )
    sidebar14.fill.solid()
    sidebar14.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(sidebar14)

    # Decorative rounded rectangle frame in center
    center_frame = slide14.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.5), Inches(7.0), Inches(4.5)
    )
    center_frame.fill.solid()
    center_frame.fill.fore_color.rgb = RGBColor(18, 38, 60)
    center_frame.line.color.rgb = ELECTRIC_TEAL
    center_frame.line.width = Pt(1.5)

    # "Conclusion & Q&A" title
    concl_title = slide14.shapes.add_textbox(Inches(1.5), Inches(1.0), Inches(7.0), Inches(0.5))
    tf_ct = concl_title.text_frame
    p_ct = tf_ct.paragraphs[0]
    p_ct.text = "CONCLUSION & Q&A"
    p_ct.font.name = "Arial"
    p_ct.font.size = Pt(14)
    p_ct.font.bold = True
    p_ct.font.color.rgb = WARM_GOLD
    p_ct.alignment = PP_ALIGN.CENTER

    # Gold accent divider
    gold_div = slide14.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(4.0), Inches(1.7), Inches(2.0), Pt(2)
    )
    gold_div.fill.solid()
    gold_div.fill.fore_color.rgb = WARM_GOLD
    _no_border(gold_div)

    # Main conclusion text
    concl_box = slide14.shapes.add_textbox(Inches(2.0), Inches(2.0), Inches(6.0), Inches(1.2))
    tf_c = concl_box.text_frame
    tf_c.word_wrap = True
    p1 = tf_c.paragraphs[0]
    p1.text = "Project NeoBank 360"
    p1.font.name = "Arial"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.alignment = PP_ALIGN.CENTER

    p1b = tf_c.add_paragraph()
    p1b.text = "Completed & Verified Successfully"
    p1b.font.name = "Arial"
    p1b.font.size = Pt(22)
    p1b.font.bold = True
    p1b.font.color.rgb = ELECTRIC_TEAL
    p1b.alignment = PP_ALIGN.CENTER

    # Description paragraph
    desc_box = slide14.shapes.add_textbox(Inches(2.0), Inches(3.5), Inches(6.0), Inches(1.2))
    tf_desc = desc_box.text_frame
    tf_desc.word_wrap = True
    p2 = tf_desc.paragraphs[0]
    p2.text = (
        "The NeoBank Platform has met all functional and performance criteria outlined in the SRS. "
        "The project has been prepared for formal handover to the Mentoring Committee at the Infosys Bhubaneswar Development Centre."
    )
    p2.font.name = "Arial"
    p2.font.size = Pt(13)
    p2.font.color.rgb = RGBColor(180, 200, 220)
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(20)

    # Thank you text
    thanks_box = slide14.shapes.add_textbox(Inches(2.0), Inches(4.8), Inches(6.0), Inches(0.6))
    tf_thanks = thanks_box.text_frame
    p3 = tf_thanks.paragraphs[0]
    p3.text = "Thank You!"
    p3.font.name = "Arial"
    p3.font.size = Pt(28)
    p3.font.bold = True
    p3.font.color.rgb = WARM_GOLD
    p3.alignment = PP_ALIGN.CENTER

    p4 = tf_thanks.add_paragraph()
    p4.text = "Open Floor for Technical Questions"
    p4.font.name = "Arial"
    p4.font.size = Pt(16)
    p4.font.color.rgb = RGBColor(160, 190, 220)
    p4.alignment = PP_ALIGN.CENTER

    # Bottom decorative elements
    btm_teal = slide14.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.5), Inches(10), Pt(2)
    )
    btm_teal.fill.solid()
    btm_teal.fill.fore_color.rgb = ELECTRIC_TEAL
    _no_border(btm_teal)

    # Footer on conclusion slide
    ftr14 = slide14.shapes.add_textbox(Inches(1.0), Inches(6.7), Inches(8.0), Inches(0.5))
    tf_ftr14 = ftr14.text_frame
    p_ftr14 = tf_ftr14.paragraphs[0]
    p_ftr14.text = "Ritik Shekhar Parida  |  Intern ID: 584355  |  Infosys Bhubaneswar DC Lab 4"
    p_ftr14.font.name = "Arial"
    p_ftr14.font.size = Pt(10)
    p_ftr14.font.color.rgb = RGBColor(130, 160, 190)
    p_ftr14.alignment = PP_ALIGN.CENTER

    # ================================================================
    # SAVE
    # ================================================================
    prs.save(filepath)
    print(f"Premium presentation saved to: {filepath}")


if __name__ == "__main__":
    workspace = r"c:\Users\ritik\Downloads\ritik-main"
    pptx_path = os.path.join(workspace, "NeoBank_Presentation.pptx")
    generate_presentation(pptx_path)
