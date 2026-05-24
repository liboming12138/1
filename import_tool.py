import streamlit as st
import pandas as pd

st.set_page_config(page_title="数据导入工具", layout="centered")
st.title("📁 数据导入工具")

# 初始化
if 'students' not in st.session_state:
    st.session_state.students = pd.DataFrame({
        '姓名': ['李明', '王芳', '张伟', '刘强', '陈丽'],
        '能量值': [85, 92, 78, 88, 95],
        '语文': [88, 95, 82, 85, 98],
        '数学': [92, 88, 85, 90, 95],
        '英语': [85, 90, 80, 86, 92]
    })

# 显示当前数据
st.subheader("📊 当前数据")
st.dataframe(st.session_state.students)

st.markdown("---")

# 上传文件
uploaded = st.file_uploader("选择Excel文件", type=['xlsx', 'xls'])

if uploaded:
    df = pd.read_excel(uploaded)
    st.subheader("📋 预览新数据")
    st.dataframe(df)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ 确认导入", type="primary"):
            st.session_state.students = df
            st.success("导入成功！")
            st.rerun()
    with col2:
        if st.button("❌ 取消"):
            st.info("已取消")

# 导出按钮
st.markdown("---")
if st.button("📤 导出当前数据"):
    st.session_state.students.to_excel("备份数据.xlsx", index=False)
    with open("备份数据.xlsx", "rb") as f:
        st.download_button("下载", f, "备份数据.xlsx")