"""Build the Excel dashboard (live COUNTIFS formulas + native charts)."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data/processed"
t = pd.read_csv(D / "titles.csv")[["show_id", "type", "title", "release_year", "year_added", "rating", "audience"]]
g, c = pd.read_csv(D / "title_genre.csv"), pd.read_csv(D / "title_country.csv")

wb = Workbook(); dash = wb.active; dash.title = "Dashboard"; calc = wb.create_sheet("Analysis")
def data_sheet(name, df):
    ws = wb.create_sheet(name); ws.append(list(df.columns))
    for row in df.astype(object).where(df.notna(), None).values.tolist():
        ws.append(row)
    for x in ws[1]: x.font = Font(name="Arial", bold=True)
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    for col in "ABC": ws.column_dimensions[col].width = 24
    return len(df) + 1
n = data_sheet("Titles", t); ng = data_sheet("Genres", g); nc = data_sheet("Countries", c)

def block(row, header, labels, formulas):
    calc.append([]) if False else None
    for j, h in enumerate(header, 1):
        x = calc.cell(row, j, h); x.font = Font(name="Arial", bold=True, color="FFFFFF")
        x.fill = PatternFill("solid", fgColor="B20710")
    for i, lab in enumerate(labels, row + 1):
        calc.cell(i, 1, lab).font = Font(name="Arial")
        for j, f in enumerate(formulas, 2):
            calc.cell(i, j, f.format(r=i)).font = Font(name="Arial")
    return row, row + len(labels)

years = list(range(2015, 2022))
yr = block(1, ["Year added", "Movies", "TV Shows"], years,
           [f'=COUNTIFS(Titles!$E$2:$E${n},$A{{r}},Titles!$B$2:$B${n},"Movie")',
            f'=COUNTIFS(Titles!$E$2:$E${n},$A{{r}},Titles!$B$2:$B${n},"TV Show")'])
gr = block(11, ["Genre", "Titles"], g.genre.value_counts().head(10).index.tolist(),
           [f"=COUNTIF(Genres!$B$2:$B${ng},$A{{r}})"])
cr = block(24, ["Country", "Titles"], c.country.value_counts().head(10).index.tolist(),
           [f"=COUNTIF(Countries!$B$2:$B${nc},$A{{r}})"])
for col in "ABC": calc.column_dimensions[col].width = 22

dash["A1"] = "Netflix Content Dashboard"; dash["A1"].font = Font(name="Arial", size=20, bold=True, color="B20710")
dash["A2"] = "Catalog snapshot up to September 2021 (2021 is a partial year)"
kpis = [("Total titles", f"=COUNTA(Titles!A2:A{n})"), ("Movies", f'=COUNTIF(Titles!B2:B{n},"Movie")'),
        ("TV Shows", f'=COUNTIF(Titles!B2:B{n},"TV Show")'), ("Movie share", "=B5/A5")]
for j, (label, f) in enumerate(kpis):
    col = "ABCD"[j]
    dash[f"{col}4"] = label; dash[f"{col}4"].font = Font(name="Arial", bold=True)
    dash[f"{col}5"] = f; dash[f"{col}5"].font = Font(name="Arial", size=18, bold=True)
    dash.column_dimensions[col].width = 20
dash["D5"].number_format = "0.0%"

def chart(kind, title, span, cols, anchor, horizontal=False):
    ch = kind(); ch.title = title; ch.width, ch.height = 18, 8
    a, b = span
    ch.add_data(Reference(calc, min_col=2, max_col=cols, min_row=a, max_row=b), titles_from_data=True)
    ch.set_categories(Reference(calc, min_col=1, min_row=a + 1, max_row=b))
    if horizontal: ch.type = "bar"; ch.x_axis.scaling.orientation = "maxMin"
    ch.roundedCorners = False; ch.title.overlay = False; ch.legend.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    if cols == 2: ch.legend = None
    dash.add_chart(ch, anchor)
chart(LineChart, "Content added per year", yr, 3, "A7")
chart(BarChart, "Top 10 genres", gr, 2, "A24", True)
chart(BarChart, "Top 10 countries", cr, 2, "A41", True)
(ROOT / "excel").mkdir(exist_ok=True)
wb.save(ROOT / "excel/Netflix_Dashboard.xlsx")
