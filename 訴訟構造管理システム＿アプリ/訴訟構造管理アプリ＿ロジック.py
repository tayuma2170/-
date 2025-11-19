import streamlit as st
import graphviz
import json

# --- 内部設定変数 ---
TYPE_CONFIG = {
    "請求原因": {"色": "#0d6efd", "アイコン": "🎯", "形": "box"}, 
    "抗弁":    {"色": "#dc3545", "アイコン": "🛡️", "形": "box"}, 
    "再抗弁":  {"色": "#6f42c1", "アイコン": "⚔️", "形": "box"}, 
    "否認":    {"色": "#fd7e14", "アイコン": "✋", "形": "ellipse"},
    "不知":    {"色": "#6c757d", "アイコン": "❓", "形": "ellipse"}
}

# CSSスタイル定義
CSS_CODE = """
<style>
    #MainMenu {visibility: hidden;}
    .stDeployButton {display:none;}
    footer {visibility: hidden;}
    .stApp { background-color: #f0f2f6; }
    
    .shucho-card {
        background-color: white;
        border-radius: 6px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-left-width: 6px;
        border-left-style: solid;
    }
    .shoko-area {
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid #eee;
        color: #2e7d32;
        font-size: 0.95em;
    }
    .shurui-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.75em;
        font-weight: bold;
        color: white;
        margin-right: 10px;
    }
    .tree-line {
        border-left: 2px solid #cbd5e1;
        margin-left: 24px;
        padding-left: 24px;
    }
    .speaker-name { font-weight: bold; font-size: 1.05em; margin-right: 10px; color: #1e293b; }
    .kanri-bango { color: #94a3b8; font-size: 0.8em; float: right; font-family: sans-serif; }
</style>
"""

# --- ロジック関数 ---

def 初期化():
    if "議論データ" not in st.session_state:
        st.session_state.議論データ = [{
            "管理番号": 0, 
            "当事者": "原告", 
            "性質": "請求原因", 
            "主張内容": "被告は原告に対し、貸金100万円を返還せよ", 
            "階層": 0,
            "親番号": None,
            "証拠": "金銭消費貸借契約書 (甲第1号証)",
            "メモ": "訴状記載の請求の趣旨"
        }]

def データ登録(当事者, 性質, 内容, 親番号, 証拠, メモ):
    親データ = next(d for d in st.session_state.議論データ if d["管理番号"] == 親番号)
    新規データ = {
        "管理番号": len(st.session_state.議論データ),
        "当事者": 当事者,
        "性質": 性質, 
        "主張内容": 内容, 
        "階層": 親データ["階層"] + 1,
        "親番号": 親番号,
        "証拠": 証拠,
        "メモ": メモ
    }
    st.session_state.議論データ.append(新規データ)

def カードHTML生成(データ):
    設定 = TYPE_CONFIG.get(データ['性質'], {"色": "#333", "アイコン": "📄"})
    枠線の色 = 設定["色"]
    
    証拠HTML = ""
    if データ.get("証拠"):
        証拠HTML = f"""
        <div class="shoko-area">
            <strong>📎 証拠：</strong>{データ['証拠']}
        </div>
        """

    return f"""
    <div class="shucho-card" style="border-left-color: {枠線の色};">
        <div style="display:flex; align-items:center; margin-bottom: 8px;">
            <span class="shurui-badge" style="background-color: {枠線の色};">
                {設定['アイコン']} {データ['性質']}
            </span>
            <span class="speaker-name">{データ['当事者']}</span>
            <div style="flex-grow:1;"></div>
            <span class="kanri-bango">管理No.{データ['管理番号']}</span>
        </div>
        <div style="font-size: 1.05em; line-height: 1.6; color:#334155;">
            {データ['主張内容']}
        </div>
        {証拠HTML}
    </div>
    """

# --- 機能: ダイアグラム生成 ---
def ダイアグラム生成():
    dot = graphviz.Digraph(comment='Legal Structure')
    dot.attr(rankdir='TB')
    dot.attr('node', fontname='sans-serif')
    
    for データ in st.session_state.議論データ:
        設定 = TYPE_CONFIG.get(データ['性質'], {"色": "black", "形": "box"})
        要約 = データ['主張内容'][:15] + "..." if len(データ['主張内容']) > 15 else データ['主張内容']
        ラベル = f"No.{データ['管理番号']} {データ['性質']}\n({データ['当事者']})\n\n{要約}"
        ペンスタイル = "bold" if データ.get("証拠") else "solid"
        
        dot.node(str(データ['管理番号']), label=ラベル, 
                 color=設定['色'], shape=設定.get('形', 'box'), 
                 style=ペンスタイル, penwidth="2.0")
        
        if データ['親番号'] is not None:
            dot.edge(str(データ['親番号']), str(データ['管理番号']))
    return dot

# --- 機能: 保存と読込 ---
def データエクスポート():
    return json.dumps(st.session_state.議論データ, ensure_ascii=False, indent=2)

def データインポート(uploaded_file):
    try:
        data = json.load(uploaded_file)
        st.session_state.議論データ = data
        return True
    except Exception:
        return False
