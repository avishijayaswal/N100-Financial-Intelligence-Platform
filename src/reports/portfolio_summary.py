from __future__ import annotations

import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.utils.data_loader import (
    load_historical_company_data,
)

####################################################################################
# PROJECT PATHS
####################################################################################

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"

REPORT_DIR = PROJECT_ROOT / "reports" / "portfolio"

TEMP_DIR = PROJECT_ROOT / "temp" / "portfolio_charts"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

TEMP_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

####################################################################################
# INPUT FILES
####################################################################################

CASHFLOW_FILE = OUTPUT_DIR / "cashflow_intelligence.xlsx"

####################################################################################
# PAGE SETTINGS
####################################################################################

PAGE_WIDTH = 8.27 * inch
PAGE_HEIGHT = 11.69 * inch

LEFT_MARGIN = 0.45 * inch
RIGHT_MARGIN = 0.45 * inch
TOP_MARGIN = 0.45 * inch
BOTTOM_MARGIN = 0.45 * inch

####################################################################################
# COLORS
####################################################################################

NAVY = colors.HexColor("#163A5F")

BLUE = colors.HexColor("#4F81BD")

LIGHT_BLUE = colors.HexColor("#DCEEFF")

GREEN = colors.HexColor("#5CB85C")

RED = colors.HexColor("#D9534F")

ORANGE = colors.HexColor("#F0AD4E")

LIGHT_GREEN = colors.HexColor("#EAF6EA")

LIGHT_RED = colors.HexColor("#FCECEC")

LIGHT_GREY = colors.HexColor("#F4F4F4")

DARK_GREY = colors.HexColor("#444444")

WHITE = colors.white

BLACK = colors.black

####################################################################################
# STYLES
####################################################################################

styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "TITLE_STYLE",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=22,
    leading=24,
    alignment=TA_LEFT,
    textColor=WHITE,
)

SUBTITLE_STYLE = ParagraphStyle(
    "SUBTITLE_STYLE",
    parent=styles["Heading2"],
    fontName="Helvetica",
    fontSize=10,
    leading=12,
    alignment=TA_LEFT,
    textColor=WHITE,
)

SECTION_STYLE = ParagraphStyle(
    "SECTION_STYLE",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12,
    leading=14,
    textColor=NAVY,
    spaceAfter=6,
)

BODY_STYLE = ParagraphStyle(
    "BODY_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8.5,
    leading=10,
)

SMALL_STYLE = ParagraphStyle(
    "SMALL_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=7.5,
    leading=9,
)

CENTER_STYLE = ParagraphStyle(
    "CENTER_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica-Bold",
    fontSize=8.5,
    alignment=TA_CENTER,
)

TABLE_HEADER_STYLE = ParagraphStyle(
    "TABLE_HEADER_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica-Bold",
    fontSize=8,
    alignment=TA_CENTER,
    textColor=WHITE,
)

####################################################################################
# COMMON TABLE STYLE
####################################################################################

WORDWRAP_TABLE_STYLE = TableStyle(
    [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("WORDWRAP", (0, 0), (-1, -1), "CJK"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
)

####################################################################################
# HELPER FUNCTIONS
####################################################################################


def safe_float(value, default=0.0):
    """
    Safely convert any value to float.
    """

    try:

        if pd.isna(value):
            return default

        return float(value)

    except Exception:

        return default


def safe_int(value, default=0):
    """
    Safely convert any value to integer.
    """

    try:

        if pd.isna(value):
            return default

        return int(value)

    except Exception:

        return default


def fmt_number(value, decimals=2):
    """
    Format decimal numbers.
    """

    value = safe_float(value)

    return f"{value:,.{decimals}f}"


def fmt_pct(value, decimals=1):
    """
    Format percentages.
    """

    value = safe_float(value)

    return f"{value:.{decimals}f}%"


def fmt_currency(value):
    """
    Format market cap values.
    """

    value = safe_float(value)

    return f"₹ {value:,.0f} Cr"


def latest_year_dataframe(df):
    """
    Keep latest financial year
    for every company.
    """

    if df.empty:

        return df.copy()

    latest = df.sort_values("year_number").groupby("company_id").tail(1).copy()

    latest.reset_index(
        drop=True,
        inplace=True,
    )

    return latest


####################################################################################
# DATA LOADING
####################################################################################


def load_cashflow_intelligence():
    """
    Load Sprint 5 cashflow output.
    """

    if not CASHFLOW_FILE.exists():

        raise FileNotFoundError(f"Missing file:\n{CASHFLOW_FILE}")

    return pd.read_excel(CASHFLOW_FILE)


def prepare_portfolio_dataframe():
    """
    Merge historical financials
    with cashflow intelligence.
    """

    historical = load_historical_company_data()

    cashflow = load_cashflow_intelligence()

    historical = historical.merge(
        cashflow[
            [
                "company_id",
                "cfo_quality_score",
                "cfo_quality_label",
                "capex_intensity_pct",
                "capex_label",
                "fcf_cagr_5yr",
                "fcf_conversion_pct",
                "distress_flag",
                "deleveraging_flag",
                "capital_allocation_label",
            ]
        ],
        on="company_id",
        how="left",
    )

    return historical


####################################################################################
# CHART HELPERS
####################################################################################


def save_chart(fig):
    """
    Save matplotlib figure.
    """

    temp_file = tempfile.NamedTemporaryFile(
        suffix=".png",
        delete=False,
        dir=TEMP_DIR,
    )

    fig.savefig(
        temp_file.name,
        dpi=180,
        bbox_inches="tight",
    )

    plt.close(fig)

    return temp_file.name


def cleanup_temp_directory():
    """
    Remove temporary charts.
    """

    if not TEMP_DIR.exists():

        return

    for file in TEMP_DIR.glob("*.png"):

        try:

            file.unlink()

        except Exception:

            pass


####################################################################################
# PDF HELPERS
####################################################################################


def fit_font_size(
    text,
    width,
    maximum=11,
    minimum=7,
):
    """
    Dynamically shrink font size
    until text fits.
    """

    if text is None:

        return minimum

    font_size = maximum

    while font_size >= minimum:

        text_width = stringWidth(
            str(text),
            "Helvetica-Bold",
            font_size,
        )

        if text_width <= width:

            return font_size

        font_size -= 0.5

    return minimum


def alternating_table_style(
    table,
    start_row=1,
):
    """
    Apply alternating row colors.
    """

    rows = len(table._cellvalues)

    for row in range(
        start_row,
        rows,
    ):

        colour = WHITE

        if row % 2 == 0:

            colour = LIGHT_GREY

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, row),
                        (-1, row),
                        colour,
                    )
                ]
            )
        )

    return table


####################################################################################
# PORTFOLIO SUMMARY GENERATOR
####################################################################################


class PortfolioSummaryGenerator:
    """
    Generate a one-page portfolio summary
    report for every company.
    """

    def __init__(self):

        print("=" * 80)
        print("Loading portfolio data...")
        print("=" * 80)

        self.df = prepare_portfolio_dataframe()

        if self.df.empty:

            raise ValueError("Historical dataframe is empty.")

        ####################################################################
        # Latest financial year
        ####################################################################

        self.latest_df = latest_year_dataframe(self.df)

        ####################################################################
        # Sort alphabetically
        ####################################################################

        self.latest_df.sort_values(
            by="company_name",
            inplace=True,
        )

        self.latest_df.reset_index(
            drop=True,
            inplace=True,
        )

        ####################################################################
        # Company List
        ####################################################################

        self.company_ids = self.latest_df["company_id"].tolist()

        print(f"Companies Found : {len(self.company_ids)}")

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

    ############################################################################
    # COMPANY HELPERS
    ############################################################################

    def get_company_latest(
        self,
        company_id,
    ):
        """
        Latest year row.
        """

        company = self.latest_df[self.latest_df["company_id"] == company_id]

        if company.empty:

            return None

        return company.iloc[0]

    def get_company_history(
        self,
        company_id,
    ):
        """
        Complete historical data.
        """

        history = self.df[self.df["company_id"] == company_id].copy()

        history.sort_values(
            "year_number",
            inplace=True,
        )

        history.reset_index(
            drop=True,
            inplace=True,
        )

        return history

    ############################################################################
    # TREND HELPERS
    ############################################################################

    def trend_arrow(
        self,
        current,
        previous,
        tolerance=2.0,
    ):
        """
        Trend arrow.

        ↑ Improved

        ↓ Declined

        → Flat
        """

        current = safe_float(current)

        previous = safe_float(previous)

        difference = current - previous

        if abs(difference) <= tolerance:

            return "→"

        if difference > 0:

            return "↑"

        return "↓"

    def latest_previous(
        self,
        history,
        column,
    ):
        """
        Return latest and previous values.
        """

        values = history[column].dropna().tolist()

        if len(values) == 0:

            return 0.0, 0.0

        if len(values) == 1:

            return values[-1], values[-1]

        return (
            values[-1],
            values[-2],
        )

    ############################################################################
    # KPI TREND SUMMARY
    ############################################################################

    def company_trends(
        self,
        history,
    ):
        """
        Calculate KPI trend arrows.
        """

        trends = {}

        metrics = {
            "Revenue CAGR": "revenue_cagr_5yr",
            "PAT CAGR": "pat_cagr_5yr",
            "ROE": "return_on_equity_pct",
            "ROCE": "roce_percentage",
            "OPM": "operating_profit_margin_pct",
            "CFO Score": "cfo_quality_score",
        }

        for title, column in metrics.items():

            current, previous = self.latest_previous(
                history,
                column,
            )

            trends[title] = {
                "value": current,
                "previous": previous,
                "arrow": self.trend_arrow(
                    current,
                    previous,
                ),
            }

        return trends

    ############################################################################
    # COMPANY SNAPSHOT
    ############################################################################

    def company_snapshot(
        self,
        latest_row,
    ):
        """
        Build company summary dictionary.
        """

        snapshot = {
            "Company": latest_row["company_name"],
            "Sector": latest_row["broad_sector"],
            "Market Cap": latest_row["market_cap_crore"],
            "Composite": latest_row["composite_quality_score"],
            "Revenue CAGR": latest_row["revenue_cagr_5yr"],
            "PAT CAGR": latest_row["pat_cagr_5yr"],
            "ROE": latest_row["return_on_equity_pct"],
            "ROCE": latest_row["roce_percentage"],
            "OPM": latest_row["operating_profit_margin_pct"],
            "Debt / Equity": latest_row["debt_to_equity"],
            "CFO Score": latest_row["cfo_quality_score"],
            "FCF CAGR": latest_row["fcf_cagr_5yr"],
            "FCF Conversion": latest_row["fcf_conversion_pct"],
            "CapEx": latest_row["capex_intensity_pct"],
            "Capital Allocation": latest_row["capital_allocation_label"],
        }

        return snapshot

    ############################################################################
    # STATUS COLORS
    ############################################################################

    def arrow_colour(
        self,
        arrow,
    ):
        """
        Arrow colour.
        """

        if arrow == "↑":

            return GREEN

        if arrow == "↓":

            return RED

        return ORANGE

    def label_colour(
        self,
        label,
    ):
        """
        Colour mapping
        for qualitative labels.
        """

        if pd.isna(label):

            return LIGHT_GREY

        label = str(label).lower()

        if "excellent" in label:

            return LIGHT_GREEN

        if "strong" in label:

            return LIGHT_GREEN

        if "good" in label:

            return LIGHT_GREEN

        if "healthy" in label:

            return LIGHT_GREEN

        if "weak" in label:

            return LIGHT_RED

        if "poor" in label:

            return LIGHT_RED

        if "distress" in label:

            return LIGHT_RED

        return LIGHT_BLUE

    ############################################################################
    # KPI TREND TABLE
    ############################################################################

    def build_trend_table(
        self,
        trends,
    ):
        """
        KPI trend summary.
        """

        data = [
            [
                Paragraph("<b>KPI</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Latest</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Trend</b>", TABLE_HEADER_STYLE),
            ]
        ]

        for metric, values in trends.items():

            arrow = values["arrow"]

            arrow_para = Paragraph(
                f"<font color='{self.arrow_colour(arrow)}'>{arrow}</font>",
                CENTER_STYLE,
            )

            value = values["value"]

            if metric == "CFO Score":

                formatted = fmt_number(value)

            else:

                formatted = fmt_pct(value)

            data.append(
                [
                    Paragraph(metric, SMALL_STYLE),
                    Paragraph(formatted, CENTER_STYLE),
                    arrow_para,
                ]
            )

        table = Table(
            data,
            colWidths=[
                2.6 * inch,
                1.3 * inch,
                0.8 * inch,
            ],
        )

        table.setStyle(WORDWRAP_TABLE_STYLE)

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ############################################################################
    # KPI CARD PANEL
    ############################################################################

    def build_kpi_panel(
        self,
        snapshot,
        trends,
    ):
        """
        Build first-page dashboard.
        """

        left = self.build_snapshot_table(snapshot)

        right = self.build_trend_table(trends)

        panel = Table(
            [
                [
                    left,
                    right,
                ]
            ],
            colWidths=[
                3.55 * inch,
                2.85 * inch,
            ],
        )

        panel.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

        return panel

    ############################################################################
    # HEADER
    ############################################################################

    def create_header(
        self,
        company_name,
        sector_name,
    ):
        """
        Portfolio report header.
        """

        title = Paragraph(
            f"<b>{company_name}</b>",
            TITLE_STYLE,
        )

        subtitle = Paragraph(
            f"{sector_name} Sector",
            SUBTITLE_STYLE,
        )

        table = Table(
            [
                [title],
                [subtitle],
            ],
            colWidths=[7.25 * inch],
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        NAVY,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        15,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        12,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        12,
                    ),
                ]
            )
        )

        return table

    ############################################################################
    # KPI CARD
    ############################################################################

    def build_kpi_table(
        self,
        snapshot,
        trends,
    ):
        """
        Build top KPI summary table.
        """

        data = [
            [
                Paragraph("<b>KPI</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Value</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Trend</b>", TABLE_HEADER_STYLE),
            ]
        ]

        metrics = [
            ("Revenue CAGR", fmt_pct(snapshot["Revenue CAGR"])),
            ("PAT CAGR", fmt_pct(snapshot["PAT CAGR"])),
            ("ROE", fmt_pct(snapshot["ROE"])),
            ("ROCE", fmt_pct(snapshot["ROCE"])),
            ("OPM", fmt_pct(snapshot["OPM"])),
            ("CFO Score", fmt_number(snapshot["CFO Score"])),
        ]

        for metric, value in metrics:

            arrow = trends[metric]["arrow"]

            arrow_para = Paragraph(
                f"<font color='{self.arrow_colour(arrow)}'><b>{arrow}</b></font>",
                CENTER_STYLE,
            )

            data.append(
                [
                    Paragraph(metric, BODY_STYLE),
                    Paragraph(value, CENTER_STYLE),
                    arrow_para,
                ]
            )

        table = Table(
            data,
            colWidths=[
                2.8 * inch,
                1.7 * inch,
                0.8 * inch,
            ],
        )

        table.setStyle(WORDWRAP_TABLE_STYLE)

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        NAVY,
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        WHITE,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "ALIGN",
                        (1, 1),
                        (-1, -1),
                        "CENTER",
                    ),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ############################################################################
    # BUSINESS SNAPSHOT
    ############################################################################

    def build_snapshot_table(
        self,
        snapshot,
    ):
        """
        Company overview.
        """

        allocation = str(snapshot["Capital Allocation"])

        allocation_colour = self.label_colour(allocation)

        data = [
            [
                Paragraph("<b>Field</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Value</b>", TABLE_HEADER_STYLE),
            ],
            [
                "Sector",
                snapshot["Sector"],
            ],
            [
                "Market Cap",
                fmt_currency(snapshot["Market Cap"]),
            ],
            [
                "Composite Score",
                fmt_number(snapshot["Composite"]),
            ],
            [
                "Debt / Equity",
                fmt_number(snapshot["Debt / Equity"]),
            ],
            [
                "FCF CAGR",
                fmt_pct(snapshot["FCF CAGR"]),
            ],
            [
                "FCF Conversion",
                fmt_pct(snapshot["FCF Conversion"]),
            ],
            [
                "CapEx Intensity",
                fmt_pct(snapshot["CapEx"]),
            ],
            [
                Paragraph(
                    "Capital Allocation",
                    BODY_STYLE,
                ),
                Paragraph(
                    f"""
                    <para
                    backColor="{allocation_colour}">
                    {allocation}
                    </para>
                    """,
                    CENTER_STYLE,
                ),
            ],
        ]

        table = Table(
            data,
            colWidths=[
                2.9 * inch,
                2.5 * inch,
            ],
        )

        table.setStyle(WORDWRAP_TABLE_STYLE)

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        NAVY,
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        WHITE,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ############################################################################
    # CHART 1
    ############################################################################

    def create_revenue_pat_chart(
        self,
        history,
    ):
        """
        Revenue CAGR vs PAT CAGR trend.
        """

        years = history["year_number"].astype(str)

        revenue = history["revenue_cagr_5yr"].fillna(0)

        pat = history["pat_cagr_5yr"].fillna(0)

        fig, ax = plt.subplots(figsize=(5.3, 2.8))

        ax.plot(
            years,
            revenue,
            marker="o",
            linewidth=2,
            label="Revenue CAGR",
        )

        ax.plot(
            years,
            pat,
            marker="o",
            linewidth=2,
            label="PAT CAGR",
        )

        ax.set_title("Growth Trend")

        ax.set_ylabel("Percent")

        ax.legend()

        fig.tight_layout()

        return save_chart(fig)

    ############################################################################
    # CHART 2
    ############################################################################

    def create_profitability_chart(
        self,
        history,
    ):
        """
        ROE vs ROCE trend.
        """

        years = history["year_number"].astype(str)

        roe = history["return_on_equity_pct"].fillna(0)

        roce = history["roce_percentage"].fillna(0)

        fig, ax = plt.subplots(figsize=(5.3, 2.8))

        ax.plot(
            years,
            roe,
            marker="o",
            linewidth=2,
            label="ROE",
        )

        ax.plot(
            years,
            roce,
            marker="o",
            linewidth=2,
            label="ROCE",
        )

        ax.set_title("Profitability Trend")

        ax.set_ylabel("Percent")

        ax.legend()

        fig.tight_layout()

        return save_chart(fig)

    ############################################################################
    # CHART PANEL
    ############################################################################

    def build_chart_panel(
        self,
        history,
    ):
        """
        Build chart layout.
        """

        growth_chart = Image(
            self.create_revenue_pat_chart(history),
            width=3.15 * inch,
            height=2.0 * inch,
        )

        profitability_chart = Image(
            self.create_profitability_chart(history),
            width=3.15 * inch,
            height=2.0 * inch,
        )

        panel = Table(
            [
                [
                    growth_chart,
                    profitability_chart,
                ]
            ],
            colWidths=[
                3.2 * inch,
                3.2 * inch,
            ],
        )

        panel.setStyle(
            TableStyle(
                [
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                ]
            )
        )

        return panel

    ############################################################################
    # PAGE FOOTER
    ############################################################################

    def add_page_number(
        self,
        canvas,
        doc,
    ):
        """
        Footer for every page.
        """

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            8,
        )

        canvas.setFillColor(DARK_GREY)

        canvas.drawRightString(
            PAGE_WIDTH - RIGHT_MARGIN,
            0.30 * inch,
            f"Page {canvas.getPageNumber()}",
        )

        canvas.restoreState()

    ############################################################################
    # BUILD PAGE
    ############################################################################

    def build_company_page(
        self,
        company_id,
    ):
        """
        Build one complete
        company portfolio page.
        """

        latest = self.get_company_latest(company_id)

        history = self.get_company_history(company_id)

        snapshot = self.company_snapshot(latest)

        trends = self.company_trends(history)

        story = []

        ####################################################################
        # Header
        ####################################################################

        story.append(
            self.create_header(
                snapshot["Company"],
                snapshot["Sector"],
            )
        )

        story.append(
            Spacer(
                1,
                0.18 * inch,
            )
        )

        ####################################################################
        # KPI + Snapshot
        ####################################################################

        overview = Table(
            [
                [
                    self.build_kpi_table(
                        snapshot,
                        trends,
                    ),
                    self.build_snapshot_table(
                        snapshot,
                    ),
                ]
            ],
            colWidths=[
                3.45 * inch,
                2.95 * inch,
            ],
        )

        overview.setStyle(
            TableStyle(
                [
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        0,
                    ),
                ]
            )
        )

        story.append(overview)

        story.append(
            Spacer(
                1,
                0.22 * inch,
            )
        )

        ####################################################################
        # Charts
        ####################################################################

        story.append(
            Paragraph(
                "Historical Trends",
                SECTION_STYLE,
            )
        )

        story.append(
            Spacer(
                1,
                0.06 * inch,
            )
        )

        story.append(self.build_chart_panel(history))

        return story

    ############################################################################
    # STORY
    ############################################################################

    def build_story(
        self,
        company_id,
    ):
        """
        Build complete story.
        """

        return self.build_company_page(company_id)

    ############################################################################
    # DOCUMENT
    ############################################################################

    def create_document(
        self,
        output_file,
    ):
        """
        Create PDF document.
        """

        return SimpleDocTemplate(
            str(output_file),
            pagesize=A4,
            leftMargin=LEFT_MARGIN,
            rightMargin=RIGHT_MARGIN,
            topMargin=TOP_MARGIN,
            bottomMargin=BOTTOM_MARGIN,
            title="Portfolio Summary",
            author="N100 Financial Intelligence Platform",
        )

    ############################################################################
    # OUTPUT PATH
    ############################################################################

    def get_output_path(
        self,
        company_name,
    ):
        """
        Safe PDF filename.
        """

        safe_name = (
            str(company_name)
            .replace("/", "_")
            .replace("\\", "_")
            .replace(" ", "_")
            .upper()
        )

        return REPORT_DIR / f"{safe_name}.pdf"

    ############################################################################
    # GENERATE SINGLE REPORT
    ############################################################################

    def generate_company_report(
        self,
        company_id,
    ):
        """
        Generate one company PDF.
        """

        latest = self.get_company_latest(company_id)

        if latest is None:

            return False

        company_name = latest["company_name"]

        print(f"Generating : {company_name}")

        story = self.build_story(company_id)

        while len(story) > 0 and isinstance(
            story[-1],
            PageBreak,
        ):
            story.pop()

        output_file = self.get_output_path(company_name)

        document = self.create_document(output_file)

        document.build(
            story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number,
        )

        print(f"Saved : {output_file.name}")

        return True

    ############################################################################
    # VALIDATION
    ############################################################################

    def validate_report(
        self,
        pdf_file,
    ):
        """
        Basic validation.
        """

        if not pdf_file.exists():

            return False

        try:

            size = pdf_file.stat().st_size / 1024

            return size >= 10

        except Exception:

            return False

    ############################################################################
    # GENERATE ALL REPORTS
    ############################################################################

    def generate_all_reports(
        self,
    ):
        """
        Generate portfolio summaries.
        """

        generated = 0
        failed = 0

        print("=" * 80)
        print("GENERATING PORTFOLIO REPORTS")
        print("=" * 80)

        for company_id in self.company_ids:

            try:

                success = self.generate_company_report(company_id)

                if success:

                    generated += 1

                else:

                    failed += 1

            except Exception as exc:

                failed += 1

                print(exc)

        cleanup_temp_directory()

        print()
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)

        print(f"Generated : {generated}")

        print(f"Failed    : {failed}")

        return generated, failed

    ############################################################################
    # VERIFY
    ############################################################################

    def verify_reports(
        self,
    ):
        """
        Verify output folder.
        """

        reports = sorted(REPORT_DIR.glob("*.pdf"))

        print()
        print("=" * 80)
        print("VERIFY REPORTS")
        print("=" * 80)

        total_size = 0

        for pdf in reports:

            size = pdf.stat().st_size / 1024

            total_size += size

            print(f"{pdf.name:<40}" f"{size:>8.1f} KB")

        print()

        print(f"Files : {len(reports)}")

        print(f"Total Size : " f"{total_size:,.1f} KB")

        return reports

    ############################################################################
    # REMOVE OLD REPORTS
    ############################################################################

    def clear_output_directory(
        self,
    ):
        """
        Delete previous PDFs.
        """

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        removed = 0

        for pdf in REPORT_DIR.glob("*.pdf"):

            try:

                pdf.unlink()

                removed += 1

            except Exception:

                pass

        if removed:

            print(f"Removed {removed} old reports.")

    ############################################################################
    # RUN
    ############################################################################

    def run(
        self,
    ):
        """
        Execute pipeline.
        """

        print("=" * 80)
        print("N100 FINANCIAL INTELLIGENCE PLATFORM")
        print("SPRINT 5 - DAY 35")
        print("PORTFOLIO SUMMARY REPORT")
        print("=" * 80)
        print()

        self.clear_output_directory()

        print()

        generated, failed = self.generate_all_reports()

        reports = self.verify_reports()

        print()
        print("=" * 80)
        print("FINAL SUMMARY")
        print("=" * 80)

        print(f"Companies Found      : " f"{len(self.company_ids)}")

        print(f"Reports Generated    : " f"{generated}")

        print(f"Reports Failed       : " f"{failed}")

        print(f"PDF Files Present    : " f"{len(reports)}")

        print()

        if failed == 0:

            print("STATUS : SUCCESS")

        else:

            print("STATUS : COMPLETED WITH WARNINGS")

        print("=" * 80)


####################################################################################
# MAIN
####################################################################################


def main():
    """
    Entry point.
    """

    try:

        generator = PortfolioSummaryGenerator()

        generator.run()

    except KeyboardInterrupt:

        print()
        print("=" * 80)
        print("Generation cancelled.")
        print("=" * 80)

    except Exception as exc:

        print()
        print("=" * 80)
        print("FATAL ERROR")
        print("=" * 80)
        print(exc)

        raise


####################################################################################
# SCRIPT ENTRY
####################################################################################

if __name__ == "__main__":

    main()
