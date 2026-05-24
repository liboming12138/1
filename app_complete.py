import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# 设置中文字体
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

#接入DeepseekAPI
import requests
import json


def call_deepseek_api(question):
    """调用DeepSeek API"""
    try:
        import requests
        url = "https://api.deepseek.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system",
                 "content": "你是一位小学教育专家，擅长回答教学问题、提供教育建议、帮助教师管理班级。回答要亲切、专业、实用，用中文回复。"},
                {"role": "user", "content": question}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        response = requests.post(url, headers=headers, json=data, timeout=60)
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            return f"API调用失败：{response.status_code}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def get_offline_response(question):
    """离线模式回复（不依赖网络）"""
    responses = {
        "积极性": "💡 提高学生积极性的建议：\n\n1. 建立积分奖励机制，及时表彰进步\n2. 采用多样化教学方式（游戏、小组竞赛）\n3. 给予及时的正向反馈和鼓励\n4. 设置有趣的学习任务和挑战\n5. 关注学生个体差异，因材施教",

        "纪律": "💡 课堂纪律管理建议：\n\n1. 开学初制定明确的班级规则\n2. 多用正面引导代替惩罚\n3. 建立积分制度，奖励守纪行为\n4. 及时沟通，了解问题原因\n5. 与家长保持良好沟通",

        "家长": "💡 家校沟通建议：\n\n1. 定期反馈学生在校情况\n2. 多用肯定语气，先表扬后建议\n3. 提供具体的改进方案\n4. 建立信任关系，保持耐心\n5. 多种沟通方式结合（电话、微信、面谈）",

        "教学计划": "📝 教学计划模板：\n\n**一、教学目标**\n- 知识与技能：...\n- 过程与方法：...\n- 情感态度：...\n\n**二、教学重难点**\n- 重点：...\n- 难点：...\n\n**三、教学过程**\n1. 导入（5分钟）\n2. 新授（20分钟）\n3. 练习（10分钟）\n4. 总结（5分钟）\n\n**四、作业布置**\n**五、教学反思**",

        "学困生": "💡 帮助学困生建议：\n\n1. 找出学习困难的具体原因\n2. 制定个性化辅导计划\n3. 降低起点，小步前进\n4. 多给予鼓励和肯定\n5. 建立学习伙伴制度\n6. 与家长密切配合",

        "课堂活动": "💡 有趣的课堂活动设计：\n\n1. 角色扮演：让学生扮演历史人物\n2. 小组竞赛：分组答题积分\n3. 动手实践：制作教具或模型\n4. 游戏闯关：设计知识关卡\n5. 情景模拟：创设真实情境\n6. 思维导图：可视化知识结构"
    }

    # 根据关键词匹配回复
    for key, response in responses.items():
        if key in question:
            return response

    # 默认回复
    return "🤖 我是您的教学助手！我可以帮您：\n\n• 分析学情数据\n• 生成教学建议\n• 管理班级事务\n• 创建家长通知\n• 设计课堂活动\n\n请更具体地描述您的问题，例如：\n- 如何提高学生积极性？\n- 怎样管理课堂纪律？\n- 帮我生成教学计划"
# 导入扩展模块
from modules.extended_features import (
    ExcelManager, AttendanceManager, HomeworkManager,
    CommunicationManager, TrendAnalyzer
)

# 页面配置
st.set_page_config(
    page_title="智慧班级小管家 - 完整版",
    page_icon="🏫",
    layout="wide"
)

# 初始化数据
if 'students' not in st.session_state:
    st.session_state.students = pd.DataFrame({
        '姓名': ['李明', '王芳', '张伟', '刘强', '陈丽', '赵刚', '孙丽', '周涛'],
        '能量值': [85, 92, 78, 88, 95, 82, 90, 86],
        '语文': [88, 95, 82, 85, 98, 80, 92, 87],
        '数学': [92, 88, 85, 90, 95, 85, 89, 84],
        '英语': [85, 90, 80, 86, 92, 82, 88, 86]
    })

# 初始化成绩历史记录
if 'score_history' not in st.session_state:
    st.session_state.score_history = []

# 初始化各管理器
if 'attendance_manager' not in st.session_state:
    st.session_state.attendance_manager = AttendanceManager()
if 'homework_manager' not in st.session_state:
    st.session_state.homework_manager = HomeworkManager()
if 'communication_manager' not in st.session_state:
    st.session_state.communication_manager = CommunicationManager()
if 'excel_manager' not in st.session_state:
    st.session_state.excel_manager = ExcelManager()

# 侧边栏导航
with st.sidebar:
    st.markdown("# 🏫 智慧班级小管家")
    st.markdown("### 完整版 v2.0")
    st.markdown("---")
    
    page = st.radio("📋 导航菜单", [
        "🏠 首页仪表板",
        "⭐ 能量管理",
        "📊 成绩分析",
        "📈 成绩趋势分析",
        "✅ 学生考勤",
        "📝 作业管理",
        "💬 家校沟通",
        "📁 数据导入导出",
        "🤖 AI智能助手"
    ])
    st.markdown("---")
    st.caption(f"当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}")

# ==================== 首页仪表板 ====================
if page == "🏠 首页仪表板":
    st.markdown("# 📊 班级概况")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("👨‍🎓 班级人数", len(st.session_state.students))
    with col2:
        st.metric("⭐ 总能量值", st.session_state.students['能量值'].sum())
    with col3:
        st.metric("📈 平均能量", f"{st.session_state.students['能量值'].mean():.0f}")
    with col4:
        st.metric("📚 语文平均分", f"{st.session_state.students['语文'].mean():.0f}")
    
    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("## ⭐ 能量之星排行榜")
        top_students = st.session_state.students.nlargest(5, '能量值')[['姓名', '能量值']]
        for i, (idx, row) in enumerate(top_students.iterrows()):
            medals = ["🥇", "🥈", "🥉", "📖", "📖"]
            st.markdown(f"### {medals[i]} **{row['姓名']}** - {row['能量值']} 分")
        
        # 能量分布图
        fig, ax = plt.subplots(figsize=(10, 4))
        bars = ax.bar(st.session_state.students['姓名'], st.session_state.students['能量值'],
                      color=['#FFD700' if i<3 else '#87CEEB' for i in range(len(st.session_state.students))])
        ax.set_ylabel('能量值')
        ax.set_title('班级能量分布图')
        plt.xticks(rotation=45)
        st.pyplot(fig)
    
    with col_right:
        st.markdown("## 📌 今日待办")
        
        # 今日考勤
        today = datetime.now().strftime("%Y-%m-%d")
        today_attendance = st.session_state.attendance_manager.get_attendance_by_date(today)
        attendance_done = len(today_attendance) > 0
        
        # 待批改作业
        pending_homework = st.session_state.homework_manager.get_pending_homework()
        
        st.checkbox("✅ 今日考勤记录", value=attendance_done, disabled=True)
        st.checkbox("📝 批改作业", value=len(pending_homework) == 0, disabled=True)
        st.checkbox("⭐ 更新能量榜", value=False)
        st.checkbox("💬 回复家长留言", value=False)
        
        st.markdown("---")
        st.markdown("## 📊 快速统计")
        
        # 本周出勤率
        students_list = st.session_state.students['姓名'].tolist()
        summary = st.session_state.attendance_manager.get_attendance_summary(students_list, days=7)
        if summary:
            avg_rate = sum(summary[s]["正常"] for s in summary) / (len(summary) * 7) * 100 if summary else 0
            st.metric("本周平均出勤率", f"{avg_rate:.1f}%")
        
        # 待办作业数
        st.metric("待办作业", len(pending_homework))

# ==================== 能量管理 ====================
elif page == "⭐ 能量管理":
    st.markdown("# ⭐ 能量管理系统")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📋 学生能量值列表")
        display_df = st.session_state.students[['姓名', '能量值']].copy()
        display_df['排名'] = display_df['能量值'].rank(ascending=False, method='min').astype(int)
        display_df = display_df[['排名', '姓名', '能量值']].sort_values('排名')
        st.dataframe(display_df, use_container_width=True)
    
    with col2:
        st.markdown("### ✨ 加减分操作")
        student = st.selectbox("选择学生", st.session_state.students['姓名'].tolist())
        current_energy = st.session_state.students[st.session_state.students['姓名'] == student]['能量值'].values[0]
        st.info(f"当前能量值：**{current_energy}** 分")
        
        operation = st.radio("操作类型", ["➕ 加分", "➖ 减分"])
        points = st.slider("分值", 1, 10, 5)
        reason = st.selectbox("原因", ["按时完成作业", "课堂积极发言", "帮助同学", "打扫卫生", "遵守纪律"])
        
        if st.button("确认", type="primary"):
            idx = st.session_state.students[st.session_state.students['姓名'] == student].index[0]
            if operation == "➕ 加分":
                st.session_state.students.loc[idx, '能量值'] += points
                st.success(f"🎉 为 {student} 增加 {points} 分！")
            else:
                if current_energy >= points:
                    st.session_state.students.loc[idx, '能量值'] -= points
                    st.warning(f"⚠️ {student} 扣除 {points} 分")
                else:
                    st.error("能量值不能为负数！")
            st.rerun()

# ==================== 成绩分析 ====================
elif page == "📊 成绩分析":
    st.markdown("# 📊 成绩分析系统")
    
    subject = st.selectbox("选择科目", ["语文", "数学", "英语"])
    scores = st.session_state.students[subject]
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("平均分", f"{scores.mean():.1f}")
    with col2:
        st.metric("最高分", scores.max())
    with col3:
        st.metric("最低分", scores.min())
    with col4:
        st.metric("优秀率(≥90)", f"{len(scores[scores>=90])/len(scores)*100:.1f}%")
    
    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(st.session_state.students['姓名'], scores,
                  color=['#4CAF50' if s>=90 else '#FFC107' if s>=80 else '#FF9800' if s>=70 else '#F44336' for s in scores])
    ax.axhline(y=scores.mean(), color='red', linestyle='--', label=f'平均分: {scores.mean():.1f}')
    ax.set_ylabel('分数')
    ax.set_title(f'{subject}成绩分布')
    ax.set_ylim(0, 100)
    ax.legend()
    plt.xticks(rotation=45)
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, str(score), ha='center')
    st.pyplot(fig)
    
    # 需要关注的学生
    low_students = st.session_state.students[st.session_state.students[subject] < 80][['姓名', subject]]
    if len(low_students) > 0:
        st.warning(f"⚠️ 共有 {len(low_students)} 名学生需要重点关注")
        for _, row in low_students.iterrows():
            st.write(f"• **{row['姓名']}**：{row[subject]}分")

# ==================== 成绩趋势分析 ====================
elif page == "📈 成绩趋势分析":
    st.markdown("# 📈 成绩趋势分析")
    
    # 添加成绩记录
    with st.expander("➕ 添加新的考试成绩"):
        col1, col2, col3 = st.columns(3)
        with col1:
            exam_student = st.selectbox("学生", st.session_state.students['姓名'].tolist(), key="trend_student")
        with col2:
            exam_subject = st.selectbox("科目", ["语文", "数学", "英语"], key="trend_subject")
        with col3:
            exam_score = st.slider("分数", 0, 100, 85, key="trend_score")
        exam_date = st.date_input("考试日期", datetime.now())
        
        if st.button("添加成绩记录"):
            st.session_state.score_history.append({
                "student": exam_student,
                "subject": exam_subject,
                "score": exam_score,
                "date": exam_date.strftime("%Y-%m-%d")
            })
            st.success("成绩记录已添加！")
            st.rerun()
    
    # 趋势分析
    col1, col2 = st.columns(2)
    
    with col1:
        analyze_student = st.selectbox("选择学生分析", st.session_state.students['姓名'].tolist())
        analyze_subject = st.selectbox("选择科目", ["语文", "数学", "英语"])
        
        if st.button("分析趋势"):
            result = TrendAnalyzer.analyze_trend(st.session_state.score_history, analyze_student, analyze_subject)
            if result:
                st.info(f"📊 趋势：{result['trend_text']}")
                st.info(f"📈 进步幅度：{result['improvement']:+d} 分")
                
                fig = TrendAnalyzer.plot_trend(st.session_state.score_history, analyze_student, analyze_subject)
                if fig:
                    st.pyplot(fig)
            else:
                st.warning("数据不足，请先添加至少2次成绩记录")
    
    with col2:
        st.markdown("### 📊 班级成绩对比")
        class_subject = st.selectbox("选择科目", ["语文", "数学", "英语"], key="class_subject")
        fig = TrendAnalyzer.plot_class_comparison(st.session_state.students, class_subject)
        if fig:
            st.pyplot(fig)

# ==================== 学生考勤 ====================
elif page == "✅ 学生考勤":
    st.markdown("# ✅ 学生考勤管理")
    
    tab1, tab2, tab3 = st.tabs(["📝 每日考勤", "📊 考勤统计", "📈 个人考勤"])
    
    with tab1:
        today = st.date_input("选择日期", datetime.now()).strftime("%Y-%m-%d")
        
        st.markdown(f"### 📅 考勤记录 - {today}")
        
        # 批量考勤
        st.markdown("#### 批量标记考勤")
        status_all = st.selectbox("全体状态", ["正常", "迟到", "事假", "病假", "旷课"])
        if st.button("应用到全体"):
            for student in st.session_state.students['姓名'].tolist():
                st.session_state.attendance_manager.mark_attendance(student, today, status_all)
            st.success("批量考勤记录完成！")
            st.rerun()
        
        st.markdown("#### 单个学生考勤")
        for student in st.session_state.students['姓名'].tolist():
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.write(f"**{student}**")
            with col2:
                status = st.selectbox("状态", ["正常", "迟到", "事假", "病假", "旷课"], 
                                     key=f"status_{student}", label_visibility="collapsed")
            with col3:
                if st.button("保存", key=f"save_{student}"):
                    st.session_state.attendance_manager.mark_attendance(student, today, status)
                    st.success(f"{student} 考勤已记录")
                    st.rerun()
    
    with tab2:
        st.markdown("### 📊 考勤统计")
        days = st.slider("统计天数", 7, 30, 30)
        
        students_list = st.session_state.students['姓名'].tolist()
        summary = st.session_state.attendance_manager.get_attendance_summary(students_list, days)
        
        if summary:
            df_summary = pd.DataFrame(summary).T
            df_summary['出勤率'] = (df_summary['正常'] + df_summary['迟到']) / days * 100
            df_summary = df_summary.round(1)
            st.dataframe(df_summary, use_container_width=True)
            
            # 出勤率图表
            fig, ax = plt.subplots(figsize=(10, 5))
            bars = ax.bar(df_summary.index, df_summary['出勤率'], color='#4CAF50')
            ax.axhline(y=90, color='red', linestyle='--', label='警戒线(90%)')
            ax.set_ylabel('出勤率 (%)')
            ax.set_title('学生出勤率统计')
            ax.legend()
            plt.xticks(rotation=45)
            st.pyplot(fig)
    
    with tab3:
        st.markdown("### 📈 个人考勤查询")
        student = st.selectbox("选择学生", st.session_state.students['姓名'].tolist(), key="attendance_student")
        days = st.slider("查询天数", 7, 60, 30, key="personal_days")
        
        records = st.session_state.attendance_manager.get_student_attendance(student, days)
        if records:
            df_records = pd.DataFrame(records)
            st.dataframe(df_records, use_container_width=True)
            
            # 统计
            status_counts = df_records['status'].value_counts()
            fig, ax = plt.subplots()
            ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%')
            ax.set_title(f'{student} 考勤分布')
            st.pyplot(fig)
        else:
            st.info("暂无考勤记录")

# ==================== 作业管理 ====================
elif page == "📝 作业管理":
    st.markdown("# 📝 作业管理系统")
    
    tab1, tab2 = st.tabs(["📋 布置作业", "📚 作业列表"])
    
    with tab1:
        st.markdown("### ✏️ 布置新作业")
        
        col1, col2 = st.columns(2)
        with col1:
            subject = st.selectbox("科目", ["语文", "数学", "英语", "科学", "美术"])
            content = st.text_area("作业内容", height=100)
        with col2:
            deadline = st.date_input("截止日期", datetime.now() + timedelta(days=3))
            class_name = st.text_input("班级", "三年级1班")
        
        if st.button("📤 发布作业", type="primary"):
            if content:
                st.session_state.homework_manager.add_homework(subject, content, deadline.strftime("%Y-%m-%d"), class_name)
                st.success("作业已发布！")
                st.rerun()
            else:
                st.error("请填写作业内容")
    
    with tab2:
        st.markdown("### 📚 作业列表")
        homework_list = st.session_state.homework_manager.get_all_homework()
        
        if homework_list:
            for hw in reversed(homework_list):
                with st.expander(f"📝 {hw['subject']} - {hw['deadline']}"):
                    st.write(f"**内容**：{hw['content']}")
                    st.write(f"**发布时间**：{hw['publish_date']}")
                    st.write(f"**状态**：{hw['status']}")
                    st.write(f"**提交人数**：{len(hw['submissions'])}")
        else:
            st.info("暂无作业")

# ==================== 家校沟通 ====================
elif page == "💬 家校沟通":
    st.markdown("# 💬 家校沟通记录")
    
    tab1, tab2 = st.tabs(["📝 新增记录", "📋 历史记录"])
    
    with tab1:
        st.markdown("### ✏️ 记录沟通内容")
        
        col1, col2 = st.columns(2)
        with col1:
            student = st.selectbox("学生", st.session_state.students['姓名'].tolist())
            parent_name = st.text_input("家长姓名", "")
            topic = st.selectbox("沟通主题", ["学习成绩", "行为习惯", "健康状况", "活动通知", "其他"])
        with col2:
            content = st.text_area("沟通内容", height=150)
            follow_up = st.text_input("跟进事项", "")
        
        if st.button("💾 保存记录", type="primary"):
            if parent_name and content:
                st.session_state.communication_manager.add_record(student, parent_name, topic, content, follow_up)
                st.success("沟通记录已保存！")
                st.rerun()
            else:
                st.error("请填写家长姓名和沟通内容")
    
    with tab2:
        st.markdown("### 📋 沟通历史")
        
        # 筛选
        filter_student = st.selectbox("筛选学生", ["全部"] + st.session_state.students['姓名'].tolist())
        
        records = st.session_state.communication_manager.get_all_records()
        if filter_student != "全部":
            records = [r for r in records if r["student_name"] == filter_student]
        
        if records:
            for r in reversed(records[-20:]):
                with st.expander(f"📞 {r['student_name']} - {r['topic']} ({r['date']})"):
                    st.write(f"**家长**：{r['parent_name']}")
                    st.write(f"**内容**：{r['content']}")
                    if r['follow_up']:
                        st.write(f"**跟进**：{r['follow_up']}")
        else:
            st.info("暂无沟通记录")

# ==================== 数据导入导出 ====================
elif page == "📁 数据导入导出":
    st.markdown("# 📁 数据导入导出")
    
    tab1, tab2, tab3 = st.tabs(["📤 导出数据", "📥 导入数据", "📄 模板下载"])
    
    with tab1:
        st.markdown("### 📤 导出数据到Excel")
        
        export_type = st.selectbox("选择导出内容", ["学生名单", "成绩数据", "考勤记录", "沟通记录", "全部数据"])
        
        if st.button("导出Excel"):
            if export_type == "学生名单":
                success, msg = st.session_state.excel_manager.export_to_excel(
                    st.session_state.students, "学生名单.xlsx"
                )
            elif export_type == "成绩数据":
                success, msg = st.session_state.excel_manager.export_to_excel(
                    st.session_state.students[['姓名', '语文', '数学', '英语']], "成绩数据.xlsx"
                )
            else:
                success, msg = st.session_state.excel_manager.export_to_excel(
                    st.session_state.students, "班级数据.xlsx"
                )
            
            if success:
                st.success(msg)
                with open("学生名单.xlsx", "rb") as f:
                    st.download_button("点击下载", f, file_name="学生名单.xlsx")
            else:
                st.error(msg)
    
    with tab2:
        st.markdown("### 📥 从Excel导入数据")
        uploaded_file = st.file_uploader("选择Excel文件", type=['xlsx', 'xls'])
        
        if uploaded_file:
            success, data = st.session_state.excel_manager.import_from_excel(uploaded_file)
            if success:
                st.success("数据导入成功！")
                st.dataframe(data)
                
                if st.button("确认导入到系统"):
                    st.session_state.students = data
                    st.success("数据已更新！")
                    st.rerun()
            else:
                st.error(data)
    
    with tab3:
        st.markdown("### 📄 下载数据模板")
        st.info("下载模板后，按照格式填写数据，再导入系统")
        
        template = st.session_state.excel_manager.export_template()
        st.dataframe(template)
        
        # 保存模板
        template.to_excel("数据模板.xlsx", index=False)
        with open("数据模板.xlsx", "rb") as f:
            st.download_button("下载模板", f, file_name="数据模板.xlsx")

# ==================== AI智能助手 ====================
elif page == "🤖 AI智能助手":
    st.markdown("# 🤖 AI智能助手")
    st.markdown("智能教学助手，为您提供教学建议和帮助")

    # 初始化聊天记录
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []

    # 显示聊天记录
    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").write(msg["content"])

    # API配置
    with st.expander("⚙️ AI配置（首次使用需要配置）"):
        api_key = st.text_input("DeepSeek API Key", type="password",
                                help="获取地址：https://platform.deepseek.com/")
        st.caption("如果没有API Key，可以使用离线模式（模拟回复）")
        use_online = st.checkbox("启用在线AI", value=False)

    # 快捷问题
    st.markdown("### 💡 快捷提问")
    quick_questions = [
        "如何提高学生学习积极性？",
        "怎样管理课堂纪律？",
        "如何与家长有效沟通？",
        "帮我生成教学计划",
        "如何帮助学困生？",
        "怎样设计有趣的课堂活动？"
    ]

    # 分行显示快捷按钮
    cols = st.columns(3)
    for i, q in enumerate(quick_questions):
        with cols[i % 3]:
            if st.button(q, key=f"quick_{i}", use_container_width=True):
                st.session_state.chat_messages.append({"role": "user", "content": q})

                # 调用AI回复
                with st.chat_message("assistant"):
                    with st.spinner("思考中..."):
                        if use_online and api_key:
                            response = call_deepseek_api(q, api_key)
                        else:
                            response = get_offline_response(q)
                        st.write(response)

                st.session_state.chat_messages.append({"role": "assistant", "content": response})
                st.rerun()

    # 用户输入
    user_input = st.chat_input("输入您的问题...")
    if user_input:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                if use_online and api_key:
                    response = call_deepseek_api(user_input, api_key)
                else:
                    response = get_offline_response(user_input)
                st.write(response)

        st.session_state.chat_messages.append({"role": "assistant", "content": response})
        st.rerun()

st.markdown("---")
st.markdown("<div style='text-align: center; color: gray;'>智慧班级小管家 v2.0 | 让班级管理更智能</div>", unsafe_allow_html=True)