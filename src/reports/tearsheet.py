"""
Company Tearsheet Generator

N100 Financial Intelligence Platform
Sprint 5 - Day 33

Generates professional two-page PDF tearsheets for individual companies.

Page 1
-------
• Navy Header
• Company Name & Ticker
• Six KPI Tiles
• Revenue Bar Chart
• Net Profit Bar Chart
• ROE vs ROCE Line Chart

Page 2
-------
• Balance Sheet Composition
• Cash Flow Waterfall
• Pros
• Cons
• Capital Allocation Badge

Outputs
-------
reports/tearsheets/<COMPANY>_tearsheet.pdf
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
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

# =============================================================================
# PROJECT PATHS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"

REPORT_DIR = PROJECT_ROOT / "reports" / "tearsheets"

TEMP_DIR = PROJECT_ROOT / "temp" / "tearsheet_charts"

# =============================================================================
# PDF SETTINGS
# =============================================================================

PAGE_WIDTH = 8.27 * inch
PAGE_HEIGHT = 11.69 * inch

LEFT_MARGIN = 0.45 * inch
RIGHT_MARGIN = 0.45 * inch
TOP_MARGIN = 0.45 * inch
BOTTOM_MARGIN = 0.45 * inch

# =============================================================================
# COLORS
# =============================================================================

NAVY = colors.HexColor("#163A5F")

LIGHT_BLUE = colors.HexColor("#DCEEFF")

BLUE = colors.HexColor("#4F81BD")

GREEN = colors.HexColor("#5CB85C")

RED = colors.HexColor("#D9534F")

LIGHT_GREEN = colors.HexColor("#EAF6EA")

LIGHT_RED = colors.HexColor("#FCECEC")

LIGHT_GREY = colors.HexColor("#F3F3F3")

DARK_GREY = colors.HexColor("#444444")

WHITE = colors.white

BLACK = colors.black

# =============================================================================
# STYLES
# =============================================================================

styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "TITLE_STYLE",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=22,
    textColor=WHITE,
    alignment=TA_LEFT,
    leading=24,
)

SUBTITLE_STYLE = ParagraphStyle(
    "SUBTITLE_STYLE",
    parent=styles["Heading2"],
    fontName="Helvetica",
    fontSize=10,
    textColor=WHITE,
    alignment=TA_LEFT,
)

SECTION_STYLE = ParagraphStyle(
    "SECTION_STYLE",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12,
    textColor=NAVY,
    spaceAfter=6,
)

BODY_STYLE = ParagraphStyle(
    "BODY_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8.5,
    leading=11,
    alignment=TA_LEFT,
)

SMALL_STYLE = ParagraphStyle(
    "SMALL_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=7.5,
    leading=10,
)

CENTER_STYLE = ParagraphStyle(
    "CENTER_STYLE",
    parent=styles["BodyText"],
    fontName="Helvetica-Bold",
    alignment=TA_CENTER,
    fontSize=10,
)

BADGE_STYLE = ParagraphStyle(
    "BADGE_STYLE",
    parent=styles["Heading2"],
    alignment=TA_CENTER,
    fontName="Helvetica-Bold",
    fontSize=11,
    textColor=WHITE,
)

# =============================================================================
# COMMON TABLE STYLE
# =============================================================================

WORDWRAP_TABLE_STYLE = TableStyle(
    [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("WORDWRAP", (0, 0), (-1, -1), "CJK"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
)

# =============================================================================
# CHART UTILITIES
# =============================================================================


def save_chart(fig):
    """
    Save matplotlib figure to a temporary PNG.

    Returns
    -------
    pathlib.Path
    """

    temp_file = tempfile.NamedTemporaryFile(
        suffix=".png",
        delete=False,
    )

    fig.tight_layout()

    TEMP_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    fig.savefig(
        temp_file.name,
        dpi=180,
        bbox_inches="tight",
    )

    plt.close(fig)

    return Path(temp_file.name)


def cleanup_temp_chart(path):
    """
    Delete temporary chart.
    """

    try:

        os.remove(path)

    except Exception:

        pass


# =============================================================================
# HELPERS
# =============================================================================


def latest_value(series):

    series = series.dropna()

    if len(series) == 0:

        return np.nan

    return series.iloc[-1]


def last_n_years(df, years=10):

    if len(df) <= years:

        return df.copy()

    return df.tail(years).copy()


def safe_number(value, decimals=2):

    if pd.isna(value):

        return "-"

    return f"{value:,.{decimals}f}"


def safe_percent(value):

    if pd.isna(value):

        return "-"

    return f"{value:.2f}%"


def auto_fit_font(text, max_width, base_size=22):

    size = base_size

    while size > 10:

        width = stringWidth(
            text,
            "Helvetica-Bold",
            size,
        )

        if width <= max_width:

            return size

        size -= 1

    return 10


# =============================================================================
# LOAD SUPPORTING DATA
# =============================================================================


def load_pros_cons():

    path = OUTPUT_DIR / "pros_cons_generated.csv"

    if not path.exists():

        return pd.DataFrame()

    return pd.read_csv(path)


def load_cashflow_summary():
    """
    Load the previously generated Cash Flow Intelligence output.
    """

    path = OUTPUT_DIR / "cashflow_intelligence.xlsx"

    if not path.exists():
        raise FileNotFoundError(
            "cashflow_intelligence.xlsx not found. " "Run Day 31 module first."
        )

    return pd.read_excel(path)


# =============================================================================
# TEARSHEET GENERATOR
# =============================================================================


class TearsheetGenerator:
    """
    Two-page company PDF generator.
    """

    def __init__(self):

        self.history = load_historical_company_data()

        self.cashflow_summary = load_cashflow_summary()

        self.pros_cons = load_pros_cons()

    # =========================================================================
    # COMPANY DATA
    # =========================================================================

    def get_company_history(
        self,
        company_id,
    ):

        company = self.history[self.history["company_id"] == company_id].copy()

        company.sort_values(
            "year_number",
            inplace=True,
        )

        company.reset_index(
            drop=True,
            inplace=True,
        )

        return company

    def get_cashflow_summary(
        self,
        company_id,
    ):

        row = self.cashflow_summary[self.cashflow_summary["company_id"] == company_id]

        if row.empty:

            return None

        return row.iloc[0]

    def get_pros(
        self,
        company_id,
    ):

        if self.pros_cons.empty:

            return []

        df = self.pros_cons[
            (self.pros_cons["company_id"] == company_id)
            & (self.pros_cons["type"] == "pro")
        ]

        return df["text"].tolist()

    def get_cons(
        self,
        company_id,
    ):

        if self.pros_cons.empty:

            return []

        df = self.pros_cons[
            (self.pros_cons["company_id"] == company_id)
            & (self.pros_cons["type"] == "con")
        ]

        return df["text"].tolist()

    # =========================================================================
    # HEADER
    # =========================================================================

    def build_header(self, company_history):
        """
        Build the navy report header.
        """

        latest = company_history.iloc[-1]

        company_name = str(latest["company_name"])
        ticker = str(latest["company_id"])
        sector = str(latest["broad_sector"])
        year = str(latest["year"])

        title_size = auto_fit_font(
            company_name,
            max_width=320,
            base_size=22,
        )

        title_style = ParagraphStyle(
            "dynamic_title",
            parent=TITLE_STYLE,
            fontSize=title_size,
            leading=title_size + 2,
        )

        title = Paragraph(
            f"<b>{company_name}</b>",
            title_style,
        )

        subtitle = Paragraph(
            f"{ticker} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"{sector} &nbsp;&nbsp;|&nbsp;&nbsp; {year}",
            SUBTITLE_STYLE,
        )

        table = Table(
            [[title], [subtitle]],
            colWidths=[7.2 * inch],
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ]
            )
        )

        return table

    # =========================================================================
    # KPI TILE
    # =========================================================================

    def create_kpi_tile(
        self,
        title,
        value,
        background=LIGHT_BLUE,
    ):
        """
        Create a KPI tile.
        """

        title_para = Paragraph(
            f"<b>{title}</b>",
            ParagraphStyle(
                "tile_title",
                parent=CENTER_STYLE,
                fontSize=9,
                textColor=DARK_GREY,
            ),
        )

        value_para = Paragraph(
            f"<b>{value}</b>",
            ParagraphStyle(
                "tile_value",
                parent=CENTER_STYLE,
                fontSize=14,
                textColor=NAVY,
            ),
        )

        table = Table(
            [
                [title_para],
                [value_para],
            ],
            colWidths=[2.15 * inch],
            rowHeights=[0.32 * inch, 0.45 * inch],
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), background),
                    ("BOX", (0, 0), (-1, -1), 0.7, NAVY),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        return table

    # =========================================================================
    # KPI GRID
    # =========================================================================

    def build_kpi_grid(
        self,
        company_history,
    ):
        """
        Six KPI dashboard.
        """

        latest = company_history.iloc[-1]

        tiles = [
            self.create_kpi_tile(
                "Revenue CAGR",
                safe_percent(latest["revenue_cagr_5yr"]),
            ),
            self.create_kpi_tile(
                "PAT CAGR",
                safe_percent(latest["pat_cagr_5yr"]),
            ),
            self.create_kpi_tile(
                "ROE",
                safe_percent(latest["return_on_equity_pct"]),
            ),
            self.create_kpi_tile(
                "ROCE",
                safe_percent(latest["roce_percentage"]),
            ),
            self.create_kpi_tile(
                "Debt / Equity",
                safe_number(latest["debt_to_equity"]),
            ),
            self.create_kpi_tile(
                "Market Cap",
                f"{safe_number(latest['market_cap_crore'],0)} Cr",
            ),
        ]

        table = Table(
            [
                tiles[:3],
                tiles[3:],
            ],
            colWidths=[2.25 * inch] * 3,
            rowHeights=[0.95 * inch] * 2,
        )

        table.setStyle(
            TableStyle(
                [
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )

        return table

    # =========================================================================
    # REVENUE CHART
    # =========================================================================

    def create_revenue_chart(
        self,
        company_history,
    ):
        """
        Revenue bar chart.
        """

        data = last_n_years(
            company_history,
            10,
        )

        fig, ax = plt.subplots(
            figsize=(5.0, 2.8),
        )

        ax.bar(
            data["year"],
            data["sales"],
        )

        ax.set_title(
            "Revenue",
            fontsize=11,
        )

        ax.tick_params(
            axis="x",
            rotation=45,
            labelsize=8,
        )

        ax.tick_params(
            axis="y",
            labelsize=8,
        )

        return save_chart(fig)

    # =========================================================================
    # NET PROFIT CHART
    # =========================================================================

    def create_profit_chart(
        self,
        company_history,
    ):
        """
        Net Profit bar chart.
        """

        data = last_n_years(
            company_history,
            10,
        )

        fig, ax = plt.subplots(
            figsize=(5.0, 2.8),
        )

        ax.bar(
            data["year"],
            data["net_profit"],
        )

        ax.set_title(
            "Net Profit",
            fontsize=11,
        )

        ax.tick_params(
            axis="x",
            rotation=45,
            labelsize=8,
        )

        ax.tick_params(
            axis="y",
            labelsize=8,
        )

        return save_chart(fig)

    # =========================================================================
    # ROE vs ROCE CHART
    # =========================================================================

    def create_roe_roce_chart(
        self,
        company_history,
    ):
        """
        ROE vs ROCE trend chart.
        """

        data = last_n_years(
            company_history,
            10,
        )

        fig, ax = plt.subplots(
            figsize=(6.8, 2.8),
        )

        ax.plot(
            data["year"],
            data["return_on_equity_pct"],
            marker="o",
            linewidth=2,
            label="ROE",
        )

        ax.plot(
            data["year"],
            data["roce_percentage"],
            marker="s",
            linewidth=2,
            label="ROCE",
        )

        ax.set_title(
            "ROE vs ROCE",
            fontsize=11,
        )

        ax.set_ylabel("%")

        ax.tick_params(
            axis="x",
            rotation=45,
            labelsize=8,
        )

        ax.tick_params(
            axis="y",
            labelsize=8,
        )

        ax.legend(
            fontsize=8,
            loc="best",
        )

        return save_chart(fig)

    # =========================================================================
    # PAGE 1 CHART BLOCK
    # =========================================================================

    def build_page_one_charts(
        self,
        company_history,
    ):
        """
        Revenue, Profit and ROE/ROCE charts.
        """

        revenue_png = self.create_revenue_chart(company_history)

        profit_png = self.create_profit_chart(company_history)

        ratio_png = self.create_roe_roce_chart(company_history)

        revenue_image = Image(
            str(revenue_png),
            width=3.15 * inch,
            height=2.30 * inch,
        )

        profit_image = Image(
            str(profit_png),
            width=3.15 * inch,
            height=2.30 * inch,
        )

        ratio_image = Image(
            str(ratio_png),
            width=6.45 * inch,
            height=2.55 * inch,
        )

        charts = Table(
            [
                [
                    revenue_image,
                    profit_image,
                ],
                [
                    ratio_image,
                    "",
                ],
            ],
            colWidths=[
                3.20 * inch,
                3.20 * inch,
            ],
        )

        charts.setStyle(
            TableStyle(
                [
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("SPAN", (0, 1), (1, 1)),
                ]
            )
        )

        return charts

    # =========================================================================
    # PAGE 1
    # =========================================================================

    def build_page_one(
        self,
        company_history,
    ):
        """
        Assemble the first page.
        """

        story = []

        story.append(self.build_header(company_history))

        story.append(
            Spacer(
                1,
                0.06 * inch,
            )
        )

        story.append(self.build_kpi_grid(company_history))

        story.append(
            Spacer(
                1,
                0.15 * inch,
            )
        )

        charts = self.build_page_one_charts(company_history)

        story.append(charts)

        story.append(PageBreak())

        return story

    # =========================================================================
    # BALANCE SHEET CHART
    # =========================================================================

    def create_balance_sheet_chart(
        self,
        company_history,
    ):
        """
        Stacked balance sheet composition.
        """

        data = last_n_years(
            company_history,
            10,
        )

        years = data["year"]

        equity = data["equity_capital"].fillna(0) + data["reserves"].fillna(0)

        borrowings = data["borrowings"].fillna(0)

        liabilities = data["other_liabilities"].fillna(0)

        fig, ax = plt.subplots(
            figsize=(6.8, 2.9),
        )

        ax.bar(
            years,
            equity,
            label="Equity",
        )

        ax.bar(
            years,
            borrowings,
            bottom=equity,
            label="Borrowings",
        )

        ax.bar(
            years,
            liabilities,
            bottom=equity + borrowings,
            label="Other Liabilities",
        )

        ax.set_title(
            "Balance Sheet Composition",
            fontsize=11,
        )

        ax.tick_params(
            axis="x",
            rotation=45,
            labelsize=8,
        )

        ax.tick_params(
            axis="y",
            labelsize=8,
        )

        ax.legend(
            fontsize=8,
            loc="best",
        )

        return save_chart(fig)

    # =========================================================================
    # CASH FLOW CHART
    # =========================================================================

    def create_cashflow_chart(
        self,
        company_history,
    ):
        """
        Latest year cash flow bridge.
        """

        latest = company_history.iloc[-1]

        labels = [
            "CFO",
            "CFI",
            "CFF",
            "Net Cash",
        ]

        values = [
            latest["operating_activity"],
            latest["investing_activity"],
            latest["financing_activity"],
            latest["net_cash_flow"],
        ]

        fig, ax = plt.subplots(
            figsize=(6.8, 2.8),
        )

        colors_used = []

        for value in values:

            if value >= 0:

                colors_used.append("#2E8B57")  # Sea Green

            else:

                colors_used.append("#C0392B")  # Dark Red

        ax.bar(
            labels,
            values,
            color=colors_used,
        )

        ax.axhline(
            0,
            linewidth=0.8,
        )

        ax.set_title(
            "Latest Cash Flow",
            fontsize=11,
        )

        ax.tick_params(
            axis="x",
            labelsize=9,
        )

        ax.tick_params(
            axis="y",
            labelsize=8,
        )

        return save_chart(fig)

    # =========================================================================
    # CAPITAL ALLOCATION BADGE
    # =========================================================================

    def build_capital_badge(
        self,
        summary_row,
    ):
        """
        Capital allocation badge.
        """

        label = str(summary_row["capital_allocation_label"])

        if label in [
            "Shareholder Returns",
            "Reinvestor",
        ]:

            background = GREEN

        elif label in [
            "Mixed",
        ]:

            background = colors.orange

        else:

            background = RED

        badge = Table(
            [
                [
                    Paragraph(
                        label,
                        BADGE_STYLE,
                    )
                ]
            ],
            colWidths=[2.6 * inch],
            rowHeights=[0.55 * inch],
        )

        badge.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), background),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOX", (0, 0), (-1, -1), 0.5, BLACK),
                ]
            )
        )

        return badge

    # =========================================================================
    # PROS TABLE
    # =========================================================================

    def build_pros_section(
        self,
        company_id,
    ):
        """
        Build Pros section.
        """

        pros = self.get_pros(company_id)

        if len(pros) == 0:

            pros = ["No significant positive signals available."]

        rows = []

        title = Paragraph(
            "<b>Pros</b>",
            SECTION_STYLE,
        )

        rows.append([title])

        bullet_style = ParagraphStyle(
            "pros_style",
            parent=BODY_STYLE,
            textColor=GREEN,
            leftIndent=10,
        )

        for item in pros:

            rows.append(
                [
                    Paragraph(
                        f"• {item}",
                        bullet_style,
                    )
                ]
            )

        table = Table(
            rows,
            colWidths=[3.2 * inch],
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), LIGHT_GREEN),
                    ("BOX", (0, 0), (-1, -1), 0.35, GREEN),
                    ("WORDWRAP", (0, 0), (-1, -1), "CJK"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )

        return table

    # =========================================================================
    # CONS TABLE
    # =========================================================================

    def build_cons_section(
        self,
        company_id,
    ):
        """
        Build Cons section.
        """

        cons = self.get_cons(company_id)

        if len(cons) == 0:

            cons = ["No significant warning signals available."]

        rows = []

        title = Paragraph(
            "<b>Cons</b>",
            SECTION_STYLE,
        )

        rows.append([title])

        bullet_style = ParagraphStyle(
            "cons_style",
            parent=BODY_STYLE,
            textColor=RED,
            leftIndent=10,
        )

        for item in cons:

            rows.append(
                [
                    Paragraph(
                        f"• {item}",
                        bullet_style,
                    )
                ]
            )

        table = Table(
            rows,
            colWidths=[3.2 * inch],
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, 0), LIGHT_RED),
                    ("BOX", (0, 0), (-1, -1), 0.35, RED),
                    ("WORDWRAP", (0, 0), (-1, -1), "CJK"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )

        return table

    # =========================================================================
    # PAGE 2
    # =========================================================================

    def build_page_two(
        self,
        company_history,
    ):
        """
        Assemble Page 2.
        """

        story = []

        summary = self.get_cashflow_summary(company_history.iloc[-1]["company_id"])

        if summary is None:

            summary = pd.Series(
                {
                    "capital_allocation_label": "Unknown",
                }
            )

        balance_png = self.create_balance_sheet_chart(company_history)

        cashflow_png = self.create_cashflow_chart(company_history)

        balance_chart = Image(
            str(balance_png),
            width=6.2 * inch,
            height=2.2 * inch,
        )

        cashflow_chart = Image(
            str(cashflow_png),
            width=6.2 * inch,
            height=2.0 * inch,
        )

        story.append(
            Paragraph(
                "Balance Sheet Composition",
                SECTION_STYLE,
            )
        )

        story.append(balance_chart)

        story.append(
            Spacer(
                1,
                0.12 * inch,
            )
        )

        story.append(
            Paragraph(
                "Cash Flow Summary",
                SECTION_STYLE,
            )
        )

        story.append(cashflow_chart)

        story.append(
            Spacer(
                1,
                0.18 * inch,
            )
        )

        badge = self.build_capital_badge(summary)

        story.append(
            Paragraph(
                "Capital Allocation",
                SECTION_STYLE,
            )
        )

        story.append(badge)

        story.append(
            Spacer(
                1,
                0.18 * inch,
            )
        )

        pros_table = self.build_pros_section(company_history.iloc[-1]["company_id"])

        cons_table = self.build_cons_section(company_history.iloc[-1]["company_id"])

        pros_cons = Table(
            [
                [
                    pros_table,
                    cons_table,
                ]
            ],
            colWidths=[3.2 * inch, 3.2 * inch],
        )

        pros_cons.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

        story.append(pros_cons)

        return story

    # =========================================================================
    # PDF CALLBACK
    # =========================================================================

    def add_page_number(
        self,
        canvas,
        document,
    ):
        """
        Draw footer with page number.
        """

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            9,
        )

        canvas.drawRightString(
            PAGE_WIDTH - 0.5 * inch,
            0.40 * inch,
            f"Page {document.page}",
        )

        canvas.restoreState()

    # =========================================================================
    # BUILD STORY
    # =========================================================================

    def build_story(
        self,
        company_history,
    ):
        """
        Complete document story.
        """

        story = []

        story.extend(self.build_page_one(company_history))

        story.extend(self.build_page_two(company_history))

        return story

    # =========================================================================
    # GENERATE SINGLE PDF
    # =========================================================================

    def generate_tearsheet(
        self,
        company_id,
        output_file,
    ):
        """
        Generate one company PDF.
        """

        history = self.history[self.history["company_id"] == company_id].copy()

        if history.empty:

            raise ValueError(f"{company_id} not found.")

        history = history.sort_values("year_number")

        output_file = Path(output_file)

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        document = SimpleDocTemplate(
            str(output_file),
            pagesize=A4,
            leftMargin=0.45 * inch,
            rightMargin=0.45 * inch,
            topMargin=0.40 * inch,
            bottomMargin=0.55 * inch,
        )

        story = self.build_story(history)

        document.build(
            story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number,
        )

        # -------------------------------------------------------------
        # Remove temporary PNG files
        # -------------------------------------------------------------

        temp_folder = TEMP_DIR

        if temp_folder.exists():

            for image_file in temp_folder.glob("*.png"):

                try:

                    image_file.unlink()

                except Exception:

                    pass

        return output_file

    # =========================================================================
    # GENERATE BY TICKER
    # =========================================================================

    def generate_company(
        self,
        ticker,
    ):
        """
        Convenience wrapper.
        """

        filename = REPORT_DIR / f"{ticker}_tearsheet.pdf"

        return self.generate_tearsheet(
            ticker,
            filename,
        )

    # =========================================================================
    # QUICK VALIDATION
    # =========================================================================

    def validate_company(
        self,
        ticker,
    ):
        """
        Generate one report and
        print basic validation.
        """

        pdf = self.generate_company(ticker)

        print()

        print("=" * 70)

        print("GENERATED")

        print("=" * 70)

        print(pdf)

        print()

        print(f"Size : {pdf.stat().st_size / 1024:.1f} KB")

        print("=" * 70)

        return pdf


# =============================================================================
# Batch Generation
# =============================================================================


def generate_batch():
    """
    Generate tearsheets for all companies.
    """

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    generator = TearsheetGenerator()

    skipped = []

    generated = []

    grouped = generator.history.groupby("company_id")

    print()
    print("=" * 70)
    print("GENERATING COMPANY TEARSHEETS")
    print("=" * 70)
    print()

    for company_id, history in grouped:

        history = history.sort_values("year_number")

        if len(history) < 3:

            skipped.append(
                {
                    "company_id": company_id,
                    "reason": "Less than 3 years of data",
                }
            )

            continue

        try:

            generator.generate_company(company_id)

            generated.append(company_id)

            print(f"✓ {company_id}")

        except Exception as error:

            skipped.append(
                {
                    "company_id": company_id,
                    "reason": str(error),
                }
            )

            print(f"✗ {company_id}")

    skipped_df = pd.DataFrame(skipped)

    skipped_df.to_csv(
        OUTPUT_DIR / "skipped_tearsheets.csv",
        index=False,
    )

    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)

    print(f"Generated : {len(generated)}")

    print(f"Skipped   : {len(skipped)}")

    print()

    print(f"Reports : {REPORT_DIR}")

    print(f"Log     : {OUTPUT_DIR / 'skipped_tearsheets.csv'}")

    print("=" * 70)


# =============================================================================
# Validation Run
# =============================================================================


def validate_sample_reports():
    """
    Generate required validation reports.
    """

    generator = TearsheetGenerator()

    samples = [
        "TCS",
        "HDFCBANK",
        "RELIANCE",
        "SUNPHARMA",
        "TATASTEEL",
    ]

    print()
    print("=" * 70)
    print("VALIDATION REPORTS")
    print("=" * 70)

    for ticker in samples:

        try:

            generator.validate_company(ticker)

        except Exception as error:

            print(f"{ticker} -> {error}")


# =============================================================================
# Main
# =============================================================================


def main():
    """
    Execute Day 33 pipeline.
    """

    print()
    print("=" * 70)
    print("N100 FINANCIAL INTELLIGENCE PLATFORM")
    print("Sprint 5 - Day 33")
    print("PDF Tearsheet Generator")
    print("=" * 70)

    validate_sample_reports()

    print()

    answer = input("\nGenerate all company tearsheets? (y/n): ").strip().lower()

    if answer == "y":

        generate_batch()

    else:

        print("\nBatch generation skipped.")

    print()

    print("=" * 70)
    print("DONE")
    print("=" * 70)


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":

    main()
