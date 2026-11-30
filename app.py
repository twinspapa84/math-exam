import os
import fitz
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="수학을 집어 삼키다",
    page_icon="📐",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 다크/라이트 모드 무관 100% 또렷한 시인성 보장 커스텀 CSS
custom_css = """
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Pretendard', -apple-system, sans-serif !important;
        background-color: #F8FAFC !important;
        color: #0F172A !important;
    }
    
    /* 모든 텍스트 및 제목 진한 색상 강제 */
    h1, h2, h3, h4, h5, h6, p, span, label, div {
        color: #0F172A !important;
    }
    
    .stCaption, small {
        color: #475569 !important;
        font-size: 0.95rem !important;
    }

    /* 카드 스타일 */
    .main-card {
        background-color: #FFFFFF !important;
        border-radius: 18px !important;
        padding: 24px 20px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.06) !important;
        border: 1px solid #CBD5E1 !important;
        margin-bottom: 20px !important;
    }
    
    .header-box {
        text-align: center !important;
        padding: 10px 0 20px 0 !important;
    }
    
    /* 파일 업로더 영역 시인성 개선 */
    [data-testid="stFileUploader"] {
        background-color: #FFFFFF !important;
        border: 2px dashed #94A3B8 !important;
        border-radius: 14px !important;
        padding: 16px !important;
    }
    [data-testid="stFileUploader"] section {
        background-color: #FFFFFF !important;
    }
    [data-testid="stFileUploader"] * {
        color: #0F172A !important;
    }
    
    /* 변환 버튼 */
    .stButton > button {
        width: 100% !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.15rem !important;
        padding: 14px 20px !important;
        background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3) !important;
    }
    
    /* 다운로드 버튼 */
    .stDownloadButton > button {
        width: 100% !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.15rem !important;
        padding: 14px 20px !important;
        background: linear-gradient(135deg, #059669 0%, #10B981 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3) !important;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# 1. 상단 학원 브랜드 헤더
st.markdown('<div class="header-box">', unsafe_allow_html=True)
if os.path.exists("logo.png"):
    col_l1, col_l2, col_l3 = st.columns([1, 2, 1])
    with col_l2:
        st.image("logo.png", width=120)

st.markdown("<h2 style='text-align: center; margin-top: 10px; font-weight: 800; color: #0F172A;'>수학을 집어 삼키다</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #475569; font-weight: 500;'>기출문제 시험지 학원 공식 양식 자동 변환기</p>", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# 2. 메인 시험지 업로드 카드
st.markdown('<div class="main-card">', unsafe_allow_html=True)
st.markdown("<h4 style='font-weight: 700; margin-bottom: 6px; color: #0F172A;'>📄 시험지 파일 올리기</h4>", unsafe_allow_html=True)
st.caption("외부 기출문제 PDF를 올리면 학원 양식으로 자동 변환됩니다.")
uploaded_file = st.file_uploader("PDF 선택", type=["pdf"], label_visibility="collapsed")

auto_title = ""
if uploaded_file:
    raw_name = uploaded_file.name
    if raw_name.lower().endswith(".pdf"):
        auto_title = raw_name[:-4]
    else:
        auto_title = raw_name

with st.expander("⚙️ 세부 옵션 설정 (기본값 추천)"):
    exam_sub = st.text_input("우측 상단 표기 문구", auto_title if auto_title else "기말고사 대비 · 학교기출")
    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        add_watermark = st.checkbox("🛡️ 학원 공식 워터마크", value=True)
    with col_opt2:
        remove_old_watermark = st.checkbox("🧹 기존 워터마크 삭제", value=True)

st.markdown('</div>', unsafe_allow_html=True)

# 3. 변환 실행
if uploaded_file and st.button("🚀 학원 전용 양식으로 즉시 변환", type="primary"):
    with st.spinner("학원 로고와 워터마크를 입히는 중..."):
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        logo_path = "logo.png"
        wm_path = "watermark.png"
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
                wm_rect = fitz.Rect(
                    (r.width - wm_size) / 2,
                    (r.height - wm_size) / 2,
                    (r.width + wm_size) / 2,
                    (r.height + wm_size) / 2,
                )
                page.insert_image(wm_rect, filename=wm_path, overlay=False)

            top_mask_h = 105 * scale if r.height > 1000 else 70
            bottom_mask_h = 100 * scale if r.height > 1000 else 55

            page.draw_rect(fitz.Rect(0, 0, r.width, top_mask_h), color=(1, 1, 1), fill=(1, 1, 1), overlay=True)
            page.draw_rect(fitz.Rect(0, r.height - bottom_mask_h, r.width, r.height), color=(1, 1, 1), fill=(1, 1, 1), overlay=True)

            if os.path.exists(logo_path):
                logo_size = 50 * scale
                logo_rect = fitz.Rect(36 * scale, 18 * scale, (36 * scale) + logo_size, (18 * scale) + logo_size)
                page.insert_image(logo_rect, filename=logo_path, overlay=True)

                page.insert_text(
                    fitz.Point((36 * scale) + logo_size + (12 * scale), 36 * scale),
                    "수학을 집어 삼키다",
                    fontsize=15 * scale,
                    color=(0.1, 0.1, 0.1),
                    overlay=True,
                )
                page.insert_text(
                    fitz.Point((36 * scale) + logo_size + (12 * scale), 54 * scale),
                    "수학 전문학원 ☎ 052.294.2121",
                    fontsize=9.5 * scale,
                    color=(0.35, 0.35, 0.35),
                    overlay=True,
                )

            right_x = r.width - (300 * scale)
            page.insert_text(
                fitz.Point(right_x, 48 * scale),
                final_exam_title,
                fontsize=11 * scale,
                color=(0.2, 0.2, 0.2),
                overlay=True,
            )

            page.draw_line(
                fitz.Point(36 * scale, 74 * scale),
                fitz.Point(r.width - (36 * scale), 74 * scale),
                color=(0.8, 0.8, 0.8),
                width=1.0,
                overlay=True,
            )

            page.draw_line(
                fitz.Point(36 * scale, r.height - (45 * scale)),
                fitz.Point(r.width - (36 * scale), r.height - (45 * scale)),
                color=(0.8, 0.8, 0.8),
                width=1.0,
                overlay=True,
            )
            page.insert_text(
                fitz.Point(36 * scale, r.height - (26 * scale)),
                "ⓒ 수학을 집어 삼키다 학원 · 무단 복제 및 배포 금지",
                fontsize=9.5 * scale,
                color=(0.4, 0.4, 0.4),
                overlay=True,
            )
            page.insert_text(
                fitz.Point(r.width - (220 * scale), r.height - (26 * scale)),
                str(i + 1) + "   수학을 집어 삼키다 · 052.294.2121",
                fontsize=9.5 * scale,
                color=(0.4, 0.4, 0.4),
                overlay=True,
            )

        pix = doc[0].get_pixmap(dpi=150)
        preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        out_pdf = doc.write()
        doc.close()

    st.success("✨ 변환이 완료되었습니다!")

    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.markdown("<h4 style='font-weight: 700; color: #0F172A;'>👁️ 변환 결과 1페이지 미리보기</h4>", unsafe_allow_html=True)
    st.image(preview_img, caption="1페이지 변환 결과 (공식 로고 및 워터마크 적용)")

    clean_name = final_exam_title.replace(" ", "_").replace("·", "_") + "_수학을집어삼키다.pdf"
    st.download_button(
        label="📥 " + clean_name + " 다운로드",
        data=out_pdf,
        file_name=clean_name,
        mime="application/pdf",
        type="primary",
    )
    st.markdown('</div>', unsafe_allow_html=True)
