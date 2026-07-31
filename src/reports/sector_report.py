"""
Sector Report Generator

N100 Financial Intelligence Platform
Sprint 5 - Day 34

Generates professional sector-wise PDF reports.

Each report contains

Page 1
------
• Sector Header
• Sector Summary
• Median KPI Dashboard
• Sector Charts

Remaining Pages
---------------
• Company Comparison Table
• Automatic Pagination
• Word Wrapped Cells

Outputs
-------
reports/
    sector/
        <SECTOR>_report.pdf
"""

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

REPORT_DIR = PROJECT_ROOT / "reports" / "sector"

TEMP_DIR = PROJECT_ROOT / "temp" / "sector_charts"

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
    fontSize=24,
    leading=26,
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
    spaceAfter=5,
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
    fontSize=9,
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
    Safely convert a value to float.

    Parameters
    ----------
    value : Any

    Returns
    -------
    float
    """
    try:
        if pd.isna(value):
            return default
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    """
    Safely convert a value to int.
    """
    try:
        if pd.isna(value):
            return default
        return int(value)
    except Exception:
        return default


def fmt_number(value, decimals=2):
    """
    Format numeric values for PDF.
    """
    value = safe_float(value)

    return f"{value:,.{decimals}f}"


def fmt_pct(value, decimals=1):
    """
    Format percentage values.
    """
    value = safe_float(value)

    return f"{value:.{decimals}f}%"


def fmt_currency(value):
    """
    Format market cap and EV values.
    """
    value = safe_float(value)

    return f"₹ {value:,.0f} Cr"


def latest_year_dataframe(df):
    """
    Return latest financial year rows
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
    Load Sprint 5 cashflow intelligence output.
    """

    if not CASHFLOW_FILE.exists():
        raise FileNotFoundError(f"Missing file:\n{CASHFLOW_FILE}")

    return pd.read_excel(CASHFLOW_FILE)


####################################################################################
# MERGE DATA
####################################################################################


def prepare_sector_dataframe():
    """
    Merge historical loader with
    cashflow intelligence.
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
    Save matplotlib figure to temp file.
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
    Delete temporary chart images.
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


def fit_font_size(text, width, maximum=11, minimum=7):
    """
    Reduce font size until text fits.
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


def alternating_table_style(table, start_row=1):
    """
    Apply alternating row colours.
    """

    rows = len(table._cellvalues)

    for row in range(start_row, rows):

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
# SECTOR REPORT GENERATOR
####################################################################################


class SectorReportGenerator:
    """
    Generates professional PDF reports
    for every broad sector.
    """

    def __init__(self):

        print("=" * 80)
        print("Loading sector data...")
        print("=" * 80)

        self.df = prepare_sector_dataframe()

        if self.df.empty:
            raise ValueError("Historical dataframe is empty.")

        ####################################################################
        # Latest Year Data
        ####################################################################

        self.latest_df = latest_year_dataframe(self.df)

        ####################################################################
        # Sector List
        ####################################################################

        self.sectors = (
            self.latest_df["broad_sector"]
            .dropna()
            .astype(str)
            .sort_values()
            .unique()
            .tolist()
        )

        print(f"Sectors Found : {len(self.sectors)}")

        ####################################################################
        # Output Directory
        ####################################################################

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

    ############################################################################
    # BASIC HELPERS
    ############################################################################

    def get_sector_dataframe(self, sector_name):
        """
        Return only companies
        belonging to one sector.
        """

        sector_df = self.latest_df[self.latest_df["broad_sector"] == sector_name].copy()

        sector_df.sort_values(
            by="company_name",
            inplace=True,
        )

        sector_df.reset_index(
            drop=True,
            inplace=True,
        )

        return sector_df

    ###########################################################################
    # KPI SUMMARY
    ###########################################################################

    def calculate_sector_summary(self, sector_df):
        """
        Calculate median KPIs
        for sector dashboard.
        """

        summary = {}

        summary["companies"] = len(sector_df)

        summary["median_revenue_cagr"] = sector_df["revenue_cagr_5yr"].median()

        summary["median_pat_cagr"] = sector_df["pat_cagr_5yr"].median()

        summary["median_roe"] = sector_df["return_on_equity_pct"].median()

        summary["median_roce"] = sector_df["roce_percentage"].median()

        summary["median_opm"] = sector_df["operating_profit_margin_pct"].median()

        summary["median_de"] = sector_df["debt_to_equity"].median()

        summary["median_market_cap"] = sector_df["market_cap_crore"].median()

        summary["median_quality"] = sector_df["composite_quality_score"].median()

        summary["median_cfo_score"] = sector_df["cfo_quality_score"].median()

        summary["median_capex"] = sector_df["capex_intensity_pct"].median()

        return summary

    ###########################################################################
    # TOP PERFORMERS
    ###########################################################################

    def calculate_top_performers(self, sector_df):
        """
        Identify best performing
        companies for dashboard.
        """

        winners = {}

        try:

            winners["roe"] = sector_df.loc[
                sector_df["return_on_equity_pct"].idxmax(),
                "company_name",
            ]

        except Exception:
            winners["roe"] = "-"

        try:

            winners["revenue"] = sector_df.loc[
                sector_df["revenue_cagr_5yr"].idxmax(),
                "company_name",
            ]

        except Exception:
            winners["revenue"] = "-"

        try:

            winners["quality"] = sector_df.loc[
                sector_df["composite_quality_score"].idxmax(),
                "company_name",
            ]

        except Exception:
            winners["quality"] = "-"

        try:

            winners["market_cap"] = sector_df.loc[
                sector_df["market_cap_crore"].idxmax(),
                "company_name",
            ]

        except Exception:
            winners["market_cap"] = "-"

        try:

            winners["cfo"] = sector_df.loc[
                sector_df["cfo_quality_score"].idxmax(),
                "company_name",
            ]

        except Exception:
            winners["cfo"] = "-"

        return winners

    ###########################################################################
    # REPORT HEADER
    ###########################################################################

    def create_header(self, sector_name):
        """
        Header shown at top
        of first page.
        """

        title = Paragraph(
            f"<b>{sector_name}</b>",
            TITLE_STYLE,
        )

        subtitle = Paragraph(
            "Sector Performance Report",
            SUBTITLE_STYLE,
        )

        table = Table(
            [
                [title],
                [subtitle],
            ],
            colWidths=[7.3 * inch],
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
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        12,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        12,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        15,
                    ),
                ]
            )
        )

        return table

    ###########################################################################
    # KPI DASHBOARD
    ###########################################################################

    def build_summary_table(self, summary):
        """
        Build the median KPI dashboard shown
        on the first page.
        """

        data = [
            [
                Paragraph("<b>Metric</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Value</b>", TABLE_HEADER_STYLE),
            ],
            ["Companies", str(summary["companies"])],
            ["Median Revenue CAGR", fmt_pct(summary["median_revenue_cagr"])],
            ["Median PAT CAGR", fmt_pct(summary["median_pat_cagr"])],
            ["Median ROE", fmt_pct(summary["median_roe"])],
            ["Median ROCE", fmt_pct(summary["median_roce"])],
            ["Median OPM", fmt_pct(summary["median_opm"])],
            ["Median Debt / Equity", fmt_number(summary["median_de"])],
            ["Median Market Cap", fmt_currency(summary["median_market_cap"])],
            [
                "Median Composite Score",
                fmt_number(summary["median_quality"]),
            ],
            [
                "Median CFO Quality",
                fmt_number(summary["median_cfo_score"]),
            ],
            [
                "Median CapEx Intensity",
                fmt_pct(summary["median_capex"]),
            ],
        ]

        table = Table(
            data,
            colWidths=[3.2 * inch, 2.3 * inch],
        )

        table.setStyle(WORDWRAP_TABLE_STYLE)

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                    ("BACKGROUND", (0, 1), (-1, -1), WHITE),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ###########################################################################
    # TOP PERFORMERS TABLE
    ###########################################################################

    def build_top_performers_table(self, winners):
        """
        Table displaying best companies
        in the sector.
        """

        data = [
            [
                Paragraph("<b>Category</b>", TABLE_HEADER_STYLE),
                Paragraph("<b>Company</b>", TABLE_HEADER_STYLE),
            ],
            ["Highest ROE", winners["roe"]],
            ["Highest Revenue CAGR", winners["revenue"]],
            ["Highest Quality Score", winners["quality"]],
            ["Largest Market Cap", winners["market_cap"]],
            ["Best CFO Quality", winners["cfo"]],
        ]

        table = Table(
            data,
            colWidths=[2.6 * inch, 3.2 * inch],
        )

        table.setStyle(WORDWRAP_TABLE_STYLE)

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ###########################################################################
    # FOOTER
    ###########################################################################

    def add_page_number(self, canvas, doc):
        """
        Footer printed on every page.
        """

        canvas.saveState()

        canvas.setFont(
            "Helvetica",
            8,
        )

        canvas.setFillColor(DARK_GREY)

        page = canvas.getPageNumber()

        canvas.drawRightString(
            PAGE_WIDTH - RIGHT_MARGIN,
            0.30 * inch,
            f"Page {page}",
        )

        canvas.restoreState()

    ###########################################################################
    # CHART 1
    ###########################################################################

    def create_growth_chart(self, sector_df):
        """
        Revenue CAGR vs PAT CAGR.
        """

        fig, ax = plt.subplots(figsize=(5.2, 3.0))

        values = [
            sector_df["revenue_cagr_5yr"].median(),
            sector_df["pat_cagr_5yr"].median(),
        ]

        labels = [
            "Revenue CAGR",
            "PAT CAGR",
        ]

        ax.bar(
            labels,
            values,
        )

        ax.set_ylabel("Percent")

        ax.set_title("Median Growth")

        fig.tight_layout()

        return save_chart(fig)

    ###########################################################################
    # CHART 2
    ###########################################################################

    def create_quality_histogram(self, sector_df):
        """
        Composite Quality distribution.
        """

        fig, ax = plt.subplots(figsize=(5.2, 3.0))

        scores = sector_df["composite_quality_score"].dropna()

        ax.hist(
            scores,
            bins=8,
        )

        ax.set_xlabel("Composite Score")

        ax.set_ylabel("Companies")

        ax.set_title("Quality Score Distribution")

        fig.tight_layout()

        return save_chart(fig)

    ###########################################################################
    # CHART 3
    ###########################################################################

    def create_market_cap_chart(self, sector_df):
        """
        Market Cap comparison.
        """

        ranking = sector_df.sort_values(
            "market_cap_crore",
            ascending=True,
        )

        fig, ax = plt.subplots(figsize=(6.2, 4.0))

        ax.barh(
            ranking["company_name"],
            ranking["market_cap_crore"],
        )

        ax.set_xlabel("Market Cap (Cr)")

        ax.set_title("Market Capitalization")

        fig.tight_layout()

        return save_chart(fig)

    ###########################################################################
    # PAGE 1 - CHART SECTION
    ###########################################################################

    def build_chart_panel(self, sector_df):
        """
        Build the three sector charts arranged
        for the first page.
        """

        growth_chart = self.create_growth_chart(sector_df)
        quality_chart = self.create_quality_histogram(sector_df)
        market_chart = self.create_market_cap_chart(sector_df)

        growth_img = Image(
            growth_chart,
            width=3.1 * inch,
            height=2.0 * inch,
        )

        quality_img = Image(
            quality_chart,
            width=3.1 * inch,
            height=2.0 * inch,
        )

        market_img = Image(
            market_chart,
            width=6.35 * inch,
            height=2.55 * inch,
        )

        top_row = Table(
            [
                [
                    growth_img,
                    quality_img,
                ]
            ],
            colWidths=[
                3.2 * inch,
                3.2 * inch,
            ],
        )

        top_row.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )

        panel = Table(
            [
                [top_row],
                [Spacer(1, 0.08 * inch)],
                [market_img],
            ],
            colWidths=[6.45 * inch],
        )

        panel.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

        return panel

    ###########################################################################
    # PAGE 1 - SUMMARY SECTION
    ###########################################################################

    def build_first_page(self, sector_name):
        """
        Build the complete first page
        of the sector report.
        """

        story = []

        sector_df = self.get_sector_dataframe(sector_name)

        summary = self.calculate_sector_summary(sector_df)

        winners = self.calculate_top_performers(sector_df)

        ####################################################################
        # Header
        ####################################################################

        story.append(self.create_header(sector_name))

        story.append(
            Spacer(
                1,
                0.18 * inch,
            )
        )

        ####################################################################
        # Section Title
        ####################################################################

        story.append(
            Paragraph(
                "Sector Summary",
                SECTION_STYLE,
            )
        )

        story.append(
            Spacer(
                1,
                0.05 * inch,
            )
        )

        ####################################################################
        # KPI Dashboard + Winners
        ####################################################################

        dashboard = Table(
            [
                [
                    self.build_summary_table(summary),
                    self.build_top_performers_table(winners),
                ]
            ],
            colWidths=[
                3.45 * inch,
                2.95 * inch,
            ],
        )

        dashboard.setStyle(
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

        story.append(dashboard)

        story.append(
            Spacer(
                1,
                0.20 * inch,
            )
        )

        ####################################################################
        # Charts
        ####################################################################

        story.append(
            Paragraph(
                "Sector Analytics",
                SECTION_STYLE,
            )
        )

        story.append(
            Spacer(
                1,
                0.05 * inch,
            )
        )

        story.append(self.build_chart_panel(sector_df))

        story.append(PageBreak())

        return story

    ###########################################################################
    # COMPANY TABLE HEADERS
    ###########################################################################

    def get_company_table_headers(self):
        """
        Returns formatted table headers.
        """

        return [
            Paragraph("<b>Company</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>Revenue<br/>CAGR</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>PAT<br/>CAGR</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>ROE</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>ROCE</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>OPM</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>D/E</b>", TABLE_HEADER_STYLE),
            Paragraph("<b>Market Cap</b>", TABLE_HEADER_STYLE),
        ]

    ###########################################################################
    # COMPANY TABLE ROWS
    ###########################################################################

    def company_row(self, row):
        """
        Create one formatted company row.
        """

        return [
            Paragraph(
                str(row["company_name"]),
                SMALL_STYLE,
            ),
            Paragraph(
                fmt_pct(row["revenue_cagr_5yr"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_pct(row["pat_cagr_5yr"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_pct(row["return_on_equity_pct"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_pct(row["roce_percentage"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_pct(row["operating_profit_margin_pct"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_number(row["debt_to_equity"]),
                CENTER_STYLE,
            ),
            Paragraph(
                fmt_currency(row["market_cap_crore"]),
                CENTER_STYLE,
            ),
        ]

    ###########################################################################
    # BUILD ONE TABLE
    ###########################################################################

    def build_company_table(self, dataframe):
        """
        Build comparison table.
        """

        table_data = [self.get_company_table_headers()]

        for _, row in dataframe.iterrows():

            table_data.append(self.company_row(row))

        table = Table(
            table_data,
            repeatRows=1,
            colWidths=[
                2.35 * inch,
                0.72 * inch,
                0.72 * inch,
                0.60 * inch,
                0.60 * inch,
                0.60 * inch,
                0.55 * inch,
                1.05 * inch,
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
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                ]
            )
        )

        alternating_table_style(table)

        return table

    ###########################################################################
    # TABLE PAGE TITLE
    ###########################################################################

    def comparison_title(self, sector_name):
        """
        Title displayed above company comparison table.
        """

        return Paragraph(
            f"<b>{sector_name} - Company Comparison</b>",
            SECTION_STYLE,
        )

    ###########################################################################
    # SPLIT DATAFRAME
    ###########################################################################

    def split_dataframe(self, dataframe, rows_per_page=22):
        """
        Split dataframe into printable chunks.
        """

        chunks = []

        total_rows = len(dataframe)

        for start in range(
            0,
            total_rows,
            rows_per_page,
        ):

            end = start + rows_per_page

            chunks.append(dataframe.iloc[start:end].copy())

        return chunks

    ###########################################################################
    # BUILD COMPARISON PAGES
    ###########################################################################

    def build_company_pages(self, sector_name):
        """
        Build all company comparison pages
        for a sector.
        """

        story = []

        sector_df = self.get_sector_dataframe(sector_name)

        chunks = self.split_dataframe(
            sector_df,
            rows_per_page=22,
        )

        total_pages = len(chunks)

        for page_index, chunk in enumerate(chunks):

            ###################################################################
            # Page Heading
            ###################################################################

            story.append(self.comparison_title(sector_name))

            story.append(
                Spacer(
                    1,
                    0.10 * inch,
                )
            )

            ###################################################################
            # Summary Text
            ###################################################################

            summary_text = (
                f"This section compares "
                f"<b>{len(sector_df)}</b> companies "
                f"in the <b>{sector_name}</b> sector "
                f"using the latest available financial metrics."
            )

            story.append(
                Paragraph(
                    summary_text,
                    BODY_STYLE,
                )
            )

            story.append(
                Spacer(
                    1,
                    0.15 * inch,
                )
            )

            ###################################################################
            # Company Table
            ###################################################################

            company_table = self.build_company_table(chunk)

            story.append(company_table)

            ###################################################################
            # Page Information
            ###################################################################

            story.append(
                Spacer(
                    1,
                    0.12 * inch,
                )
            )

            footer_table = Table(
                [
                    [
                        Paragraph(
                            f"Records : {len(chunk)}",
                            SMALL_STYLE,
                        ),
                        Paragraph(
                            (f"Page {page_index + 1}" f" of {total_pages}"),
                            SMALL_STYLE,
                        ),
                    ]
                ],
                colWidths=[
                    3.2 * inch,
                    3.2 * inch,
                ],
            )

            footer_table.setStyle(
                TableStyle(
                    [
                        (
                            "ALIGN",
                            (0, 0),
                            (0, 0),
                            "LEFT",
                        ),
                        (
                            "ALIGN",
                            (1, 0),
                            (1, 0),
                            "RIGHT",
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

            story.append(footer_table)

            ###################################################################
            # Page Break
            ###################################################################

            if page_index != total_pages - 1:

                story.append(PageBreak())

        return story

    ###########################################################################
    # BUILD COMPLETE STORY
    ###########################################################################

    def build_story(self, sector_name):
        """
        Build the complete report story
        for a single sector.
        """

        story = []

        #######################################################################
        # First Page
        #######################################################################

        story.extend(self.build_first_page(sector_name))

        #######################################################################
        # Remaining Comparison Pages
        #######################################################################

        story.extend(self.build_company_pages(sector_name))

        return story

    ###########################################################################
    # OUTPUT FILE
    ###########################################################################

    def get_output_path(self, sector_name):
        """
        Return output PDF path.
        """

        safe_name = (
            str(sector_name)
            .replace("/", "_")
            .replace("\\", "_")
            .replace(" ", "_")
            .upper()
        )

        return REPORT_DIR / f"{safe_name}_report.pdf"

    ###########################################################################
    # PDF DOCUMENT
    ###########################################################################

    def create_document(self, output_file):
        """
        Create ReportLab document.
        """

        return SimpleDocTemplate(
            str(output_file),
            pagesize=A4,
            leftMargin=LEFT_MARGIN,
            rightMargin=RIGHT_MARGIN,
            topMargin=TOP_MARGIN,
            bottomMargin=BOTTOM_MARGIN,
            title="Sector Report",
            author="N100 Financial Intelligence Platform",
        )

    ###########################################################################
    # GENERATE SINGLE REPORT
    ###########################################################################

    def generate_sector_report(self, sector_name):
        """
        Generate one sector PDF.
        """

        print("-" * 80)
        print(f"Generating : {sector_name}")

        sector_df = self.get_sector_dataframe(sector_name)

        if sector_df.empty:

            print("Skipped (No Companies)")
            return False

        output_file = self.get_output_path(sector_name)

        story = self.build_story(sector_name)

        ####################################################################
        # Remove trailing PageBreak if present
        ####################################################################

        while len(story) > 0 and isinstance(story[-1], PageBreak):
            story.pop()

        document = self.create_document(output_file)

        document.build(
            story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number,
        )

        print(f"Saved : {output_file.name}")

        return True

    ###########################################################################
    # VALIDATE REPORT
    ###########################################################################

    def validate_report(self, output_file):
        """
        Validate generated PDF.
        """

        if not output_file.exists():
            return False

        try:

            size_kb = output_file.stat().st_size / 1024

            if size_kb < 10:
                return False

        except Exception:
            return False

        return True

    ###########################################################################
    # REPORT STATISTICS
    ###########################################################################

    def sector_statistics(self, sector_df):
        """
        Calculate additional sector statistics
        displayed in console.
        """

        stats = {}

        stats["companies"] = len(sector_df)

        stats["median_market_cap"] = sector_df["market_cap_crore"].median()

        stats["median_roe"] = sector_df["return_on_equity_pct"].median()

        stats["median_quality"] = sector_df["composite_quality_score"].median()

        stats["highest_market_cap"] = sector_df["market_cap_crore"].max()

        stats["highest_quality"] = sector_df["composite_quality_score"].max()

        return stats

    ###########################################################################
    # PRINT REPORT SUMMARY
    ###########################################################################

    def print_sector_summary(
        self,
        sector_name,
        sector_df,
    ):
        """
        Print report summary.
        """

        stats = self.sector_statistics(sector_df)

        print(f"Sector               : {sector_name}")

        print(f"Companies           : " f"{stats['companies']}")

        print(f"Median ROE          : " f"{fmt_pct(stats['median_roe'])}")

        print(f"Median Quality      : " f"{fmt_number(stats['median_quality'])}")

        print(f"Median Market Cap   : " f"{fmt_currency(stats['median_market_cap'])}")

        print(f"Largest Market Cap  : " f"{fmt_currency(stats['highest_market_cap'])}")

        print(f"Highest Quality     : " f"{fmt_number(stats['highest_quality'])}")

    ###########################################################################
    # GENERATE SINGLE REPORT WRAPPER
    ###########################################################################

    def run_sector(self, sector_name):
        """
        Generate one sector report with
        validation and logging.
        """

        sector_df = self.get_sector_dataframe(sector_name)

        if sector_df.empty:

            print(f"Skipping {sector_name}")

            return False

        self.print_sector_summary(
            sector_name,
            sector_df,
        )

        generated = self.generate_sector_report(sector_name)

        if not generated:
            return False

        output_file = self.get_output_path(sector_name)

        if self.validate_report(output_file):

            print("Validation          : PASSED")

            print()

            return True

        print("Validation          : FAILED")

        print()

        return False

    ###########################################################################
    # GENERATE ALL SECTOR REPORTS
    ###########################################################################

    def generate_all_reports(self):
        """
        Generate PDF reports for all sectors.
        """

        print("=" * 80)
        print("GENERATING SECTOR REPORTS")
        print("=" * 80)

        generated = 0
        failed = 0

        generated_reports = []
        failed_reports = []

        for sector in self.sectors:

            try:

                success = self.run_sector(sector)

                if success:

                    generated += 1

                    generated_reports.append(sector)

                else:

                    failed += 1

                    failed_reports.append(sector)

            except Exception as e:

                print()

                print(f"ERROR : {sector}")

                print(str(e))

                print()

                failed += 1

                failed_reports.append(sector)

        ####################################################################
        # Cleanup
        ####################################################################

        cleanup_temp_directory()

        ####################################################################
        # Summary
        ####################################################################

        print("=" * 80)
        print("REPORT GENERATION SUMMARY")
        print("=" * 80)

        print(f"Total Sectors      : {len(self.sectors)}")

        print(f"Reports Generated  : {generated}")

        print(f"Failed             : {failed}")

        print()

        if generated_reports:

            print("-" * 80)
            print("GENERATED REPORTS")
            print("-" * 80)

            for sector in generated_reports:

                print(f"✓ {sector}")

            print()

        if failed_reports:

            print("-" * 80)
            print("FAILED REPORTS")
            print("-" * 80)

            for sector in failed_reports:

                print(f"✗ {sector}")

            print()

        return {
            "generated": generated,
            "failed": failed,
            "generated_reports": generated_reports,
            "failed_reports": failed_reports,
        }

    ###########################################################################
    # VERIFY OUTPUT FILES
    ###########################################################################

    def verify_reports(self):
        """
        Verify all generated PDFs exist.
        """

        report_files = sorted(REPORT_DIR.glob("*.pdf"))

        print("=" * 80)
        print("VERIFYING OUTPUT")
        print("=" * 80)

        print(f"PDF Files Found : {len(report_files)}")

        total_size = 0

        for pdf in report_files:

            size = pdf.stat().st_size / 1024

            total_size += size

            print(f"{pdf.name:<40} " f"{size:>8.1f} KB")

        print()

        print(f"Total Size : " f"{total_size:,.1f} KB")

        return report_files

    ###########################################################################
    # DELETE OLD REPORTS
    ###########################################################################

    def clear_output_directory(self):
        """
        Remove old PDF reports.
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

        return removed

    ###########################################################################
    # RUN COMPLETE PIPELINE
    ###########################################################################

    def run(self):
        """
        Execute the complete sector report pipeline.
        """

        print("=" * 80)
        print("N100 FINANCIAL INTELLIGENCE PLATFORM")
        print("SPRINT 5 - DAY 34")
        print("SECTOR REPORT GENERATION")
        print("=" * 80)
        print()

        ####################################################################
        # Remove old reports
        ####################################################################

        self.clear_output_directory()

        print()

        ####################################################################
        # Generate Reports
        ####################################################################

        summary = self.generate_all_reports()

        print()

        ####################################################################
        # Verify
        ####################################################################

        report_files = self.verify_reports()

        print()

        ####################################################################
        # Final Console Summary
        ####################################################################

        print("=" * 80)
        print("FINAL SUMMARY")
        print("=" * 80)

        print(f"Sectors Detected      : {len(self.sectors)}")

        print(f"Reports Generated     : {summary['generated']}")

        print(f"Reports Failed        : {summary['failed']}")

        print(f"PDF Files Present     : {len(report_files)}")

        print()

        if summary["failed"] == 0:

            print("STATUS : SUCCESS")

        else:

            print("STATUS : COMPLETED WITH WARNINGS")

        print("=" * 80)

        return summary


####################################################################################
# MAIN
####################################################################################


def main():
    """
    Entry point.
    """

    try:

        generator = SectorReportGenerator()

        generator.run()

    except KeyboardInterrupt:

        print()
        print("=" * 80)
        print("Generation cancelled by user.")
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
