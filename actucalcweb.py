import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from io import BytesIO
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
# =========================================
# KONFIGURASI HALAMAN
# =========================================
st.set_page_config(
    page_title="ACTUCALC Web",
    page_icon="📊",
    layout="wide"
)
# =========================================
# CSS
# =========================================
st.markdown("""
<style>
.stApp {
    background-color: #F4F8FC;
}
.big-title {
    font-size: 42px;
    font-weight: 700;
    color: #1565C0;
}
.subtitle {
    color: #6c757d;
    margin-bottom: 25px;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 3px 12px rgba(0,0,0,0.08);
    text-align: center;
}
.metric-value {
    font-size: 28px;
    font-weight: bold;
    color: #1565C0;
}
.metric-label {
    color: gray;
}
</style>
""", unsafe_allow_html=True)
# =========================================
# JUDUL
# =========================================
st.markdown("""
<div class='big-title'>
📊 ACTUCALC WEB
</div>
<div class='subtitle'>
Financial & Actuarial Calculator
</div>
""", unsafe_allow_html=True)
# =========================================
# INPUT
# =========================================
st.sidebar.header("Input Kredit")
loan_type = st.sidebar.selectbox(
    "Kategori Pinjaman",
    [
        "🏠 KPR",
        "🚗 Kredit Kendaraan",
        "🏢 Kredit Usaha",
        "🎓 Kredit Pendidikan",
        "💳 Pinjaman Pribadi"
    ]
)
payment_frequency = st.sidebar.selectbox(
    "Frekuensi Pembayaran",
    [
        "Bulanan",
        "Tahunan"
    ]
)
loan_amount = st.sidebar.number_input(
    "Jumlah Pinjaman",
    min_value=1000000,
    value=100000000,
    step=1000000,
    format="%d"
)
st.sidebar.success(
    f"💰 Rp {loan_amount:,.0f}"
)
default_rates = {
    "🏠 KPR": 8.5,
    "🚗 Kredit Kendaraan": 6.5,
    "🏢 Kredit Usaha": 10.0,
    "🎓 Kredit Pendidikan": 5.0,
    "💳 Pinjaman Pribadi": 12.0
}
annual_rate = st.sidebar.number_input(
    "Suku Bunga (%)",
    value=default_rates[loan_type],
    step=0.1
)
if loan_type == "🏠 KPR":
    max_year = 30
    default_year = 15

elif loan_type == "🚗 Kredit Kendaraan":
    max_year = 7
    default_year = 5

elif loan_type == "🏢 Kredit Usaha":
    max_year = 20
    default_year = 10

elif loan_type == "🎓 Kredit Pendidikan":
    max_year = 15
    default_year = 8

else:
    max_year = 10
    default_year = 5

years = st.sidebar.slider(
    "Jangka Waktu (Tahun)",
    min_value=1,
    max_value=max_year,
    value=default_year
)
extra_payment = st.sidebar.number_input(
    "Extra Payment / Bulan",
    min_value=0.0,
    value=0.0
)
# =========================================
# PERHITUNGAN
# =========================================

st.sidebar.markdown("---")

st.sidebar.info(
    f"""
Kategori : {loan_type}

Pinjaman : Rp {loan_amount:,.0f}

Bunga : {annual_rate:.2f}%

Tenor : {years} Tahun

Frekuensi : {payment_frequency}
"""
)

# =========================================
# PARAMETER SESUAI FREKUENSI
# =========================================

if payment_frequency == "Bulanan":

    rate = annual_rate / 12 / 100
    n = years * 12
    period_label = "Bulan"

else:

    rate = annual_rate / 100
    n = years
    period_label = "Tahun"

# =========================================
# BESAR ANGSURAN
# =========================================

payment_amount = (
    loan_amount
    * rate
    * (1 + rate) ** n
    / ((1 + rate) ** n - 1)
)

# =========================================
# AMORTISASI
# =========================================

balance = loan_amount

schedule = []

period = 1

while balance > 0:

    interest = balance * rate

    principal = payment_amount - interest

    principal += extra_payment

    if principal > balance:
        principal = balance

    payment = principal + interest

    ending_balance = balance - principal

    if ending_balance < 1:
        ending_balance = 0

    schedule.append([
        period,
        payment,
        principal,
        interest,
        ending_balance
    ])

    balance = ending_balance

    if ending_balance == 0:
        break

    period += 1

df = pd.DataFrame(
    schedule,
    columns=[
        period_label,
        "Angsuran",
        "Pokok",
        "Bunga",
        "Sisa Pinjaman"
    ]
)
lama_pelunasan = int(df[period_label].max())
# =========================================
# DASHBOARD
# =========================================
col1,col2,col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-label'>Angsuran Bulanan</div>
        <div class='metric-value'>Rp {payment_amount:,.0f}
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-label'>Total Bunga</div>
        <div class='metric-value'>Rp {df['Bunga'].sum():,.0f}</div>
    </div>
    """, unsafe_allow_html=True)
if period_label == "Tahun":
    satuan = "Tahun"
else:
    satuan = "Bulan"

with col3:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-label'>Lama Pelunasan</div>
        <div class='metric-value'>{lama_pelunasan} {satuan}</div>
    </div>
    """, unsafe_allow_html=True)
# =========================================
# TABEL
# =========================================
st.subheader("Jadwal Amortisasi")
display_df = df.copy()

for col in [
    "Angsuran",
    "Pokok",
    "Bunga",
    "Sisa Pinjaman"
]:
    display_df[col] = display_df[col].apply(
        lambda x: f"Rp {x:,.0f}"
    )
st.dataframe(
    display_df,
    use_container_width=True
)
# =========================================
# GRAFIK SISA PINJAMAN
# =========================================
st.subheader("Grafik Sisa Pinjaman")
fig = px.line(
    df,
    x=period_label,
    y="Sisa Pinjaman",
    title="Perkembangan Saldo Pinjaman"
)
st.plotly_chart(
    fig,
    use_container_width=True
)
# =========================================
# GRAFIK POKOK VS BUNGA
# =========================================

st.subheader("📈 Grafik Pokok vs Bunga")

grafik_df = df.melt(
    id_vars=[period_label],
    value_vars=["Pokok", "Bunga"]
)

fig2 = px.line(
    grafik_df,
    x=period_label,
    y="value",
    color="variable",
    title="Pokok vs Bunga"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)
# =========================================
# DOWNLOAD CSV
# =========================================
st.subheader("📊 Analisis Kredit")

rasio_bunga = (
    df["Bunga"].sum()
    / loan_amount
) * 100
st.success(
    f"""
    Total bunga yang dibayar sebesar
    Rp {df['Bunga'].sum():,.0f}
    atau sekitar {rasio_bunga:.2f}% dari nilai pinjaman.
    """
)
csv = df.to_csv(index=False)
st.download_button(
    "⬇ Download CSV",
    csv,
    file_name="amortisasi.csv",
    mime="text/csv"
)
# =========================================
# DOWNLOAD EXCEL
# =========================================
excel_buffer = BytesIO()
with pd.ExcelWriter(excel_buffer,
                    engine="openpyxl") as writer:
    df.to_excel(
        writer,
        index=False,
        sheet_name="Amortisasi"
    )
st.download_button(
    "⬇ Download Excel",
    excel_buffer.getvalue(),
    file_name="amortisasi.xlsx"
)
# =========================================
# PDF REPORT
# =========================================
def create_pdf():

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    # ==================================
    # COVER
    # ==================================

    story.append(
        Paragraph(
            "ACTUCALC WEB REPORT",
            styles["Title"]
        )
    )

    story.append(Spacer(1,20))

    story.append(
    Paragraph(
        "Financial & Actuarial Calculator",
        styles["Heading2"]
    )
)

    story.append(Spacer(1,20))

    # ==================================
    # RINGKASAN
    # ==================================

    story.append(
        Paragraph(
            "Ringkasan Kredit",
            styles["Heading1"]
        )
    )

    story.append(Spacer(1,12))

    summary_data = [
        ["Item","Nilai"],
        ["Kategori", loan_type],
        ["Pinjaman", f"Rp {loan_amount:,.0f}"],
        ["Bunga", f"{annual_rate:.2f}%"],
        ["Tenor", f"{years} Tahun"],
        ["Angsuran", f"Rp {payment_amount:,.0f}"],
        ["Total Bunga", f"Rp {df['Bunga'].sum():,.0f}"],
        ["Lama Pelunasan", f"{len(df)} {period_label}"]
    ]

    table = Table(summary_data)

    table.setStyle(
        TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.lightblue),
            ('GRID',(0,0),(-1,-1),1,colors.black),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')
        ])
    )

    story.append(table)

    story.append(Spacer(1,20))

    # ==================================
    # ANALISIS
    # ==================================

    total_payment = df["Angsuran"].sum()

    total_interest = df["Bunga"].sum()

    interest_ratio = (
        total_interest / loan_amount
    ) * 100

    story.append(
        Paragraph(
            "Analisis Kredit",
            styles["Heading1"]
        )
    )

    story.append(
        Paragraph(
            f"""
            Total pembayaran selama kredit adalah
            Rp {total_payment:,.0f}.
            <br/><br/>
            Total bunga yang dibayar sebesar
            Rp {total_interest:,.0f}.
            <br/><br/>
            Persentase bunga terhadap pokok pinjaman:
            {interest_ratio:.2f}%.
            """,
            styles["BodyText"]
        )
    )

    story.append(PageBreak())

    # ==================================
    # AMORTISASI
    # ==================================

    story.append(
    Paragraph(
        f"Jadwal Amortisasi (20 {period_label} Pertama)",
        styles["Heading1"]
        )
    )

    story.append(
    Paragraph(
        f"Frekuensi Pembayaran: {payment_frequency}",
        styles["BodyText"]
         )
    )
    amort_data = [
        ["period_label","Angsuran","Pokok","Bunga","Sisa"]
    ]
    for _, row in df.head(20).iterrows():

        amort_data.append([
            int(row[period_label]),
            f"{row['Angsuran']:,.0f}",
            f"{row['Pokok']:,.0f}",
            f"{row['Bunga']:,.0f}",
            f"{row['Sisa Pinjaman']:,.0f}"
        ])

    amort_table = Table(amort_data)

    amort_table.setStyle(
        TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.lightblue),
            ('GRID',(0,0),(-1,-1),1,colors.black),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')
        ])
    )

    story.append(amort_table)

    doc.build(story)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf
pdf_file = create_pdf()
st.download_button(
    "📄 Download PDF",
    pdf_file,
    file_name="laporan_actucalc.pdf",
    mime="application/pdf"
)