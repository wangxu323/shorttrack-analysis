import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---------------------- 全局解决中文乱码 ----------------------
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ---------------------- 页面设置 ----------------------
st.set_page_config(page_title="短道速滑成绩分析系统", layout="wide")

# ---------------------- 函数 ----------------------
def convert_time_to_seconds(time_str):
    try:
        if pd.isna(time_str) or time_str == "":
            return np.nan
        if ":" in time_str:
            min_part, sec_part = time_str.split(":", 1)
            if "." in sec_part:
                sec_main, sec_ms = sec_part.split(".", 1)
                sec_ms = sec_ms.ljust(3, "0")[:3]
            else:
                sec_main = sec_part
                sec_ms = "000"
            return int(min_part)*60 + int(sec_main) + int(sec_ms)/1000
    except:
        return np.nan

def format_time(sec):
    if np.isnan(sec):
        return ""
    m = int(sec // 60)
    s = sec % 60
    sm = int(s)
    ms = int((s - sm) * 1000)
    return f"{m}:{sm:02d}.{ms:03d}"

# ---------------------- 界面 ----------------------
st.title("🏒 短道速滑成绩分析系统")
st.markdown("---")

# 文件上传
uploaded_file = st.file_uploader("请上传 成绩分析.xlsx", type="xlsx")

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)
    df["成绩_秒数"] = df["成绩"].apply(convert_time_to_seconds)
    df["性别_标准"] = df["性别"].replace({"男子":"男","女子":"女"})
    df["项目_米"] = df["项目名称"].str.extract(r"(\d+)")
    df = df.dropna(subset=["成绩_秒数"])
    df = df[df["成绩_秒数"] > 0]

    # 侧边栏
    with st.sidebar:
        st.header("⚙️ 分析条件")
        gender = st.selectbox("性别", ["男", "女"])
        project = st.selectbox("项目（米）", ["500", "1000", "1500"])
        btn = st.button("📊 开始分析", type="primary")

    if btn:
        data = df[(df["性别_标准"] == gender) & (df["项目_米"] == project)]
        
        if len(data) < 3:
            st.warning("⚠️ 样本数量不足，无法分析")
        else:
            t = data["成绩_秒数"]
            total = len(t)

            # 统计
            fastest = t.min()
            slowest = t.max()
            avg = t.mean()
            std = t.std()
            var = std**2
            q1 = np.percentile(t,25)
            q2 = np.percentile(t,50)
            q3 = np.percentile(t,75)
            iqr = q3 - q1
            rng = slowest - fastest
            cv = (std/avg)*100

            # 达标统计（限速 = Q3）
            limit_speed = q3
            pass_num = len(t[t <= limit_speed])
            fail_num = total - pass_num
            pass_rate = round(pass_num / total * 100, 1)

            # 布局
            col1, col2 = st.columns([1, 1.2])

            with col1:
                st.subheader("📋 统计结果")
                res = [
                    ("性别", gender),
                    ("项目", f"{project} 米"),
                    ("总人数", f"{total} 人"),
                    ("最快成绩", f"{fastest:.3f} 秒（{format_time(fastest)}）"),
                    ("最慢成绩", f"{slowest:.3f} 秒（{format_time(slowest)}）"),
                    ("平均成绩", f"{avg:.3f} 秒（{format_time(avg)}）"),
                    ("Q1(25%)", f"{q1:.3f} 秒（{format_time(q1)}）"),
                    ("Q2(中位数)", f"{q2:.3f} 秒（{format_time(q2)}）"),
                    ("Q3(75%)", f"{q3:.3f} 秒（{format_time(q3)}）"),
                    ("✅ 达标人数", f"{pass_num} 人"),
                    ("❌ 未达标人数", f"{fail_num} 人"),
                    ("📈 达标率", f"{pass_rate} %"),
                    ("标准差", f"{std:.3f} 秒"),
                    ("方差", f"{var:.3f}"),
                    ("极差", f"{rng:.3f} 秒"),
                    ("变异系数", f"{cv:.2f} %"),
                ]
                for k, v in res:
                    st.markdown(f"**{k}**：{v}")

            with col2:
                st.subheader("📊 成绩分布直方图（带标注线）")
                fig, ax = plt.subplots(figsize=(7, 4))
                ax.hist(t, bins=15, color="#4285F4", alpha=0.7, edgecolor="black")

                # 画关键线
                ax.axvline(avg, color='red', linestyle='-', linewidth=2, label=f'平均值: {avg:.1f}s')
                ax.axvline(q1, color='orange', linestyle='--', linewidth=2, label=f'Q1 (25%): {q1:.1f}s')
                ax.axvline(q2, color='green', linestyle='--', linewidth=2, label=f'Q2 (50%): {q2:.1f}s')
                ax.axvline(q3, color='purple', linestyle='-', linewidth=3, label=f'Q3 (75%): {q3:.1f}s')

                ax.set_xlabel("成绩（秒）")
                ax.set_ylabel("人数")
                ax.grid(alpha=0.3)
                ax.legend()
                st.pyplot(fig)

                st.subheader("📦 箱线图（四分位数）")
                fig2, ax2 = plt.subplots(figsize=(7, 2))
                ax2.boxplot(t, vert=False)
                ax2.grid(alpha=0.3)
                st.pyplot(fig2)

else:
    st.info("👆 请上传 Excel 文件开始分析")