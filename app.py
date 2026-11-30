import os
import fitz
from PIL import Image
import streamlit as st

st.set_page_config(page_title="수학을 집어 삼키다", page_icon="📐", layout="centered", initial_sidebar_state="collapsed")

custom_css = """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
html, body, [class*="css"] { font-family: 'Pretendard', -apple-system, sans-serif; }
.stApp { background-color: #F8FAFC; }
.main-card { background:#fff; border-radius:20px; padding:24px 20px; box-shadow:0 4px 20px rgba(0,0,0,.05); border:1px solid #E2E8F0; margin-bottom:20px; }
.header-box { text-align:center; padding:15px 0 20px; }
.stButton > button { width:100%; border-radius:14px; font-weight:700; font-size:1.15rem; padding:14px 20px; background:linear-gradient(135deg,#1E40AF 0%,#3B82F6 100%); color:#fff; border:none; box-shadow:0 4px 12px rgba(37,99,235,.25); }
.stDownloadButton > button { width:100%; border-radius:14px; font-weight:700; font-size:1.15rem; padding:14px 20px; background:linear-gradient(135deg,#059669 0%,#10B981 100%); color:#fff; border:none; box-shadow:0 4px 12px rgba(16,185,129,.25); }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.markdown('<div class="header-box">', unsafe_allow_html=True)
if os.path.exists("logo.png"):
    left, center, right = st.columns([1, 2, 1])
    with center:
        st.image("logo.png", width=120)
st.title("수학을 집어 삼키다")
st.caption("기출문제 시험지 학원 공식 양식 자동 변환기")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="main-card">', unsafe_allow_html=True)
st.markdown("#### 📄 시험지 파일 올리기")
st.caption("외부 기출문제 PDF를 올리면 학원 양식으로 자동 변환됩니다.")
uploaded_file = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
auto_title = ""
if uploaded_file:
    raw_name = uploaded_file.name
    auto_title = raw_name[:-4] if raw_name.lower().endswith(".pdf") else raw_name
with st.expander("⚙️ 세부 옵션 설정 (기본값 추천)"):
    exam_sub = st.text_input("우측 상단 표기 문구", auto_title if auto_title else "기말고사 대비 · 학교기출")
    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        add_watermark = st.checkbox("🛡️ 학원 공식 워터마크", value=True)
    with col_opt2:
        remove_old_watermark = st.checkbox("🧹 기존 워터마크 삭제", value=True)
st.markdown('</div>', unsafe_allow_html=True)

if uploaded_file and st.button("🚀 학원 전용 양식으로 즉시 변환", type="primary"):
    with st.spinner("학원 로고와 워터마크를 입히는 중..."):
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        logo_path, wm_path = "logo.png", "watermark.png"
        final_exam_title = exam_sub if exam_sub else auto_title
        for i, page in enumerate(doc):
            r = page.rect
            scale = 1.3 if r.height > 1000 else 1.0
            if remove_old_watermark:
                for img in page.get_images(full=True):
                    try:
                        page.delete_image(img[0])
                    except Exception:
                        pass
            if add_watermark and os.path.exists(wm_path):
                wm_size = 420 * scale
                wm_rect = fitz.Rect((r.width-wm_size)/2, (r.height-wm_size)/2, (r.width+wm_size)/2, (r.height+wm_size)/2)
                page.insert_image(wm_rect, filename=wm_path, overlay=False)
            top_mask_h = 105 * scale if r.height > 1000 else 70
            bottom_mask_h = 100 * scale if r.height > 1000 else 55
            page.draw_rect(fitz.Rect(0, 0, r.width, top_mask_h), color=(1,1,1), fill=(1,1,1), overlay=True)
            page.draw_rect(fitz.Rect(0, r.height-bottom_mask_h, r.width, r.height), color=(1,1,1), fill=(1,1,1), overlay=True)
            if os.path.exists(logo_path):
                logo_size = 50 * scale
                logo_rect = fitz.Rect(36*scale, 18*scale, 36*scale+logo_size, 18*scale+logo_size)
                page.insert_image(logo_rect, filename=logo_path, overlay=True)
                page.insert_text(fitz.Point(36*scale+logo_size+12*scale, 36*scale), "수학을 집어 삼키다", fontsize=15*scale, color=(.1,.1,.1), overlay=True)
                page.insert_text(fitz.Point(36*scale+logo_size+12*scale, 54*scale), "수학 전문학원 ☎ 052.294.2121", fontsize=9.5*scale, color=(.35,.35,.35), overlay=True)
            right_x = r.width - 300*scale
            page.insert_text(fitz.Point(right_x, 48*scale), final_exam_title, fontsize=11*scale, color=(.2,.2,.2), overlay=True)
            page.draw_line(fitz.Point(36*scale,74*scale), fitz.Point(r.width-36*scale,74*scale), color=(.8,.8,.8), width=1.0, overlay=True)
            page.draw_line(fitz.Point(36*scale,r.height-45*scale), fitz.Point(r.width-36*scale,r.height-45*scale), color=(.8,.8,.8), width=1.0, overlay=True)
            page.insert_text(fitz.Point(36*scale,r.height-26*scale), "ⓒ 수학을 집어 삼키다 학원 · 무단 복제 및 배포 금지", fontsize=9.5*scale, color=(.4,.4,.4), overlay=True)
            page.insert_text(fitz.Point(r.width-220*scale,r.height-26*scale), str(i+1)+"   수학을 집어 삼키다 · 052.294.2121", fontsize=9.5*scale, color=(.4,.4,.4), overlay=True)
        pix = doc[0].get_pixmap(dpi=150)
        preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        out_pdf = doc.write()
        doc.close()
    st.success("✨ 변환이 완료되었습니다!")
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.markdown("#### 👁️ 변환 결과 1페이지 미리보기")
    st.image(preview_img, caption="1페이지 변환 결과 (공식 로고 및 워터마크 적용)")
    clean_name = final_exam_title.replace(" ", "_").replace("·", "_") + "_수학을집어삼키다.pdf"
    st.download_button(label="📥 " + clean_name + " 다운로드", data=out_pdf, file_name=clean_name, mime="application/pdf", type="primary")
    st.markdown('</div>', unsafe_allow_html=True)
