import streamlit as st
import pandas as pd
import os

# 页面配置
st.set_page_config(
    page_title="名人名言分析仪表盘",
    page_icon="📊",
    layout="wide"
)

# 标题
st.title("名人名言分析仪表盘📊")

# 读取数据
@st.cache_data
def load_data():
    """加载CSV数据"""
    if os.path.exists('quotes.csv'):
        df = pd.read_csv('quotes.csv', encoding='utf-8-sig')
    elif os.path.exists('js_quotes.csv'):
        df = pd.read_csv('js_quotes.csv', encoding='utf-8-sig')
    else:
        st.error("未找到 quotes.csv 或 js_quotes.csv 文件")
        return None
    
    # 数据清洗：去掉名言内容开头和结尾的引号
    if '名言内容' in df.columns:
        df['名言内容'] = df['名言内容'].astype(str).str.strip('"').str.strip("'")
    
    return df

# 加载数据
df = load_data()

if df is not None:
    # 侧边栏
    st.sidebar.header("筛选选项")
    
    # 获取所有作者
    authors = ['所有作者'] + sorted(df['作者'].unique().tolist())
    
    # 作者选择下拉菜单
    selected_author = st.sidebar.selectbox(
        "作者选择",
        authors
    )
    
    # 根据选择筛选数据
    if selected_author == '所有作者':
        filtered_df = df.copy()
    else:
        filtered_df = df[df['作者'] == selected_author].copy()
    
    # 主页面内容
    # KPI指标
    st.header("📈 关键指标")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_quotes = len(filtered_df)
        st.metric("总名言数", total_quotes)
    
    with col2:
        total_authors = filtered_df['作者'].nunique()
        st.metric("总作者数", total_authors)
    
    with col3:
        # 计算去重后的标签总数
        all_tags = []
        for tags_str in filtered_df['标签'].dropna():
            if isinstance(tags_str, str):
                tags = [tag.strip() for tag in tags_str.split(',')]
                all_tags.extend(tags)
        unique_tags_count = len(set(all_tags))
        st.metric("去重后的标签总数", unique_tags_count)
    
    st.divider()
    
    # 图表：Top 10 最活跃作者
    st.header("📊 Top 10 最活跃作者")
    
    # 统计作者出现次数
    author_counts = df['作者'].value_counts().head(10)
    
    # 使用 streamlit 的 bar_chart
    st.bar_chart(author_counts)
    
    st.divider()
    
    # 数据显示
    st.header("📝 名言列表")
    
    if selected_author == '所有作者':
        st.subheader(f"显示所有作者的名言（共 {len(filtered_df)} 条）")
    else:
        st.subheader(f"显示 {selected_author} 的名言（共 {len(filtered_df)} 条）")
    
    # 使用 Markdown 格式美化显示
    if len(filtered_df) > 0:
        for idx, row in filtered_df.iterrows():
            quote_text = row['名言内容']
            author_name = row['作者']
            tags = row['标签']
            
            # 使用 Markdown 格式美化
            st.markdown(f"> **{quote_text}**\n> \n> — *{author_name}*")
            st.markdown(f"🏷️ 标签: *{tags}*")
            st.markdown("---")
    else:
        st.info("没有找到匹配的名言。")

else:
    st.error("无法加载数据，请检查文件是否存在。")
