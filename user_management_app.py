import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os

# ページの設定
st.set_page_config(page_title="利用者管理システム", layout="wide", initial_sidebar_state="expanded")

# タイトル
st.title("📋 利用者管理システム")

# 落ち着いたブルー系の配色
st.markdown(
    """
    <style>
    :root {
        --blue-900: #0f2a47;
        --blue-700: #1f4f7a;
        --blue-500: #2e6fa7;
        --blue-200: #d9e8f5;
        --blue-50:  #f4f8fc;
        --slate-900: #0f172a;
        --slate-700: #334155;
        --slate-100: #f1f5f9;
    }
    .stApp {
        background: linear-gradient(180deg, var(--blue-50) 0%, #ffffff 40%, var(--blue-50) 100%);
        color: var(--slate-900);
    }
    .block-container {
        padding-top: 7.5rem;
    }
    h1 {
        margin-top: 2.4rem;
        margin-bottom: 0.8rem;
    }
    body, .stApp {
        font-size: 20px;
        line-height: 1.6;
    }
    h1, h1 span,
    h2, h2 span,
    h3, h3 span,
    .stSubheader,
    .stSubheader span {
        font-size: 20px !important;
        letter-spacing: 0.01em;
    }
    /* タイトルだけ少し大きく */
    h1, h1 span {
        font-size: 24px !important;
    }
    h1, h2, h3, h4, h5, h6, .stMarkdown, .stText, .stCaption {
        color: var(--slate-900);
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--blue-900) 0%, var(--blue-700) 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
    }
    .stButton>button, .stDownloadButton>button {
        background: var(--blue-700);
        color: #ffffff;
        border: 1px solid var(--blue-700);
        border-radius: 8px;
        padding: 0.5rem 0.9rem;
    }
    .stButton>button:hover, .stDownloadButton>button:hover {
        background: var(--blue-500);
        border-color: var(--blue-500);
    }
    .stTextInput>div>div>input, .stDateInput>div>div>input {
        background: #ffffff;
        border: 1px solid var(--blue-200);
        border-radius: 6px;
    }
    .stTextInput, .stDateInput {
        margin-bottom: 1.2rem;
    }
    .label-big {
        font-size: 20px;
        font-weight: 700;
        color: var(--blue-700);
        margin: 0.25rem 0 0.1rem 0;
    }
    /* 項目ラベルにアクセント */
    label[data-testid="stWidgetLabel"] {
        color: var(--blue-700) !important;
        font-weight: 600;
        background: linear-gradient(90deg, rgba(46, 111, 167, 0.15), rgba(46, 111, 167, 0.02));
        padding: 2px 6px;
        border-radius: 6px;
        display: inline-block;
    }
    /* セクション見出しのアクセント */
    .stSubheader {
        color: var(--blue-700);
        border-left: 4px solid var(--blue-500);
        padding-left: 0.6rem;
    }
    .stDataFrame {
        border: 1px solid var(--blue-200);
        border-radius: 10px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True
)

 

# データベース初期化
def init_db():
    conn = sqlite3.connect('user_management.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  certification_validity TEXT,
                  target_deadline TEXT,
                  consultation_receipt INTEGER DEFAULT 0,
                  info_disclosure INTEGER DEFAULT 0,
                  assessment INTEGER DEFAULT 0,
                  kitaku_plan_1 INTEGER DEFAULT 0,
                  kitaku_plan_2 INTEGER DEFAULT 0,
                  kitaku_plan_3 INTEGER DEFAULT 0,
                  case_conference_summary INTEGER DEFAULT 0,
                  kaigo_insurance_check INTEGER DEFAULT 0,
                  delivery_status INTEGER DEFAULT 0,
                  burden_ratio_check INTEGER DEFAULT 0,
                  medical_service INTEGER DEFAULT 0,
                  nursing_visit INTEGER DEFAULT 0,
                  day_service INTEGER DEFAULT 0,
                  created_at TEXT,
                  updated_at TEXT)''')
    conn.commit()
    # 既存DBにアセスメント列が無い場合の追加
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "assessment" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN assessment INTEGER DEFAULT 0")
        conn.commit()
    if "certification_validity" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN certification_validity TEXT")
        conn.commit()
    if "case_conference_summary" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN case_conference_summary INTEGER DEFAULT 0")
        conn.commit()
    conn.close()

init_db()

# サイドメニュー
st.sidebar.markdown("### メニュー")
menu = st.sidebar.radio("操作を選択してください", 
                        ["📝 新規登録", "📊 一覧表示・編集", "📥 データエクスポート"])

# ====== タブ1: 新規登録 ======
if menu == "📝 新規登録":
    st.header("新しい利用者を登録")
    
    with st.form(key='new_user_form'):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("利用者名 *", max_chars=50)
            certification_validity = st.date_input("認定有効期間", value=None)
            target_deadline = st.date_input("短期目標期限", value=None)
        
        with col2:
            st.write("")
            st.write("")
        
        st.subheader("書類チェック")
        col1, col2, col3 = st.columns(3)
        # 左列: 相談受付, 情報開示
        with col1:
            consultation_receipt = st.checkbox("相談受付")
            info_disclosure = st.checkbox("情報開示")
            assessment = st.checkbox("アセスメント")
        # 中央列: 居宅サービス計画書1/2/3
        with col2:
            kitaku_plan_1 = st.checkbox("居宅サービス計画書（１）")
            kitaku_plan_2 = st.checkbox("居宅サービス計画書（２）")
            kitaku_plan_3 = st.checkbox("週間サービス計画表")
            case_conference_summary = st.checkbox("担当者会議の要点")
        # 右列: 交付状況, 介護保険被保険者証確認, 負担割合証確認
        with col3:
            delivery_status = st.checkbox("交付状況")
            kaigo_insurance_check = st.checkbox("介護保険被保険者証確認")
            burden_ratio_check = st.checkbox("負担割合証確認")
        
        st.subheader("サービス利用状況")
        col1, col2, col3 = st.columns(3)
        with col1:
            medical_service = st.checkbox("医療系サービス")
        with col2:
            nursing_visit = st.checkbox("自社訪問看護")
        with col3:
            day_service = st.checkbox("自社デイサービス")
        
        submit_button = st.form_submit_button(label='📝 登録する', use_container_width=True)
        
        if submit_button:
            if not name.strip():
                st.error("⚠️ 利用者名は必須です")
            else:
                conn = sqlite3.connect('user_management.db')
                c = conn.cursor()
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                certification_validity_str = certification_validity.strftime("%Y-%m-%d") if certification_validity else None
                target_deadline_str = target_deadline.strftime("%Y-%m-%d") if target_deadline else None
                
                c.execute('''INSERT INTO users 
                            (name, certification_validity, target_deadline, consultation_receipt, info_disclosure, assessment, kitaku_plan_1, kitaku_plan_2, 
                             kitaku_plan_3, case_conference_summary, kaigo_insurance_check, delivery_status, burden_ratio_check,
                             medical_service, nursing_visit, day_service, created_at, updated_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                         (name, certification_validity_str, target_deadline_str, consultation_receipt, info_disclosure, assessment, kitaku_plan_1, kitaku_plan_2,
                          kitaku_plan_3, case_conference_summary, kaigo_insurance_check, delivery_status, burden_ratio_check,
                          medical_service, nursing_visit, day_service, now, now))
                conn.commit()
                conn.close()
                
                st.success(f"✅ '{name}' を登録しました！")
                st.balloons()

# ====== タブ2: 一覧表示・編集 ======
elif menu == "📊 一覧表示・編集":
    st.header("利用者一覧")
    
    conn = sqlite3.connect('user_management.db')
    df = pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn)
    conn.close()
    
    if df.empty:
        st.info("📭 登録されている利用者がいません")
    else:
        # 検索機能
        search_name = st.text_input("利用者名で検索", "")
        if search_name:
            df = df[df['name'].str.contains(search_name, case=False, na=False)]
        
        # テーブル表示用にカラムを整理
        display_df = df[['id', 'name', 'certification_validity', 'target_deadline', 'consultation_receipt', 'info_disclosure', 'assessment', 'kitaku_plan_1',
                         'kitaku_plan_2', 'kitaku_plan_3', 'case_conference_summary', 'kaigo_insurance_check',
                         'delivery_status', 'burden_ratio_check', 'medical_service', 'nursing_visit', 'day_service']].copy()
        
        # 日本語ラベル（表示用）
        display_df.columns = ['ID', '利用者名', '認定有効期間', '短期目標期限', '相談受付', '情報開示', 'アセスメント', '計画（１）', '計画（２）', '週間サービス計画表', '担当者会議の要点',
                      '介護保険被保険者証確認', '交付状況', '負担割合証確認', '医療系', '訪問看護', 'デイ']
        
        # チェック状況を ✅/⬜ で表示
        for col in ['相談受付', '情報開示', 'アセスメント', '計画（１）', '計画（２）', '週間サービス計画表', '担当者会議の要点', '介護保険被保険者証確認', '交付状況', '負担割合証確認', '医療系', '訪問看護', 'デイ']:
            display_df[col] = display_df[col].apply(lambda x: "✅" if x else "⬜")
        
        st.write(f"**合計: {len(df)}人**")
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # 利用者選択して編集
        st.subheader("利用者情報を編集")
        selected_user = st.selectbox("編集する利用者を選択", df['name'].values)
        
        if selected_user:
            user_data = df[df['name'] == selected_user].iloc[0]
            user_id = int(user_data['id'])
            
            st.write(f"**ID: {user_id}**")
            
            with st.form(key=f'edit_form_{user_id}'):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_name = st.text_input("利用者名", value=user_data['name'])
                    new_certification_validity = st.date_input("認定有効期間", 
                                                value=datetime.strptime(user_data['certification_validity'], '%Y-%m-%d').date() 
                                                if user_data['certification_validity'] else None)
                    new_deadline = st.date_input("短期目標期限", 
                                                value=datetime.strptime(user_data['target_deadline'], '%Y-%m-%d').date() 
                                                if user_data['target_deadline'] else None)
                
                st.write("**書類チェック**")
                col1, col2, col3 = st.columns(3)
                # 左列: 相談受付, 情報開示
                with col1:
                    new_consultation = st.checkbox("相談受付", value=bool(user_data['consultation_receipt']), key=f'con_{user_id}')
                    new_info_disclosure = st.checkbox("情報開示", value=bool(user_data['info_disclosure']), key=f'info_{user_id}')
                    new_assessment = st.checkbox("アセスメント", value=bool(user_data['assessment']), key=f'assess_{user_id}')
                # 中央列: 居宅サービス計画書1/2/3
                with col2:
                    new_kitaku_1 = st.checkbox("居宅サービス計画書（１）", value=bool(user_data['kitaku_plan_1']), key=f'p1_{user_id}')
                    new_kitaku_2 = st.checkbox("居宅サービス計画書（２）", value=bool(user_data['kitaku_plan_2']), key=f'p2_{user_id}')
                    new_kitaku_3 = st.checkbox("週間サービス計画表", value=bool(user_data['kitaku_plan_3']), key=f'p3_{user_id}')
                    new_case_conference = st.checkbox("担当者会議の要点", value=bool(user_data['case_conference_summary']), key=f'ccs_{user_id}')
                # 右列: 交付状況, 介護保険被保険者証確認, 負担割合証確認
                with col3:
                    new_delivery = st.checkbox("交付状況", value=bool(user_data['delivery_status']), key=f'del_{user_id}')
                    new_kaigo_insurance = st.checkbox("介護保険被保険者証確認", value=bool(user_data['kaigo_insurance_check']), key=f'ins_{user_id}')
                    new_burden_ratio = st.checkbox("負担割合証確認", value=bool(user_data['burden_ratio_check']), key=f'bur_{user_id}')
                
                st.write("**サービス利用状況**")
                col1, col2, col3 = st.columns(3)
                with col1:
                    new_medical = st.checkbox("医療系サービス", value=bool(user_data['medical_service']), key=f'med_{user_id}')
                with col2:
                    new_nursing = st.checkbox("自社訪問看護", value=bool(user_data['nursing_visit']), key=f'nur_{user_id}')
                with col3:
                    new_day = st.checkbox("自社デイサービス", value=bool(user_data['day_service']), key=f'day_{user_id}')
                
                col1, col2 = st.columns(2)
                with col1:
                    update_btn = st.form_submit_button("💾 更新する", use_container_width=True)
                with col2:
                    delete_btn = st.form_submit_button("🗑️ 削除する", use_container_width=True)
                
                if update_btn:
                    conn = sqlite3.connect('user_management.db')
                    c = conn.cursor()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    new_certification_validity_str = new_certification_validity.strftime("%Y-%m-%d") if new_certification_validity else None
                    new_deadline_str = new_deadline.strftime("%Y-%m-%d") if new_deadline else None
                    
                    c.execute('''UPDATE users 
                                SET name=?, certification_validity=?, target_deadline=?, consultation_receipt=?, info_disclosure=?, assessment=?, kitaku_plan_1=?, 
                                    kitaku_plan_2=?, kitaku_plan_3=?, case_conference_summary=?, kaigo_insurance_check=?, delivery_status=?, 
                                    burden_ratio_check=?, medical_service=?, nursing_visit=?, 
                                    day_service=?, updated_at=?
                                WHERE id=?''',
                             (new_name, new_certification_validity_str, new_deadline_str, new_consultation, new_info_disclosure, new_assessment, new_kitaku_1, new_kitaku_2, new_kitaku_3,
                              new_case_conference, new_kaigo_insurance, new_delivery, new_burden_ratio, new_medical, new_nursing, new_day, now, user_id))
                    conn.commit()
                    conn.close()
                    st.success("✅ 更新しました！")
                    st.rerun()
                
                if delete_btn:
                    conn = sqlite3.connect('user_management.db')
                    c = conn.cursor()
                    c.execute("DELETE FROM users WHERE id=?", (user_id,))
                    conn.commit()
                    conn.close()
                    st.warning(f"🗑️ '{selected_user}' を削除しました")
                    st.rerun()

# ====== タブ3: データエクスポート ======
elif menu == "📥 データエクスポート":
    st.header("データのダウンロード")
    
    conn = sqlite3.connect('user_management.db')
    df = pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn)
    conn.close()
    
    if df.empty:
        st.info("📭 ダウンロードするデータがありません")
    else:
        # 日本語列名に変換
        df_export = df[['id', 'name', 'certification_validity', 'target_deadline',
                        'consultation_receipt', 'info_disclosure', 'assessment',
                        'kitaku_plan_1', 'kitaku_plan_2', 'kitaku_plan_3', 'case_conference_summary',
                        'delivery_status', 'kaigo_insurance_check', 'burden_ratio_check',
                        'medical_service', 'nursing_visit', 'day_service',
                        'created_at', 'updated_at']].copy()
        df_export.columns = ['ID', '利用者名', '認定有効期間', '短期目標期限', '相談受付', '情報開示', 'アセスメント', '居宅サービス計画書（１）', '居宅サービス計画書（２）', '週間サービス計画表', '担当者会議の要点',
                    '交付状況', '介護保険被保険者証確認', '負担割合証確認', '医療系サービス', '訪問看護', 'デイサービス',
                    '登録日時', '更新日時']
        
        # ○/×に変換
        for col in ['相談受付', '情報開示', 'アセスメント', '居宅サービス計画書（１）', '居宅サービス計画書（２）', '週間サービス計画表', '担当者会議の要点', '交付状況', '介護保険被保険者証確認', '負担割合証確認', '医療系サービス', '訪問看護', 'デイサービス']:
            df_export[col] = df_export[col].apply(lambda x: "○" if x else "×")
        
        st.write(f"**合計利用者数: {len(df_export)}人**")
        st.dataframe(df_export, use_container_width=True, hide_index=True)
        
        # CSV ダウンロード
        csv_data = df_export.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 CSVでダウンロード",
            data=csv_data,
            file_name=f"user_management_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
        
        # Excel ダウンロード（必要に応じて）
        try:
            import openpyxl
            with pd.ExcelWriter(f'/tmp/user_management_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx', engine='openpyxl') as writer:
                df_export.to_excel(writer, index=False, sheet_name='利用者一覧')
                
                # スタイル設定
                workbook = writer.book
                worksheet = writer.sheets['利用者一覧']
                
                # 列幅自動調整
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            with open(f'/tmp/user_management_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx', 'rb') as f:
                excel_data = f.read()
            
            st.download_button(
                label="📊 Excelでダウンロード",
                data=excel_data,
                file_name=f"user_management_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except:
            st.info("💡 Excelは CSV で代替してください")

# フッター
st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ 情報")
conn = sqlite3.connect('user_management.db')
c = conn.cursor()
c.execute("SELECT COUNT(*) FROM users")
total_users = c.fetchone()[0]
conn.close()
st.sidebar.metric("登録利用者数", f"{total_users}人")
