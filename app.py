python
import io
import fitz  # PyMuPDF
import numpy as np
import streamlit as st
from PIL import Image

# -------------------------------------------------------------
# 페이지 기본 설정
# -------------------------------------------------------------
st.set_page_config(
    page_title="수학을 집어 삼키다 - 시험지 변환기",
    page_icon="📐",
    layout="centered",
)

st.title("📐 수학을 집어 삼키다")
st.subheader("기출문제 시험지 학원 양식 자동 변환기")
st.caption("외부 기출문제 PDF를 우리 학원 전용 시험지로 1초 만에 깔끔하게 변환합니다.")

# -------------------------------------------------------------
# 사이드바: 학원 정보 및 시험 정보 입력
# -------------------------------------------------------------
with st.sidebar:
    st.header("🏫 학원 정보 설정")
    academy_name = st.text_input("학원명", value="수학을 집어 삼키다")
    academy_phone = st.text_input("학원 연락처", value="052.294.2121")

    st.markdown("---")
    st.header("📝 시험 타이틀 설정")
    exam_sub = st.text_input(
        "상단 소제목", value="2026 중1 2학기 기말고사 대비 · 학교기출"
    )
    exam_title = st.text_input("메인 시험명", value="2025년 달천중 1-2 기말")

    st.markdown("---")
    st.header("⚙️ 추가 보조 옵션")
    enable_red_filter = st.checkbox(
        "🔴 빨간펜 채점 흔적 자동 제거 (선택)",
        value=False,
        help="학생이 빨간색 볼펜/색연필로 채점한 흔적이 있을 때만 체크하세요.",
    )


# -------------------------------------------------------------
# 빨간펜 제거 함수 (보조 옵션용)
# -------------------------------------------------------------
def remove_red_ink(pix):
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.array(img).astype(np.float32)

    # 붉은색 계열 픽셀 감지: R이 높고 G, B가 상대적으로 낮은 픽셀
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    red_mask = (r > 130) & (r > g * 1.35) & (r > b * 1.35)

    # 붉은 픽셀을 흰색(255, 255, 255)으로 치환
    arr[red_mask] = [255, 255, 255]
    clean_img = Image.fromarray(arr.astype(np.uint8))

    img_byte = io.BytesIO()
    clean_img.save(img_byte, format="PNG")
    return img_byte.getvalue()


# -------------------------------------------------------------
# 메인 변환 로직
# -------------------------------------------------------------
def transform_pdf(
    pdf_bytes, academy, phone, sub_title, main_title, clean_red=False
):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    total_pages = len(doc)

    for page_num in range(total_pages):
        page = doc[page_num]
        rect = page.rect  # 페이지 크기 (A4 기준 가로: 595, 세로: 842 pt)

        # 1. 빨간펜 제거 옵션이 켜져 있는 경우 페이지 래스터화 후 필터링
        if clean_red:
            pix = page.get_pixmap(dpi=200)
            clean_png_bytes = remove_red_ink(pix)
            # 페이지 내용을 흰색으로 덮은 뒤 클린 이미지 삽입
            page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
            page.insert_image(rect, stream=clean_png_bytes)

        # 2. 상단 헤더 마스킹 (기존 타 학원 로고 및 문구 지우기)
        # 상단 0 ~ 58pt 영역을 완벽한 흰색 사각형으로 가림
        header_mask_rect = fitz.Rect(0, 0, rect.width, 58)
        page.draw_rect(
            header_mask_rect, color=(1, 1, 1), fill=(1, 1, 1), overlay=True
        )

        # 3. 하단 푸터 마스킹 (기존 출처 영역 지우기)
        # 하단 영역을 흰색으로 가림
        footer_mask_rect = fitz.Rect(0, rect.height - 42, rect.width, rect.height)
        page.draw_rect(
            footer_mask_rect, color=(1, 1, 1), fill=(1, 1, 1), overlay=True
        )

        # 4. '수학을 집어 삼키다' 상단 헤더 텍스트 렌더링
        # 학원 로고 및 타이틀
        page.insert_text(
            fitz.Point(36, 26),
            f"{academy}",
            fontsize=13,
            color=(0.1, 0.1, 0.1),
            fontname="helv",
            overlay=True,
        )
        page.insert_text(
            fitz.Point(36, 40),
            f"수학 전문학원  ☎ {phone}",
            fontsize=8.5,
            color=(0.3, 0.3, 0.3),
            fontname="helv",
            overlay=True,
        )

        # 우측 시험명 표시
        right_sub_x = rect.width - 240
        page.insert_text(
            fitz.Point(right_sub_x, 26),
            f"{sub_title}",
            fontsize=8.5,
            color=(0.3, 0.3, 0.3),
            fontname="helv",
            overlay=True,
        )
        page.insert_text(
            fitz.Point(right_sub_x, 40),
            f"{main_title}",
            fontsize=10.5,
            color=(0.1, 0.1, 0.1),
            fontname="helv",
            overlay=True,
        )

        # 상단 구분선
        page.draw_line(
            fitz.Point(36, 48),
            fitz.Point(rect.width - 36, 48),
            color=(0.8, 0.8, 0.8),
            width=0.8,
            overlay=True,
        )

        # 5. 하단 저작권 띠지 렌더링
        # 하단 구분선
        page.draw_line(
            fitz.Point(36, rect.height - 30),
            fitz.Point(rect.width - 36, rect.height - 30),
            color=(0.8, 0.8, 0.8),
            width=0.8,
            overlay=True,
        )

        # 하단 좌측 저작권 문구
        page.insert_text(
            fitz.Point(36, rect.height - 18),
            f"ⓒ {academy} 학원 · 무단 복제 및 배포 금지",
            fontsize=8,
            color=(0.4, 0.4, 0.4),
            fontname="helv",
            overlay=True,
        )

        # 하단 우측 페이지 번호 & 학원 정보
        page_str = f"{page_num + 1}  {academy} · {phone}"
        page_str_len = len(page_str) * 5.2
        page.insert_text(
            fitz.Point(rect.width - 36 - page_str_len, rect.height - 18),
            page_str,
            fontsize=8,
            color=(0.4, 0.4, 0.4),
            fontname="helv",
            overlay=True,
        )

    out_bytes = doc.write()
    doc.close()
    return out_bytes


# -------------------------------------------------------------
# 파일 업로드 UI
# -------------------------------------------------------------
uploaded_file = st.file_uploader(
    "변환할 기출문제 PDF 파일을 올려주세요", type=["pdf"]
)

if uploaded_file is not None:
    st.success(f"📄 파일 업로드 완료: {uploaded_file.name}")

    if st.button("🚀 '수학을 집어 삼키다' 양식으로 즉시 변환", type="primary"):
        with st.spinner("1초 만에 학원 전용 시험지로 변환하는 중..."):
            input_bytes = uploaded_file.read()
            result_pdf = transform_pdf(
                input_bytes,
                academy_name,
                academy_phone,
                exam_sub,
                exam_title,
                enable_red_filter,
            )

        st.success("✨ 변환이 완료되었습니다!")

        out_name = f"{exam_title}_{academy_name}.pdf".replace(" ", "_")
        st.download_button(
            label="📥 변환된 학원 전용 시험지 다운로드",
            data=result_pdf,
            file_name=out_name,
            mime="application/pdf",
        )
