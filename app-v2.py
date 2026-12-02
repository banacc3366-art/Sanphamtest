import os
import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="VietRetail DW Dashboard", layout="wide")

st.title("📊 Bảng Điều Hành Phân Tích Doanh Thu Bán Lẻ (VietRetail DW)")

# Xác định đường dẫn tuyệt đối đến file database
db_path = os.path.join(os.path.dirname(__file__), 'vietretail_dw.duckdb')

if not os.path.exists(db_path):
    st.error("⚠️ Không tìm thấy tệp `vietretail_dw.duckdb` trên GitHub repo! Hãy chắc chắn bạn đã upload tệp `.duckdb` từ Colab lên cùng thư mục với `app.py` trên GitHub.")
else:
    con = duckdb.connect(db_path, read_only=True)
    
    # Kiểm tra xem bảng fact_retail_sales đã tồn tại chưa
    tables = con.execute("SHOW TABLES").df()
    if 'name' not in tables.columns or 'fact_retail_sales' not in tables['name'].values:
        st.error("⚠️ Tệp `vietretail_dw.duckdb` trên GitHub hiện đang rỗng hoặc chưa nạp bảng `fact_retail_sales`. Vui lòng tải lại tệp `.duckdb` từ Google Colab và upload đè lên GitHub.")
    else:
        # 1. KPI Metrics
        kpi = con.execute("""
            SELECT 
                SUM(net_revenue) as rev, 
                SUM(gross_profit) as profit, 
                COUNT(DISTINCT order_id) as orders 
            FROM fact_retail_sales
        """).fetchone()

        col1, col2, col3 = st.columns(3)
        col1.metric("Tổng Doanh Thu Thuần", f"{kpi[0]:,.0f} VNĐ" if kpi and kpi[0] is not None else "0 VNĐ")
        col2.metric("Tổng Lợi Nhuận Gộp", f"{kpi[1]:,.0f} VNĐ" if kpi and kpi[1] is not None else "0 VNĐ")
        col3.metric("Tổng Số Đơn Hàng", f"{kpi[2]:,} đơn" if kpi and kpi[2] is not None else "0 đơn")

        st.markdown("---")

        # 2. Revenue & Profit by Channel
        df_channel = con.execute("""
            SELECT channel_code, SUM(net_revenue) as revenue, SUM(gross_profit) as profit
            FROM fact_retail_sales
            GROUP BY channel_code
        """).df()

        fig_channel = px.bar(
            df_channel, x='channel_code', y=['revenue', 'profit'], 
            barmode='group', title="Doanh Thu Thuần & Lợi Nhuận theo Kênh (POS / WEB / APP)",
            labels={'value': 'Số tiền (VNĐ)', 'channel_code': 'Kênh bán'}
        )
        st.plotly_chart(fig_channel, use_container_width=True)

        # 3. Top 10 SKU
        df_top_sku = con.execute("""
            SELECT product_sku, SUM(net_revenue) as revenue
            FROM fact_retail_sales
            GROUP BY product_sku
            ORDER BY revenue DESC LIMIT 10
        """).df()

        fig_sku = px.pie(df_top_sku, names='product_sku', values='revenue', title="Top 10 SKU Đóng Góp Doanh Thu Cao Nhất")
        st.plotly_chart(fig_sku, use_container_width=True)

        con.close()
