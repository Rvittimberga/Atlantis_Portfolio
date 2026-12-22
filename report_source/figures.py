"""Figures and data tables of the investment report, read from the Excel model.

Run from this folder:  python figures.py          (writes figures/*.pdf and tables/*.tex)
Then:                  pdflatex report.tex        (three times, for cross-references)
Needs the packages of ../check/requirements.txt plus matplotlib.
Country outlines: world-atlas countries-110m (Natural Earth, public domain).

Three calculations here are not in the workbook and are labelled as such in the report:
  * the combined backtest variant (vision stocks -> index AND private markets -> listed proxies),
  * the break-even alpha of the views,
  * the expected net cost of the put spreads under the model's own return assumptions.
"""
import json, warnings
from pathlib import Path
import numpy as np, openpyxl
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.patches import Polygon
from scipy.stats import norm
warnings.filterwarnings("ignore")

HERE = Path(__file__).parent
FIG, TAB = HERE / "figures", HERE / "tables"
FIG.mkdir(exist_ok=True); TAB.mkdir(exist_ok=True)
wb = openpyxl.load_workbook(HERE.parent / "Atlantis_AFGF_portfolio_model.xlsx", data_only=True)
P, CMA, BT, AT, VE, LL, ST, FF, DV, IE, RD, HO = (wb[n] for n in (
    "Portfolio", "CMA", "Backtest", "Attribution", "VaR & ES", "Liquidity & leverage", "Stress tests",
    "Factors & FX", "Derivatives", "Implementation & ESG", "Risk data", "BBG holdings"))

# ---------- style
BLUE, TEAL, ORANGE, GREY = "#1F4E9E", "#1F9AA8", "#D9780A", "#8A94A3"
INK, MUTED, GRID, PALE = "#1B2330", "#5A6472", "#E3E7EC", "#D5DFEE"
mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["TeX Gyre Heros", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 7.2, "axes.labelsize": 7.2, "xtick.labelsize": 6.8, "ytick.labelsize": 6.8, "legend.fontsize": 6.8,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#B8C0CA", "axes.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": .5, "axes.axisbelow": True,
    "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "pdf.fonttype": 3, "axes.unicode_minus": True})
COL, FULL = 3.32, 6.95
def save(f, n): f.savefig(FIG / f"{n}.pdf", bbox_inches="tight", pad_inches=.02); plt.close(f)
def pct(x, d=1): return f"{x*100:.{d}f}".replace("-", "−")

# ---------- data
names = [P[f"A{39+i}"].value for i in range(25)]
short = [n.split(".")[0] for n in names]
w = np.array([P[f"P{39+i}"].value for i in range(25)])
cls = np.array([P[f"C{39+i}"].value for i in range(25)])
mu = np.array([P[f"E{39+i}"].value for i in range(25)])
centre = np.array([P[f"H{39+i}"].value for i in range(25)])
sig = np.array([P[f"M{39+i}"].value for i in range(25)])
conf = np.array([P[f"F{39+i}"].value for i in range(25)], float)
rc = np.array([P[f"T{39+i}"].value for i in range(25)])
vis = np.array([P[f"D{39+i}"].value != "—" for i in range(25)])
cash = P["P64"].value
CL = ["Equity", "Fixed income", "Real assets", "Private markets"]
CC = {"Equity": BLUE, "Fixed income": GREY, "Real assets": ORANGE, "Private markets": TEAL}

# ---------- 1 allocation against policy ranges and Reference
f, a = plt.subplots(figsize=(COL, 2.0))
rows = [("Public equities", .45, .75, w[cls == "Equity"].sum(), .70), ("Fixed income and credit", .10, .35, w[cls == "Fixed income"].sum(), .30),
        ("Real assets", 0, .15, w[cls == "Real assets"].sum(), 0), ("Private markets", 0, .20, w[cls == "Private markets"].sum(), 0),
        ("Diversifying strategies", 0, .20, 0, 0), ("Cash and short duration", .02, .10, cash, 0)]
for i, (n, lo, hi, x, r) in enumerate(rows):
    y = -i
    a.barh(y, (hi - lo) * 100, left=lo * 100, height=.5, color=PALE, label="Board range" if i == 0 else None)
    a.plot([r * 100] * 2, [y - .3, y + .3], color=MUTED, lw=1.6, label="Reference 70/30" if i == 0 else None, solid_capstyle="butt")
    a.plot(x * 100, y, "o", ms=6, color=ORANGE, mec="w", mew=.8, label="Proposed weight" if i == 0 else None, zorder=5)
    a.text(max(hi, r) * 100 + 1.5, y, f"{x*100:.1f}%", va="center", fontweight="bold")
a.set_yticks([-i for i in range(6)], [r[0] for r in rows]); a.tick_params(axis="y", colors=INK)
a.set_xlim(-1.5, 85); a.set_xlabel("% of net assets"); a.grid(axis="y", visible=False)
a.legend(loc="lower center", bbox_to_anchor=(.35, 1.0), ncol=3, handlelength=1.2, columnspacing=1)
save(f, "allocation")

# ---------- 2 CMA scatter + correlation matrix
f, (a, b) = plt.subplots(1, 2, figsize=(FULL, 2.95), gridspec_kw={"width_ratios": [1.05, 1], "wspace": .24})
mk = {"Equity": "o", "Fixed income": "s", "Real assets": "D", "Private markets": "^"}
for c in CL:
    k = cls == c; a.scatter(sig[k] * 100, mu[k] * 100, s=22, color=CC[c], marker=mk[c], ec="w", lw=.6, label=c, zorder=4)
for i in np.where(conf > 0)[0]:
    a.annotate("", (sig[i] * 100, centre[i] * 100), (sig[i] * 100, mu[i] * 100), arrowprops=dict(arrowstyle="-|>", color=CC[cls[i]], lw=.7, mutation_scale=6, alpha=.5))
off = {"ESGV": (-5, 0, "right"), "XJH": (-5, 1, "right"), "EMXF": (-4, 4, "right"), "DMXF": (-5, 0, "right"), "IONQ": (-4, 4, "right"), "MP": (5, -3, "left"),
       "CEG": (5, -6, "left"), "IAUM": (5, -2, "left"), "HLBAPC": (-5, 0, "right"), "HLBARA": (-5, 0, "right"), "CBU0.L": (5, 0, "left"), "MET": (5, -1, "left"), "LLY": (5, -3, "left"), "CCO.TO": (6, 1, "left")}
for n, (dx, dy, ha) in off.items():
    i = names.index(n); a.annotate(short[i], (sig[i] * 100, mu[i] * 100), (dx, dy), textcoords="offset points", ha=ha, fontsize=6, color=INK)
a.annotate("HLBAPE", (sig[21] * 100, mu[21] * 100), (8.2, 11.9), textcoords="data", ha="right", fontsize=6, color=INK, arrowprops=dict(arrowstyle="-", lw=.45, color=MUTED, shrinkA=0, shrinkB=2)); a.set_xscale("log"); a.set_xticks([2, 5, 10, 20, 50, 100], ["2", "5", "10", "20", "50", "100"]); a.minorticks_off()
a.set_xlabel("Volatility used, % a year (log scale)"); a.set_ylabel("Arithmetic expected return, % a year"); a.set_ylim(3.6, 16.2)
a.legend(loc="upper left", handletextpad=.2, borderpad=0); a.set_title("(a) Expected return and volatility; arrows show the views", loc="left", fontsize=7.2, color=INK)
C = np.array([[RD.cell(308 + i, 3 + j).value for j in range(25)] for i in range(25)], float)
cm = LinearSegmentedColormap.from_list("b", ["#F4F7FB", "#9DB7DE", "#1F4E9E", "#10294F"])
im = b.imshow(C, cmap=cm, vmin=0, vmax=1); b.grid(False)
b.set_xticks(range(25), short, rotation=90, fontsize=5); b.set_yticks(range(25), short, fontsize=5)
for k in (12, 15, 21, 24): b.axhline(k - .5, color="w", lw=1.1); b.axvline(k - .5, color="w", lw=1.1)
for s in b.spines.values(): s.set_visible(False)
cb = f.colorbar(im, ax=b, fraction=.045, pad=.02); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=6)
b.set_title("(b) Correlation used (stressed +25% toward 1)", loc="left", fontsize=7.2, color=INK)
save(f, "cma")
print("negative correlations used:", (C < 0).sum() // 2, "average", (C.sum() - 25) / 600)

# ---------- 3 efficient frontier
f, a = plt.subplots(figsize=(COL, 2.3))
fr = np.array([[P[f"B{r}"].value, P[f"C{r}"].value] for r in range(186, 207)]) * 100
a.axvspan(14, 18, color="#EEF2F8", zorder=0); a.text(16.0, 7.05, "mandate band\n14–18%", ha="center", color=MUTED, fontsize=6.3)
a.plot(fr[:, 0], fr[:, 1], color=BLUE, lw=1.8)
pts = [("Proposed\n(resampled)", 180, ORANGE, "o", (8, -4), "left"), ("Reference 70/30", 181, GREY, "s", (0, -10), "center"),
       ("Single-pass optimum", 182, BLUE, "^", (-3, 6), "right"), ("Maximum Sharpe,\nno band", 183, TEAL, "D", (7, -10), "left")]
for n, r, c, m, o, ha in pts:
    x, y = P[f"B{r}"].value * 100, P[f"D{r}"].value * 100
    a.plot(x, y, m, color=c, ms=6, mec="w", mew=.8, zorder=5); a.annotate(n, (x, y), o, textcoords="offset points", fontsize=6.4, ha=ha, va="center")
a.set_xlim(9, 18.6); a.set_ylim(6.8, 10.8); a.set_xlabel("Volatility, % a year"); a.set_ylabel("Expected return with views, %")
a.annotate("Efficient frontier", (11.95, 8.904), (-4, 6), textcoords="offset points", ha="right", color=BLUE, fontsize=6.6)
save(f, "frontier")

# ---------- 4 capital against risk
f, a = plt.subplots(figsize=(COL, 2.0))
grp = [("Four ESG equity funds", np.arange(25) < 4), ("Nine vision holdings", vis), ("Private equity", np.array(names) == "HLBAPE"),
       ("Other private markets", np.isin(names, ["HLBAPC", "HLBARA"])), ("Other REITs and gold", np.isin(names, ["MAA", "PLD", "IAUM"])), ("Government bonds", cls == "Fixed income")]
assert abs(sum(rc[g].sum() for _, g in grp) - 1) < 1e-9
for i, (n, g) in enumerate(grp):
    y = -i; x, r = w[g].sum() * 100, rc[g].sum() * 100
    a.barh(y + .19, x, .34, color=GREY, label="Capital (% of net assets)" if i == 0 else None); a.barh(y - .19, r, .34, color=BLUE, label="Risk (% of variance)" if i == 0 else None)
    a.text(x + .8, y + .19, f"{x:.1f}", va="center", fontsize=6.4); a.text(r + .8, y - .19, f"{r:.1f}", va="center", fontsize=6.4)
    print("cap/risk", n, round(x, 2), round(r, 2))
a.set_yticks([-i for i in range(6)], [n for n, _ in grp]); a.tick_params(axis="y", colors=INK); a.set_xlim(0, 62); a.grid(axis="y", visible=False)
a.set_xlabel("%"); a.legend(loc="lower right", handlelength=1)
save(f, "riskcontrib")

# ---------- 5 world map
ISO = dict(JP=392, NL=528, DE=276, US=840, CH=756, AU=36, FR=250, GB=826, SE=752, SG=702, IT=380, FI=246, BE=56, ES=724, IL=376, DK=208, CN=156, IE=372, AT=40, NO=578, NZ=554,
           PT=620, LU=442, CL=152, CI=384, GT=320, BR=76, NG=566, TW=158, IN=356, KR=410, SA=682, AE=784, ZA=710, MX=484, PL=616, MY=458, TH=764, KW=414, GR=300, ID=360, QA=634, HU=348,
           PE=604, PH=608, CO=170, TR=792, CZ=203, RO=642, EG=818, HK=344, CA=124)
cw = {}
def add(c, x): cw[c] = cw.get(c, 0) + x
ix = {n: i for i, n in enumerate(names)}; no_c = {"VGZ6 Index": None, "TMIZ6 Index": "JP", "USD Curncy": "US", "MESZ6 Index": None}
other = 0.
for etf, c0, n_ in (("DMXF", 1, 397), ("EMXF", 8, 563)):
    for r in range(5, 5 + n_):
        s, x, c = (HO.cell(r, c0 + j).value for j in range(3)); x = x / 100 * w[ix[etf]]
        c = c or no_c[s]
        if c and c in ISO: add(c, x)
        else: other += x
for n in ("ESGV", "XJH", "MP", "MET", "LLY", "CEG", "IONQ", "MAA", "PLD", "WELL"): add("US", w[ix[n]])
add("CH", w[ix["NVS"]]); add("ES", w[ix["IBE.MC"]]); add("CA", w[ix["CCO.TO"]])
tot = sum(cw.values()) + other; share = {c: x / tot for c, x in cw.items()}
assert abs(share["US"] - FF["G87"].value) < 1e-6 and abs(tot - .7015) < 1e-6
print("countries", sorted(((c, round(x * 100, 2)) for c, x in share.items()), key=lambda t: -t[1])[:16], "n", len(share), "unallocated", other / tot)
topo = json.load(open(HERE / "countries-110m.json")); sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
arcs = [np.cumsum(np.array(q), 0) * [sx, sy] + [tx, ty] for q in topo["arcs"]]
def ring(ids):
    q = np.vstack([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ids]).copy()
    if np.ptp(q[:, 0]) > 300: q[q[:, 0] < 0, 0] += 360                  # rings that cross the date line
    return q
def proj(q):                                                       # Robinson-like equal-ish projection (Natural Earth I polynomial)
    l, p = np.radians(q[:, 0]), np.radians(q[:, 1]); p2 = p * p; p4 = p2 * p2
    return np.c_[l * (.8707 - .131979 * p2 + p4 * (-.013791 + p4 * (.003971 * p2 - .001529 * p4))), p * (1.007226 + p2 * (.015085 + p4 * (-.044475 + .028874 * p2 - .005916 * p4)))]
f, a = plt.subplots(figsize=(FULL, 3.0)); a.set_aspect("equal"); a.axis("off")
cmap = LinearSegmentedColormap.from_list("m", ["#D3E0F1", "#8FB0DD", "#4A78C0", "#1F4E9E", "#10294F"]); nrm = LogNorm(.02, 51)
byid = {v: k for k, v in ISO.items()}
for g in topo["objects"]["countries"]["geometries"]:
    if g["properties"]["name"] in ("Antarctica", "Fiji"): continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    c = byid.get(int(g["id"])) if g.get("id") else None; x = share.get(c, 0) * 100
    for pl in polys:
        a.add_patch(Polygon(proj(ring(pl[0])), closed=True, fc=cmap(nrm(max(x, .02))) if x > 0 else "#ECEEF1", ec="w", lw=.35))
a.set_xlim(-2.75, 2.85); a.set_ylim(-1.0, 1.42)
lab = {"US": (-100, 40, -150, 18, "United States"), "CA": (-106, 58, -160, 50, "Canada"), "CH": (8, 47, -36, 37, "Switzerland"), "ES": (-4, 40, -34, 20, "Spain"), "DE": (10, 51, -22, 73, "Germany"),
       "CN": (104, 35, 92, 60, "China"), "JP": (138, 37, 168, 48, "Japan"), "KR": (128, 36, 168, 33, "South Korea"), "TW": (121, 23.7, 168, 19, "Taiwan"), "IN": (79, 22, 72, -6, "India"),
       "BR": (-52, -10, -20, -20, "Brazil"), "AU": (134, -25, 172, -14, "Australia"), "NL": (5.5, 52.3, -38, 55, "Netherlands")}
for c, (lo, la, lx, ly, n) in lab.items():
    (x0, y0), (x1, y1) = proj(np.array([[lo, la], [lx, ly]], float))
    a.plot([x0, x1], [y0, y1], color=INK, lw=.45); a.plot(x0, y0, "o", ms=1.6, color=INK)
    a.text(x1, y1, f"{n}\n{share[c]*100:.1f}%", ha="center", va="center", fontsize=6.2, linespacing=1.05, bbox=dict(boxstyle="round,pad=.18", fc="w", ec="#B8C0CA", lw=.4))
sm = mpl.cm.ScalarMappable(nrm, cmap); cx = f.add_axes([.14, .16, .15, .02]); cb = f.colorbar(sm, cax=cx, orientation="horizontal"); cb.outline.set_visible(False)
cb.set_ticks([.1, 1, 10, 50]); cb.set_ticklabels(["0.1%", "1%", "10%", "50%"]); cb.ax.minorticks_off(); cb.ax.tick_params(labelsize=6)
save(f, "map")

# ---------- 6 bridge to target + break-even alpha
ref_n, base_n, view_n, tgt = CMA["C128"].value, P["B75"].value, P["B76"].value, P["B77"].value
wc = w @ conf; be = (tgt - base_n) / wc
f, (a, b) = plt.subplots(1, 2, figsize=(COL, 1.95), gridspec_kw={"wspace": .42, "width_ratios": [1.05, 1]})
xs = [ref_n, base_n, view_n]
for i, (x, c) in enumerate(zip(xs, (GREY, TEAL, BLUE))): a.bar(i, x * 100, .6, color=c); a.text(i, x * 100 + .12, f"{x*100:.2f}", ha="center", fontweight="bold", fontsize=6.6)
a.axhline(tgt * 100, color=ORANGE, lw=1.2, ls=(0, (4, 2))); a.text(-.42, tgt * 100 + .12, f"Target {tgt*100:.2f}", color=INK, fontsize=6.4)
a.set_xticks(range(3), ["Reference\n70/30", "Market\nprices", "With\nviews"]); a.set_ylim(0, 9.8); a.set_ylabel("Compound net return, %"); a.grid(axis="x", visible=False); a.set_title("(a)", loc="left", fontsize=7)
al = np.linspace(0, .10, 50); b.plot(al * 100, (base_n + al * wc) * 100, color=BLUE, lw=1.8); b.axhline(tgt * 100, color=ORANGE, lw=1.2, ls=(0, (4, 2)))
b.plot(6, view_n * 100, "o", color=BLUE, ms=5.5, mec="w"); b.annotate(f"used 6.0%\nneeded {be*100:.1f}%", (6, view_n * 100), (3, -19), textcoords="offset points", fontsize=6.3)
b.set_xlabel("View α at full confidence, %"); b.set_ylim(7.4, 9.1); b.set_xlim(0, 10); b.set_title("(b)", loc="left", fontsize=7)
save(f, "bridge")
print("breakeven alpha", be, "headroom bp", (view_n - tgt) * 1e4, "wc", wc)

# ---------- 7 backtest, with the strict variant
T = 174; RB = np.array([[BT.cell(103 + k, 2 + j).value for j in range(32)] for k in range(T)], float); dates = [BT.cell(103 + k, 1).value for k in range(T)]
w1 = np.r_[w, cash, np.zeros(6)]; w4 = w1.copy(); w4[:25][vis] = 0; w4[26] = w[vis & (cls == "Equity")].sum(); w4[28] = w[vis & (cls == "Real assets")].sum()
w4[[21, 22, 23]] = 0; w4[29:32] = w[[21, 22, 23]]; wr = np.zeros(32); wr[26], wr[27] = .7, .3
S = {"Proposed portfolio": (RB @ w1, BLUE), "Strict variant": (RB @ w4, TEAL), "Reference 70/30": (RB @ wr, GREY)}; rf = RB[:, 25]
def stats(r, ref):
    W = np.cumprod(1 + r); A = W[-1] ** (12 / T) - 1; F = np.prod(1 + rf) ** (12 / T) - 1; v = r.std(ddof=1) * 12 ** .5; dn = (np.minimum(r - rf, 0) ** 2).mean() ** .5 * 12 ** .5
    te = (r - ref).std(ddof=1) * 12 ** .5
    return dict(ann=A, vol=v, sharpe=(A - F) / v, sortino=(A - F) / dn, mdd=(W / np.maximum.accumulate(np.r_[1, W])[1:] - 1).min(), te=te, ir=(r - ref).mean() * 12 / te if te > 0 else np.nan)
ref_r = RB @ wr; s1, s4 = stats(S["Proposed portfolio"][0], ref_r), stats(S["Strict variant"][0], ref_r)
for k, cell in (("ann", "B14"), ("vol", "B15"), ("sharpe", "B16"), ("sortino", "B17"), ("mdd", "B18"), ("te", "B21"), ("ir", "B22")): assert abs(s1[k] - BT[cell].value) < 1e-9, k
print("strict variant", {k: round(v, 4) for k, v in s4.items()})
f, (a, b) = plt.subplots(2, 1, figsize=(FULL, 2.75), sharex=True, gridspec_kw={"height_ratios": [2, 1], "hspace": .12})
for n, (r, c) in S.items():
    W = np.cumprod(1 + r); D = W / np.maximum.accumulate(np.r_[1, W])[1:] - 1
    a.plot(dates, W, color=c, lw=1.7, label=n); b.plot(dates, D * 100, color=c, lw=1.2)
    a.annotate(f"{n.split()[0]} {W[-1]:.2f}", (dates[-1], W[-1]), (5, {"Proposed portfolio": 0, "Strict variant": 4, "Reference 70/30": -4}[n]), textcoords="offset points", fontsize=6.5, va="center")
a.set_yscale("log"); a.set_yticks([1, 2, 3, 4, 5], ["1", "2", "3", "4", "5"]); a.minorticks_off(); a.set_ylabel("Value of US$1 (log)"); b.set_ylabel("Drawdown, %"); b.axhline(0, color="#B8C0CA", lw=.6)
a.legend(loc="upper left", ncol=3); f.align_ylabels()
save(f, "backtest")

# ---------- 8 attribution waterfall
f, a = plt.subplots(figsize=(COL, 2.0))
it = [("Fewer bonds", AT["H19"].value), ("Private markets", AT["H21"].value), ("Real assets", AT["H20"].value), ("Less listed equity", AT["H18"].value), ("Cash", AT["H22"].value),
      ("Equity selection", AT["I18"].value), ("Bond selection", AT["I19"].value), ("Interaction", AT["J23"].value)]
assert abs(sum(x for _, x in it) - AT["K23"].value) < 1e-9
cum = 0
for i, (n, x) in enumerate(it):
    a.barh(-i, x * 100, .6, left=cum * 100, color=BLUE if x > 0 else ORANGE); e = max(cum, cum + x) * 100
    a.text(e + .04, -i, f"{x*100:+.2f}".replace("-", "−"), va="center", fontsize=6.4); cum += x
    if i < 7: a.plot([cum * 100] * 2, [-i - .3, -i - .7], color=MUTED, lw=.5)
a.barh(-8, cum * 100, .6, color=INK); a.text(cum * 100 + .04, -8, f"+{cum*100:.2f}", va="center", fontweight="bold", fontsize=6.6)
a.set_yticks([-i for i in range(9)], [n for n, _ in it] + ["Excess return"]); a.tick_params(axis="y", colors=INK); a.grid(axis="y", visible=False); a.set_xlim(0, 2.95); a.set_xlabel("Percentage points a year")
save(f, "attribution")

# ---------- 9 expected shortfall
f, (a, b) = plt.subplots(1, 2, figsize=(COL, 1.9), gridspec_kw={"wspace": .38})
e = [("Historical\n(smoothed)", VE["C18"].value, GREY), ("Monte Carlo\nlog-normal", VE["B35"].value, GREY), ("Normal", VE["B34"].value, TEAL), ("Fat-tailed\n(adopted)", VE["B33"].value, BLUE)]
for i, (n, x, c) in enumerate(e): a.barh(-i, x * 100, .58, color=c); a.text(x * 100 - .8, -i, f"{x*100:.1f}", va="center", ha="right", color="w", fontweight="bold", fontsize=6.6)
a.axvline(30, color=ORANGE, lw=1.3, ls=(0, (4, 2))); a.text(29.4, .52, "limit 30", ha="right", fontsize=6.3); a.set_ylim(-3.5, .85)
a.set_yticks([-i for i in range(4)], [x[0] for x in e], fontsize=6.3); a.tick_params(axis="y", colors=INK); a.grid(axis="y", visible=False); a.set_xlabel("One-year 95% ES, %"); a.set_title("(a)", loc="left", fontsize=7)
z, fat, m, vol, vmax = VE["D10"].value, VE["B20"].value, VE["B30"].value, VE["B29"].value, VE["B36"].value
ES = lambda s: z * s * fat - m
assert abs(ES(vol) - VE["B33"].value) < 1e-9 and abs(ES(vmax) - .30) < 1e-9
s_ = np.linspace(.135, .185, 40); b.axvspan(14, 18, color="#EEF2F8", zorder=0); b.plot(s_ * 100, ES(s_) * 100, color=BLUE, lw=1.8); b.axhline(30, color=ORANGE, lw=1.3, ls=(0, (4, 2)))
b.plot(vol * 100, ES(vol) * 100, "o", ms=5.5, color=BLUE, mec="w", zorder=5); b.annotate("proposed\n15.7%", (vol * 100, ES(vol) * 100), (4, -13), textcoords="offset points", fontsize=6.3)
b.plot(18, ES(.18) * 100, "o", ms=4.5, color=BLUE, mfc="w", zorder=5); b.annotate(f"{ES(.18)*100:.1f}", (18, ES(.18) * 100), (-4, 3), textcoords="offset points", fontsize=6.3, ha="right")
b.set_xlabel("Portfolio volatility, %"); b.set_ylabel("ES, %"); b.set_title("(b)", loc="left", fontsize=7); b.set_xlim(13.5, 18.5)
save(f, "es"); print("ES at 18%", ES(.18), "at 14%", ES(.14), "vmax", vmax)

# ---------- 10 stress tests
f, a = plt.subplots(figsize=(COL, 2.0))
lb = ["Lehman month\nSep–Oct 2008", "Peak to trough\n2007–09", "Inflation shock\n2022", "Commodity\ncollapse"]
for j, (row, n, c) in enumerate(((59, "Before hedges", "#9DB7DE"), (61, "After hedges", BLUE), (63, "Reference 70/30", GREY))):
    for i, col in enumerate("BCDE"):
        x = ST[f"{col}{row}"].value
        if not isinstance(x, (int, float)): a.text(i + .27, 1, "n/a", ha="center", fontsize=6, color=MUTED); continue
        a.bar(i + (j - 1) * .27, -x * 100, .25, color=c, label=n if i == 0 else None); a.text(i + (j - 1) * .27, -x * 100 + .7, f"{-x*100:.1f}", ha="center", fontsize=6)
a.axhline(30, color=ORANGE, lw=1.1, ls=(0, (4, 2))); a.text(3.45, 30.7, "one-year ES limit", ha="right", fontsize=6.2)
a.set_xticks(range(4), lb); a.tick_params(axis="x", colors=INK, labelsize=6.3); a.set_ylabel("Loss, % of net assets"); a.set_ylim(0, 51); a.grid(axis="x", visible=False); a.legend(loc="upper right", handlelength=1, labelspacing=.25)
save(f, "stress")

# ---------- 11 payoff of the put spreads at expiry
f, a = plt.subplots(figsize=(COL, 2.0)); x = np.linspace(-.5, .15, 400)
S0, M0, C0 = DV["B11"].value, DV["B12"].value, DV["B24"].value
eqp = lambda r, s, k1, k2, n: (np.maximum(k1 - s * (1 + r), 0) - np.maximum(k2 - s * (1 + r), 0)) * n
eq_ = (eqp(x, S0, DV["M49"].value, DV["M50"].value, 95000) + eqp(x, M0, DV["M51"].value, DV["M52"].value, 2305600)) / 1e6 - (DV["K49"].value + DV["K50"].value + DV["K51"].value + DV["K52"].value) / 1e6
cu_ = eqp(x, C0, DV["M53"].value, DV["M54"].value, 4330 * 25000) / 1e6 - (DV["K53"].value + DV["K54"].value) / 1e6
a.axhline(0, color="#B8C0CA", lw=.7); a.plot(x * 100, eq_, color=BLUE, lw=1.8); a.plot(x * 100, cu_, color=ORANGE, lw=1.8)
a.text(-49, eq_[0] + 12, "S&P 500 + S&P 400 put spreads", fontsize=6.5); a.text(-49, cu_[0] + 12, "Copper put spread", fontsize=6.5)
a.set_xlabel("Change in the underlying at expiry, %"); a.set_ylabel("Profit after premium, US$m"); a.set_ylim(-75, 345); a.set_xlim(-50, 15)
save(f, "payoff"); print("max payoff net eq, cu", eq_.max(), cu_.max(), "min", eq_.min(), cu_.min())

# ---------- 12 liquidity ladder
f, a = plt.subplots(figsize=(COL, 1.95)); V = [[LL[f"{c}41"].value for c in "HIJ"], [LL[f"{c}41"].value for c in "KLM"]]
for j, (v, n, c) in enumerate(zip(V, ("Normal volumes", "Stressed volumes"), (BLUE, TEAL))):
    for i, y in enumerate(v): a.bar(i + (j - .5) * .36, y * 100, .33, color=c, label=n if i == 0 else None); a.text(i + (j - .5) * .36, y * 100 + 1.5, f"{y*100:.1f}", ha="center", fontsize=6.4)
y = LL["M43"].value; a.bar(3, y * 100, .33, color=GREY); a.text(3, y * 100 + 1.5, f"{y*100:.1f}", ha="center", fontsize=6.4)
a.axhline(50, color=ORANGE, lw=1.2, ls=(0, (4, 2))); a.text(3.45, 51.5, "mandate floor", ha="right", fontsize=6.2)
a.set_xticks([0, 1, 2, 3], ["1 day", "1 week", "1 month", "1 month, funds sold\non exchange only"]); a.tick_params(axis="x", colors=INK, labelsize=6.3); a.set_ylabel("Sellable, % of net assets"); a.set_ylim(0, 108); a.grid(axis="x", visible=False); a.legend(loc="upper left", ncol=2, handlelength=1)
save(f, "liquidity")

# ---------- 13 carbon
f, a = plt.subplots(figsize=(COL, 2.0)); q = sorted(((IE[f"A{r}"].value.split(".")[0], IE[f"C{r}"].value, IE[f"D{r}"].value) for r in range(57, 72)), key=lambda t: -t[2])
tw = IE["B72"].value
for i, (n, c, d) in enumerate(q): a.barh(-i, d / tw, .62, color=TEAL if n in ("CEG", "CCO", "IBE", "MP") else BLUE); a.text(d / tw + .3, -i, f"{d/tw:.1f}", va="center", fontsize=6)
a.set_yticks([-i for i in range(15)], [t[0] for t in q], fontsize=6.2); a.tick_params(axis="y", colors=INK); a.grid(axis="y", visible=False); a.set_xlabel("Contribution to portfolio WACI, t CO$_2$e per US\\$m of sales"); a.set_xlim(0, 22)
a.barh([-20], [0], color=BLUE, label="ESG funds and other companies"); a.barh([-20], [0], color=TEAL, label="Climate-solution holdings"); a.set_ylim(-14.6, .6); a.legend(loc="lower right", handlelength=1)
cs = sum(d for n, c, d in q if n in ("CEG", "CCO", "IBE", "MP")) / tw; print("WACI", sum(d for *_, d in q) / tw, "climate solutions share", cs)
save(f, "carbon")

# ---------- 14 ten-year value
f, a = plt.subplots(figsize=(COL, 2.0)); yr = np.arange(11)
L = [("With views", view_n, BLUE, "-", 4), ("Target", tgt, ORANGE, (0, (4, 2)), -5), ("Good case", CMA["D141"].value, TEAL, "-", -3), ("Market prices", base_n, INK, "-", -4), ("Reference 70/30", ref_n, GREY, "-", 2), ("Bad case", CMA["B141"].value, TEAL, (0, (1, 1)), -4)]
for n, r, c, ls, dy in L:
    v = 20 * (1 + r) ** yr; a.plot(yr, v, color=c, ls=ls, lw=1.5); print("10y", n, round(v[-1], 2))
order = sorted(L, key=lambda t: -t[1]); ypos = [46.6, 44.9, 43.1, 41.3, 38.6, 36.6]
for (n, r, c, ls, dy), yp in zip(order, ypos):
    e_ = 20 * (1 + r) ** 10; a.plot([10.05, 10.45], [e_, yp], color=c, lw=.6, clip_on=False); a.text(10.55, yp, f"{n}  {e_:.1f}", fontsize=6.3, va="center", clip_on=False)
a.set_xlim(0, 10); a.set_ylim(18, 48); a.set_xlabel("Years"); a.set_ylabel("Fund value, US$bn")
save(f, "tenyear")

# ---------- expected net cost of the option hedges under the model's own assumptions
def exp_put(S, K, T, g, v): F_ = S * np.exp(g * T); d1 = (np.log(F_ / K) + v * v / 2 * T) / (v * T ** .5); return K * norm.cdf(-(d1 - v * T ** .5)) - F_ * norm.cdf(-d1)
R = P["B7"].value; tot_ = 0
for n, S_, a1, a2, T_, m_, q_, v_, k_, pr in (("SPX", S0, "M49", "M50", DV["B8"].value, mu[0], DV["B13"].value, sig[0], 95000, DV["K49"].value + DV["K50"].value), ("MDY", M0, "M51", "M52", DV["B9"].value, mu[1], DV["B14"].value, sig[1], 2305600, DV["K51"].value + DV["K52"].value),
                                         ("copper", C0, "M53", "M54", DV["B29"].value, 0, 0, DV["B25"].value, 4330 * 25000, DV["K53"].value + DV["K54"].value)):
    g = np.log(1 + m_) - q_ if m_ else 0; pay = (exp_put(S_, DV[a1].value, T_, g, v_) - exp_put(S_, DV[a2].value, T_, g, v_)) * k_ * np.exp(-R * T_); c = (pr - pay) / T_ / 1e6; tot_ += c; print("option", n, "premium", pr / 1e6, "expected PV payoff", pay / 1e6, "net cost a year", c)
print("expected net cost, bp of NAV", tot_ / 20000 * 1e4)

# ---------- table: model portfolio
TH = {"MP": "S", "MET": "D", "LLY": "D", "NVS": "D", "IBE.MC": "S", "CEG": "S", "CCO.TO": "S", "IONQ": "S", "WELL": "D"}
full = ["Vanguard ESG US Stock ETF", "iShares ESG Select Screened S\\&P Mid-Cap ETF", "iShares ESG Advanced MSCI EM ETF", "iShares ESG Advanced MSCI EAFE ETF", "MP Materials", "MetLife", "Eli Lilly", "Novartis (ADR)", "Iberdrola", "Constellation Energy", "Cameco", "IonQ",
        "Mid-America Apartment", "Prologis", "Welltower", "GS Access UK Gilts 1--10y", "iShares US Treasury 1--3y", "iShares US Treasury 7--10y", "UBS US TIPS 1--10y", "Deka Germany 5--10y", "iShares Japan Govt 3--7y",
        "Hamilton Lane private equity programme", "Hamilton Lane private credit programme", "Hamilton Lane real assets programme", "iShares Gold Trust Micro"]
out = []; last = None
for i in range(25):
    if cls[i] != last and not (cls[i] == "Real assets" and last == "Private markets"):
        last = cls[i]; g = cls == last; out.append(f"\\addlinespace[2pt]\\multicolumn{{9}}{{@{{}}l}}{{\\textbf{{{last}}} \\,({w[g].sum()*100:.1f}\\%)}}\\\\")
    if i == 24: out.append("\\addlinespace[2pt]")
    isin = P[f"D{150+i}"].value; isin = isin if isin and isin.isalnum() and len(isin) == 12 else "--"
    nm = full[i] + (f"\\textsuperscript{{{TH[names[i]]}}}" if names[i] in TH else "") + ("\\,\\textsuperscript{*}" if i == 24 else "")
    out.append(f"{nm} & {short[i]} & {isin} & {w[i]*100:.2f} & {w[i]*20000:,.0f} & {mu[i]*100:.1f} & {centre[i]*100:.1f} & {sig[i]*100+1e-9:.1f} & {rc[i]*100:.1f}\\\\")
out.append(f"\\addlinespace[2pt]\\textbf{{Cash (T-bills)}} & -- & -- & {cash*100:.2f} & {cash*20000:,.0f} & 4.1 & 4.1 & 0.0 & 0.0\\\\")
(TAB / "holdings.tex").write_text("\n".join(out), encoding="utf8")
