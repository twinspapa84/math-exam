import os
import fitz
from PIL import Image
import streamlit as st

st.set_page_config(page_title="수학을 집어 삼키다", page_icon="📐")

st.title("📐 수학을 집어 삼키다")
st.caption("기출문제 시험지 학원 공식 양식 자동 변환기")

st.markdown("#### 📝 시험 정보 입력")
exam_sub = st.text_input("우측 상단 시험명", "2025년 강남중 2-2 기말고사 · 학교기출")

col_opt1, col_opt2 = st.columns(2)
with col_opt1:
    add_watermark = st.checkbox("🛡️ 공식 원형 워터마크 넣기", value=True)
with col_opt2:
    remove_old_watermark = st.checkbox("🧹 기존 타 학원 워터마크 지우기", value=True)

st.markdown("#### 📄 시험지 파일 올리기")
uploaded_file = st.file_uploader("PDF 파일을 선택하세요", type=["pdf"])

if uploaded_file and st.button("🚀 '수학을 집어 삼키다' 양식으로 변환하기", type="primary"):
    with st.spinner("공식 학원 로고와 워터마크를 입히는 중..."):
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        logo_path = "logo.png"
        wm_path = "watermark.png"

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
                exam_sub,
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
    st.markdown("#### 👁️ 변환 결과 1페이지 미리보기")
    st.image(preview_img, caption="1페이지 변환 결과 (공식 원형 로고 및 배경 워터마크 적용)")

    clean_name = exam_sub.replace(" ", "_").replace("·", "_") + "_수학을집어삼키다.pdf"
    st.download_button(
        label="📥 " + clean_name + " 다운로드",
        data=out_pdf,
        file_name=clean_name,
        mime="application/pdf",
        type="primary",
    )
