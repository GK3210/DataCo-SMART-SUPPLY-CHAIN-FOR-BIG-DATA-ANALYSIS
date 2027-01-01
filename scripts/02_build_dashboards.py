"""Renders Power BI-style dashboard pages (PNG) from the cleaned DataCo data."""
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data" / "cleaned") + "/"
OUT = str(ROOT / "images" / "dashboards") + "/"
df = pd.read_csv(DATA + "DataCo_cleaned.csv.gz", parse_dates=["order_date"])
lg = pd.read_csv(DATA + "access_logs_cleaned.csv.gz")

# Power BI default-style palette
TEAL, NAVY, RED, YEL, GREY, SKY, PURP = "#01B8AA", "#374649", "#FD625E", "#F2C80F", "#5F6B6D", "#8AD4EB", "#A66999"
BG, CARD = "#EAEAEA", "#FFFFFF"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CCCCCC", "axes.titlesize": 10.5,
                     "axes.titleweight": "bold", "axes.titlecolor": NAVY, "xtick.color": GREY, "ytick.color": GREY,
                     "axes.labelcolor": GREY, "xtick.labelsize": 8, "ytick.labelsize": 8})

def money(v, pos=None):
    sg = "-" if v < 0 else ""; a = abs(v)
    if a >= 1e6: return f"{sg}${a/1e6:.1f}M"
    if a >= 1e4: return f"{sg}${a/1e3:.0f}K"
    if a >= 1e3: return f"{sg}${a/1e3:.1f}K"
    return f"{sg}${a:.0f}"

def page(title, subtitle, filters):
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    hdr = fig.add_axes([0, 0.925, 1, 0.075]); hdr.set_facecolor(NAVY); hdr.set_xticks([]); hdr.set_yticks([])
    for s in hdr.spines.values(): s.set_visible(False)
    hdr.text(0.015, 0.58, title, color="white", fontsize=19, fontweight="bold", va="center", transform=hdr.transAxes)
    hdr.text(0.015, 0.14, subtitle, color="#C8D0D2", fontsize=9, va="center", transform=hdr.transAxes)
    x = 0.985
    for f in reversed(filters):                      # slicer-style chips
        w = 0.012 + 0.0068 * len(f)
        hdr.add_patch(FancyBboxPatch((x - w, 0.22), w, 0.56, boxstyle="round,pad=0.002,rounding_size=0.01",
                      transform=hdr.transAxes, fc="#4E5D60", ec="#8A979A", lw=0.8))
        hdr.text(x - w / 2, 0.5, f, color="white", fontsize=8.5, ha="center", va="center", transform=hdr.transAxes)
        x -= w + 0.008
    return fig

def card(fig, x, y, w, h, label, value, color=TEAL, sub=None):
    ax = fig.add_axes([x, y, w, h]); ax.set_facecolor(CARD); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color("#D8D8D8")
    ax.add_patch(plt.Rectangle((0, 0), 0.018, 1, color=color, transform=ax.transAxes))
    ax.text(0.5, 0.64, value, ha="center", va="center", fontsize=21, fontweight="bold", color=NAVY, transform=ax.transAxes)
    ax.text(0.5, 0.22, label, ha="center", va="center", fontsize=9, color=GREY, transform=ax.transAxes)
    if sub: ax.text(0.97, 0.88, sub, ha="right", va="center", fontsize=7.5, color=GREY, transform=ax.transAxes)

def panel(fig, x, y, w, h, title):
    ax = fig.add_axes([x, y, w, h]); ax.set_facecolor(CARD)
    ax.set_title(title, loc="left", pad=8)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.grid(axis="x" if False else "y", color="#EEEEEE", lw=0.8); ax.set_axisbelow(True)
    return ax

def bg_panel(fig, x, y, w, h):
    """white backing card behind a panel so titles/labels sit on white"""
    b = fig.add_axes([x - 0.012, y - 0.045, w + 0.022, h + 0.095]); b.set_facecolor(CARD)
    b.set_xticks([]); b.set_yticks([])
    for s in b.spines.values(): s.set_color("#D8D8D8")
    b.set_zorder(0)

def P(fig, x, y, w, h, title):
    bg_panel(fig, x, y, w, h); ax = panel(fig, x, y, w, h, title); ax.set_zorder(2); return ax

def label_bars(ax, bars, fmt, horizontal=False, pad=0.01):
    for b in bars:
        if horizontal:
            ax.text(b.get_width(), b.get_y() + b.get_height() / 2, " " + fmt(b.get_width()), va="center", fontsize=7.5, color=NAVY)
        else:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), fmt(b.get_height()), ha="center", va="bottom", fontsize=7.5, color=NAVY)

# ---------- shared numbers ----------
sales, profit = df.sales_amount.sum(), df.profit_per_order.sum()
orders = df.order_id.nunique()
late_pct = df.is_late.mean() * 100
FOOT = "Data: DataCo Smart Supply Chain (180,519 order items, Jan 2015 - Jan 2018). Dashboard layout rendered in Python to mirror the Power BI report design."

def footer(fig):
    fig.text(0.012, 0.012, FOOT, fontsize=7.5, color=GREY)

CARD_Y, CARD_H = 0.80, 0.095
# =====================================================
# PAGE 1 - Executive summary
# =====================================================
fig = page("Executive Summary", "DataCo Smart Supply Chain  |  Sales, profit and service KPIs", ["Year: All", "Market: All", "Segment: All"])
cw = 0.15
for i, (lab, val, col) in enumerate([("Total Sales", money(sales), TEAL), ("Total Profit", money(profit), NAVY),
        ("Profit Margin", f"{profit/sales*100:.1f}%", YEL), ("Orders", f"{orders:,}", SKY),
        ("Late Delivery %", f"{late_pct:.1f}%", RED), ("Fraud / Cancelled %", f"{df.is_fraud_or_cancelled.mean()*100:.1f}%", PURP)]):
    card(fig, 0.012 + i * (cw + 0.0155), CARD_Y, cw, CARD_H, lab, val, col)

m = df.groupby("order_year_month").agg(s=("sales_amount", "sum"), p=("profit_per_order", "sum")).reset_index()
ax = P(fig, 0.03, 0.43, 0.57, 0.28, "Monthly Sales and Profit")
ax.plot(range(len(m)), m.s, color=TEAL, lw=2.2, label="Sales"); ax.plot(range(len(m)), m.p, color=NAVY, lw=2.2, label="Profit")
ax.yaxis.set_major_formatter(FuncFormatter(money)); ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m.order_year_month[::3], rotation=45, ha="right")
ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
brk = list(m.order_year_month).index("2017-10")
ax.axvspan(brk - 0.5, len(m) - 0.5, color=YEL, alpha=0.18)
ax.text(brk, m.s.max() * 0.62, "Oct 2017 onward:\ndata shifts to 1 item\nper order (see report)", fontsize=7.5, color=NAVY, va="top")

mk = df.groupby("market").sales_amount.sum().sort_values()
ax = P(fig, 0.665, 0.43, 0.315, 0.28, "Sales by Market"); b = ax.barh(mk.index, mk.values, color=TEAL)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.set_xlim(0, mk.max() * 1.2); ax.grid(axis="y", visible=False)

dp = df.groupby("department_name").sales_amount.sum().sort_values().tail(8)
ax = P(fig, 0.12, 0.07, 0.40, 0.25, "Sales by Department (top 8)"); b = ax.barh(dp.index, dp.values, color=NAVY)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.set_xlim(0, dp.max() * 1.18); ax.grid(axis="y", visible=False)

pt = df.groupby("type").sales_amount.sum().sort_values(ascending=False)
ax = P(fig, 0.665, 0.07, 0.315, 0.25, "Sales by Payment Type")
ax.pie(pt.values, labels=pt.index, autopct="%1.0f%%", startangle=90, colors=[TEAL, NAVY, YEL, RED],
       wedgeprops=dict(width=0.42, edgecolor="white"), textprops=dict(fontsize=8), pctdistance=0.78)
ax.grid(False); ax.set_aspect("equal")
footer(fig); fig.savefig(OUT + "page1_executive_summary.png", dpi=130, facecolor=BG); plt.close(fig)

# =====================================================
# PAGE 2 - Delivery performance
# =====================================================
fig = page("Delivery Performance", "Late-delivery rate, scheduled vs actual shipping days", ["Year: All", "Market: All", "Shipping Mode: All"])
for i, (lab, val, col) in enumerate([("Late Delivery %", f"{late_pct:.1f}%", RED),
        ("Avg Scheduled Days", f"{df.days_shipping_scheduled.mean():.2f}", NAVY), ("Avg Actual Days", f"{df.days_shipping_real.mean():.2f}", TEAL),
        ("Avg Delay (days)", f"{df.shipping_delay_days.mean():+.2f}", YEL), ("Items Late", f"{df.is_late.sum():,}", PURP)]):
    card(fig, 0.012 + i * 0.1975, CARD_Y, 0.185, CARD_H, lab, val, col)

sm = df.groupby("shipping_mode").agg(late=("is_late", "mean"), sch=("days_shipping_scheduled", "mean"), real=("days_shipping_real", "mean"))
sm = sm.sort_values("late", ascending=False)
ax = P(fig, 0.03, 0.43, 0.30, 0.28, "Late Delivery % by Shipping Mode")
b = ax.bar(sm.index, sm.late * 100, color=[RED, RED, YEL, TEAL]); label_bars(ax, b, lambda v: f"{v:.1f}%")
ax.set_ylim(0, 110); ax.tick_params(axis="x", labelsize=7.5)

x = np.arange(len(sm)); ax = P(fig, 0.385, 0.43, 0.27, 0.28, "Scheduled vs Actual Days")
ax.bar(x - 0.2, sm.sch, 0.4, color=NAVY, label="Scheduled"); ax.bar(x + 0.2, sm.real, 0.4, color=TEAL, label="Actual")
ax.set_xticks(x); ax.set_xticklabels(sm.index, fontsize=7.5); ax.legend(frameon=False, fontsize=8)

lm = df.groupby("order_year_month").is_late.mean().mul(100)
ax = P(fig, 0.715, 0.43, 0.265, 0.28, "Monthly Late %"); ax.plot(range(len(lm)), lm.values, color=RED, lw=2)
ax.set_ylim(40, 70); ax.set_xticks(range(0, len(lm), 6)); ax.set_xticklabels(lm.index[::6], rotation=45, ha="right", fontsize=7.5)
ax.axhline(late_pct, color=GREY, ls="--", lw=1); ax.text(len(lm) - 1, late_pct + 0.7, f"avg {late_pct:.1f}%", ha="right", fontsize=7.5, color=GREY)

pv = df.pivot_table(index="market", columns="shipping_mode", values="is_late", aggfunc="mean") * 100
pv = pv[["Standard Class", "Second Class", "First Class", "Same Day"]]
ax = P(fig, 0.06, 0.07, 0.43, 0.25, "Late % - Market x Shipping Mode"); ax.grid(False)
im = ax.imshow(pv.values, cmap="Reds", vmin=30, vmax=100, aspect="auto")
ax.set_xticks(range(4)); ax.set_xticklabels(pv.columns, fontsize=8); ax.set_yticks(range(len(pv))); ax.set_yticklabels(pv.index, fontsize=8)
for i in range(pv.shape[0]):
    for j in range(pv.shape[1]):
        ax.text(j, i, f"{pv.values[i, j]:.0f}%", ha="center", va="center", fontsize=8.5, color="white" if pv.values[i, j] > 70 else NAVY)
for s in ax.spines.values(): s.set_visible(False)

rg = df.groupby("order_region").agg(late=("is_late", "mean"), n=("is_late", "size")).query("n>2000").sort_values("late").tail(8)
ax = P(fig, 0.595, 0.07, 0.385, 0.25, "Late % by Region (regions with 2,000+ items)")
b = ax.barh(rg.index, rg.late * 100, color=RED); label_bars(ax, b, lambda v: f"{v:.1f}%", True); ax.set_xlim(0, 70); ax.grid(axis="y", visible=False)
footer(fig); fig.savefig(OUT + "page2_delivery_performance.png", dpi=130, facecolor=BG); plt.close(fig)

# =====================================================
# PAGE 3 - Profitability
# =====================================================
fig = page("Profitability & Discounts", "Where profit is made and lost", ["Year: All", "Department: All", "Market: All"])
loss = df.loc[df.profit_per_order < 0, "profit_per_order"].sum()
for i, (lab, val, col) in enumerate([("Total Profit", money(profit), TEAL), ("Profit Margin", f"{profit/sales*100:.1f}%", NAVY),
        ("Loss-making Items %", f"{df.is_loss_making.mean()*100:.1f}%", RED), ("Total Losses", money(loss), PURP),
        ("Avg Discount Rate", f"{df.order_item_discount_rate.mean()*100:.1f}%", YEL)]):
    card(fig, 0.012 + i * 0.1975, CARD_Y, 0.185, CARD_H, lab, val, col)

cp = df.groupby("category_name").profit_per_order.sum().sort_values().tail(10)
ax = P(fig, 0.15, 0.43, 0.26, 0.28, "Top 10 Categories by Profit"); b = ax.barh(cp.index, cp.values, color=TEAL)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.set_xlim(0, cp.max() * 1.2); ax.grid(axis="y", visible=False)

pp = df.groupby("product_name").profit_per_order.sum().sort_values()
ax = P(fig, 0.565, 0.43, 0.415, 0.28, "Top 5 and Bottom 5 Products by Profit")
sel = pd.concat([pp.head(5), pp.tail(5)]); b = ax.barh([n[:34] for n in sel.index], sel.values, color=[RED] * 5 + [TEAL] * 5)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.grid(axis="y", visible=False); ax.set_xlim(sel.min() * 1.35, sel.max() * 1.2)
ax.axvline(0, color=GREY, lw=0.8)

df["band"] = pd.cut(df.order_item_discount_rate, [-0.01, 0, 0.05, 0.10, 0.15, 0.25], labels=["0%", "1-5%", "6-10%", "11-15%", "16-25%"])
db = df.groupby("band", observed=True).profit_margin_pct.mean()
ax = P(fig, 0.06, 0.07, 0.28, 0.25, "Avg Margin % by Discount Band"); b = ax.bar(db.index, db.values, color=[TEAL, TEAL, YEL, YEL, RED])
label_bars(ax, b, lambda v: f"{v:.1f}%"); ax.set_ylim(0, 16)

dd = df.groupby("department_name").agg(p=("profit_per_order", "sum"), s=("sales_amount", "sum")).sort_values("p").tail(7)
ax = P(fig, 0.43, 0.07, 0.25, 0.25, "Profit by Department"); b = ax.barh(dd.index, dd.p, color=NAVY)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.set_xlim(0, dd.p.max() * 1.25); ax.grid(axis="y", visible=False)

sm2 = df.groupby("shipping_mode").profit_margin_pct.mean().sort_values(ascending=False)
ax = P(fig, 0.745, 0.07, 0.235, 0.25, "Avg Margin % by Shipping Mode"); b = ax.bar(sm2.index, sm2.values, color=SKY)
label_bars(ax, b, lambda v: f"{v:.1f}%"); ax.set_ylim(0, 14); ax.tick_params(axis="x", labelsize=7)
footer(fig); fig.savefig(OUT + "page3_profitability.png", dpi=130, facecolor=BG); plt.close(fig)

# =====================================================
# PAGE 4 - Customers & markets
# =====================================================
fig = page("Customers & Markets", "Customer value, segments and geography", ["Year: All", "Market: All", "Segment: All"])
cust = df.groupby("customer_id").agg(last=("order_date", "max"), f=("order_id", "nunique"), mval=("sales_amount", "sum"))
cs = cust.mval.sort_values(ascending=False); top20 = cs.head(int(len(cs) * .2)).sum() / cs.sum() * 100
for i, (lab, val, col) in enumerate([("Customers", f"{len(cust):,}", TEAL), ("Avg Sales / Customer", money(cust.mval.mean()), NAVY),
        ("Top 20% Share of Sales", f"{top20:.0f}%", YEL), ("Repeat Customers", f"{(cust.f > 1).mean()*100:.0f}%", SKY),
        ("Avg Orders / Customer", f"{cust.f.mean():.1f}", PURP)]):
    card(fig, 0.012 + i * 0.1975, CARD_Y, 0.185, CARD_H, lab, val, col)

ref = df.order_date.max() + pd.Timedelta(days=1); cust["rec"] = (ref - cust["last"]).dt.days
q75 = cust.mval.quantile(.75)
def seg(r):
    if r.rec <= 180 and r.f >= 4 and r.mval >= q75: return "Champion"
    if r.rec <= 180 and r.f >= 4: return "Loyal"
    if r.rec <= 180: return "Promising"
    if r.f >= 4: return "At risk"
    return "Dormant"
cust["seg"] = cust.apply(seg, axis=1)
sg = cust.groupby("seg").agg(n=("mval", "size"), s=("mval", "sum")).reindex(["Champion", "Loyal", "Promising", "At risk", "Dormant"])
ax = P(fig, 0.05, 0.43, 0.26, 0.28, "Customers by RFM Segment"); b = ax.bar(sg.index, sg.n, color=[TEAL, NAVY, SKY, YEL, RED])
label_bars(ax, b, lambda v: f"{v:,.0f}"); ax.tick_params(axis="x", labelsize=7.5)

cg = df.groupby("customer_segment").sales_amount.sum()
ax = P(fig, 0.395, 0.43, 0.25, 0.28, "Sales by Customer Segment")
ax.pie(cg.values, labels=cg.index, autopct="%1.0f%%", startangle=90, colors=[TEAL, NAVY, YEL], wedgeprops=dict(width=0.42, edgecolor="white"), textprops=dict(fontsize=8), pctdistance=0.78)
ax.grid(False); ax.set_aspect("equal")

mk = df.groupby("market").agg(s=("sales_amount", "sum"), p=("profit_per_order", "sum")).sort_values("s", ascending=False)
ax = P(fig, 0.725, 0.43, 0.255, 0.28, "Sales and Profit by Market"); x = np.arange(len(mk))
ax.bar(x - 0.2, mk.s, 0.4, color=TEAL, label="Sales"); ax.bar(x + 0.2, mk.p, 0.4, color=NAVY, label="Profit")
ax.set_xticks(x); ax.set_xticklabels(mk.index, fontsize=7.5); ax.yaxis.set_major_formatter(FuncFormatter(money)); ax.legend(frameon=False, fontsize=8)

co = df.groupby("order_country").sales_amount.sum().sort_values().tail(10)
ax = P(fig, 0.11, 0.07, 0.38, 0.25, "Top 10 Destination Countries by Sales"); b = ax.barh(co.index, co.values, color=TEAL)
label_bars(ax, b, money, True); ax.xaxis.set_major_formatter(FuncFormatter(money)); ax.set_xlim(0, co.max() * 1.2); ax.grid(axis="y", visible=False)

tc = df.groupby("customer_id").agg(n=("customer_name", "first"), s=("sales_amount", "sum")).sort_values("s", ascending=False).head(8)
ax = P(fig, 0.60, 0.07, 0.38, 0.25, "Top 8 Customers by Sales"); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
for s_ in ax.spines.values(): s_.set_visible(False)
ax.text(0.02, 0.93, "Customer", fontsize=8.5, fontweight="bold", color=NAVY, transform=ax.transAxes); ax.text(0.98, 0.93, "Sales", fontsize=8.5, fontweight="bold", color=NAVY, ha="right", transform=ax.transAxes)
for i, (cid, r) in enumerate(tc.iterrows()):
    y = 0.82 - i * 0.105
    if i % 2 == 0: ax.add_patch(plt.Rectangle((0, y - 0.045), 1, 0.095, color="#F5F5F5", transform=ax.transAxes))
    ax.text(0.02, y, f"{r.n}  (ID {cid})", fontsize=8.5, color=NAVY, va="center", transform=ax.transAxes)
    ax.text(0.98, y, f"${r.s:,.0f}", fontsize=8.5, color=NAVY, va="center", ha="right", transform=ax.transAxes)
footer(fig); fig.savefig(OUT + "page4_customers_markets.png", dpi=130, facecolor=BG); plt.close(fig)

# =====================================================
# PAGE 5 - Web traffic
# =====================================================
fig = page("Web Traffic & Demand", "Website access logs, Sep 2017 - Jan 2018", ["Month: All", "Department: All"])
for i, (lab, val, col) in enumerate([("Page Views", f"{len(lg):,}", TEAL), ("Unique IP Addresses", f"{lg.ip_address.nunique():,}", NAVY),
        ("Products Viewed", f"{lg.product_name.nunique()}", YEL), ("Departments", f"{lg.department_name.nunique()}", SKY),
        ("Peak Hour", f"{int(lg.hour.value_counts().idxmax())}:00", PURP)]):
    card(fig, 0.012 + i * 0.1975, CARD_Y, 0.185, CARD_H, lab, val, col)

dv = lg.department_name.value_counts().sort_values()
ax = P(fig, 0.09, 0.43, 0.24, 0.28, "Page Views by Department"); b = ax.barh(dv.index, dv.values, color=TEAL)
label_bars(ax, b, lambda v: f"{v/1000:.0f}K", True); ax.set_xlim(0, dv.max() * 1.2); ax.grid(axis="y", visible=False)

hv = lg.groupby("hour").size()
ax = P(fig, 0.395, 0.43, 0.28, 0.28, "Page Views by Hour of Day"); ax.fill_between(hv.index, hv.values, color=SKY, alpha=0.6); ax.plot(hv.index, hv.values, color=NAVY, lw=2)
ax.set_xticks(range(0, 24, 3)); ax.set_xlim(0, 23)

order = ["Sep", "Oct", "Nov", "Dec", "Jan"]; mv = lg.groupby("month").size().reindex(order)
ax = P(fig, 0.745, 0.43, 0.235, 0.28, "Page Views by Month"); b = ax.bar(mv.index, mv.values, color=NAVY); label_bars(ax, b, lambda v: f"{v/1000:.0f}K")

tp = lg.product_name.value_counts().head(8).sort_values()
ax = P(fig, 0.25, 0.07, 0.30, 0.25, "Top 8 Viewed Products"); b = ax.barh([n[:30] for n in tp.index], tp.values, color=TEAL)
label_bars(ax, b, lambda v: f"{v/1000:.1f}K", True); ax.set_xlim(0, tp.max() * 1.2); ax.grid(axis="y", visible=False)

ws = lg.department_name.str.lower().value_counts(normalize=True) * 100
ss = df.assign(d=df.department_name.str.lower()).groupby("d").sales_amount.sum(); ss = ss / ss.sum() * 100
cmp_ = pd.concat([ws.rename("web"), ss.rename("sales")], axis=1).dropna().sort_values("sales", ascending=False)
ax = P(fig, 0.66, 0.07, 0.32, 0.25, "Web View Share vs Sales Share"); x = np.arange(len(cmp_))
ax.bar(x - 0.2, cmp_.web, 0.4, color=SKY, label="Web views %"); ax.bar(x + 0.2, cmp_.sales, 0.4, color=NAVY, label="Sales %")
ax.set_xticks(x); ax.set_xticklabels([i.title() for i in cmp_.index], fontsize=7.5, rotation=20, ha="right"); ax.legend(frameon=False, fontsize=8)
footer(fig); fig.savefig(OUT + "page5_web_traffic.png", dpi=130, facecolor=BG); plt.close(fig)
print("done")
