import streamlit as st
import saiban_logic as システム

# ページ設定
st.set_page_config(page_title="訴訟管理システム", layout="wide", initial_sidebar_state="expanded")
st.markdown(システム.CSS_CODE, unsafe_allow_html=True)
st.title("🗂️ 訴訟構造管理システム")

# データ読み込み
システム.初期化()

# --- サイドバー ---
with st.sidebar:
    st.markdown("### 📝 新規主張登録")
    
    if len(st.session_state.議論データ) > 1:
        if st.button("↩️ 直前の入力を削除", type="secondary"):
            st.session_state.議論データ.pop()
            st.rerun()

    データ一覧 = st.session_state.議論データ
    選択肢 = {d["管理番号"]: f"管理No.{d['管理番号']} [{d['当事者']}] {d['性質']}" for d in データ一覧}
    選択された親番号 = st.selectbox("接続先", 選択肢.keys(), format_func=lambda x: 選択肢[x])
    
    親データ = next(d for d in データ一覧 if d["管理番号"] == 選択された親番号)
    初期位置 = 1 if 親データ["当事者"] == "原告" else 0
    
    st.markdown("---")
    
    当事者 = st.radio("当事者", ["原告", "被告", "裁判所"], index=初期位置, horizontal=True)
    性質 = st.selectbox("主張の性質", list(システム.TYPE_CONFIG.keys()))
    内容 = st.text_area("主張要旨", height=100)
    
    st.caption("📎 **立証資料**")
    証拠あり = st.checkbox("証拠・疎明資料あり")
    証拠 = st.text_input("証拠の名称") if 証拠あり else ""
    メモ = st.text_input("備考・メモ")
    
    if st.button("システムに登録", type="primary", use_container_width=True):
        if 内容:
            システム.データ登録(当事者, 性質, 内容, 選択された親番号, 証拠, メモ)
            st.rerun()

    # --- 復活: データ管理エリア ---
    st.markdown("---")
    st.markdown("### 💾 データ管理")
    
    json_str = システム.データエクスポート()
    st.download_button(
        label="現在のデータを保存 (JSON)",
        data=json_str,
        file_name="saiban_record.json",
        mime="application/json"
    )
    
    アップロードファイル = st.file_uploader("過去のデータを復元", type=["json"])
    if アップロードファイル is not None:
        if st.button("データを読み込む"):
            if システム.データインポート(アップロードファイル):
                st.success("復元しました")
                st.rerun()
            else:
                st.error("ファイル形式エラー")

# --- メイン画面 ---

タブ1, タブ2 = st.tabs(["📄 リスト表示", "📊 ブロックダイアグラム"])

with タブ1:
    def ツリー表示(親番号, 表示エリア):
        子データ一覧 = [d for d in st.session_state.議論データ if d["親番号"] == 親番号]
        for データ in 子データ一覧:
            with 表示エリア:
                st.markdown(システム.カードHTML生成(データ), unsafe_allow_html=True)
                if any(d["親番号"] == データ["管理番号"] for d in st.session_state.議論データ):
                    インデント枠 = st.container()
                    with インデント枠:
                        st.markdown('<div class="tree-line">', unsafe_allow_html=True)
                        ツリー表示(データ["管理番号"], インデント枠)
                        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(システム.カードHTML生成(st.session_state.議論データ[0]), unsafe_allow_html=True)
    メイン枠 = st.container()
    with メイン枠:
        st.markdown('<div class="tree-line">', unsafe_allow_html=True)
        ツリー表示(0, メイン枠)
        st.markdown('</div>', unsafe_allow_html=True)

with タブ2:
    st.caption("攻撃防御構造図（自動生成）")
    try:
        図 = システム.ダイアグラム生成()
        st.graphviz_chart(図, use_container_width=True)
    except Exception as e:
        st.error("図の生成エラー: graphvizがインストールされているか確認してください")
