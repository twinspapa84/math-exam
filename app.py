import os
import urllib.request
import fitz  # PyMuPDF
from PIL import Image
import streamlit as st

st.set_page_config(page_title="수학을 집어 삼키다", page_icon="📐")

st.title("📐 수학을 집어 삼키다")
st.caption("기출문제 시험지 학원 양식 자동 변환기")


# 한글 폰트(나눔고딕) 다운로드
@st.cache_resource
def get_korean_font():
  font_path = "NanumGothic.ttf"
  if not os.path.exists(font_path):
    url = "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Bold.ttf"
    urllib.request.urlretrieve(url, font_path)
  return font_path


font_path = get_korean_font()

# -------------------------------------------------------------
# 1. 메인 화면 입력창
# -------------------------------------------------------------
st.markdown("#### 📝 시험 정보 입력")
col1, col2 = st.columns(2)
with col1:
  exam_sub = st.text_input(
      "상단 소제목", "2026 중1 2학기 기말고사 대비 · 학교기출"
  )
with col2:
  exam_title = st.text_input("메인 시험명", "2025년 신정중 1-2 기말")

with st.expander("🏫 학원 정보 변경 (필요 시 수정)"):
  academy = st.text_input("학원명", "수학을 집어 삼키다")
  phone = st.text_input("학원 연락처", "052.294.2121")

# -------------------------------------------------------------
# 2. 파일 업로드
# -------------------------------------------------------------
st.markdown("#### 📄 시험지 파일 올리기")
uploaded_file = st.file_uploader("PDF 파일을 선택하세요", type=["pdf"])

if uploaded_file and st.button(
    "🚀 '수학을 집어 삼키다' 양식으로 즉시 변환", type="primary"
):
  with st.spinner("기존 로고 지우고 학원 양식 입히는 중..."):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")

    for i, page in enumerate(doc):
      r = page.rect

      # B4 등 큰 규격은 105pt, A4는 68pt 마스킹
      top_mask_h = 105 if r.height > 1000 else 68
      bottom_mask_h = 130 if r.height > 1000 else 60

      # 1. 상단 / 하단 마스킹
      page.draw_rect(
          fitz.Rect(0, 0, r.width, top_mask_h),
          color=(1, 1, 1),
          fill=(1, 1, 1),
          overlay=True,
      )
      page.draw_rect(
          fitz.Rect(0, r.height - bottom_mask_h, r.width, r.height),
          color=(1, 1, 1),
          fill=(1, 1, 1),
          overlay=True,
      )

      # 2. 상단 헤더 텍스트
      scale = 1.3 if r.height > 1000 else 1.0
      page.insert_text(
          fitz.Point(36 * scale, 32 * scale),
          academy,
          fontsize=14 * scale,
          fontfile=font_path,
          color=(0.1, 0.1, 0.1),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(36 * scale, 50 * scale),
          f"수학 전문학원  ☎ {phone}",
          fontsize=9 * scale,
          fontfile=font_path,
          color=(0.35, 0.35, 0.35),
          overlay=True,
      )

      # 우측 시험명
      right_x = r.width - (280 * scale)
      page.insert_text(
          fitz.Point(right_x, 32 * scale),
          exam_sub,
          fontsize=9 * scale,
          fontfile=font_path,
          color=(0.35, 0.35, 0.35),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(right_x, 50 * scale),
          exam_title,
          fontsize=12 * scale,
          fontfile=font_path,
          color=(0.1, 0.1, 0.1),
          overlay=True,
      )

      # 구분선
      page.draw_line(
          fitz.Point(36 * scale, 60 * scale),
          fitz.Point(r.width - (36 * scale), 60 * scale),
          color=(0.8, 0.8, 0.8),
          width=1.0,
          overlay=True,
      )

      # 3. 하단 저작권 띠지
      page.draw_line(
          fitz.Point(36 * scale, r.height - (45 * scale)),
          fitz.Point(r.width - (36 * scale), r.height - (45 * scale)),
          color=(0.8, 0.8, 0.8),
          width=1.0,
          overlay=True,
      )
      page.insert_text(
          fitz.Point(36 * scale, r.height - (26 * scale)),
          f"ⓒ {academy} 학원 · 무단 복제 및 배포 금지",
          fontsize=9 * scale,
          fontfile=font_path,
          color=(0.4, 0.4, 0.4),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(r.width - (220 * scale), r.height - (26 * scale)),
          f"{i+1}   {academy} · {phone}",
          fontsize=9 * scale,
          fontfile=font_path,
          color=(0.4, 0.4, 0.4),
          overlay=True,
      )

    # 4. 실시간 미리보기용 1페이지 이미지
    pix = doc[0].get_pixmap(dpi=150)
    preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    out_pdf = doc.write()
    doc.close()

  st.success("✨ 변환이 완료되었습니다!")

  # 1페이지 화면 미리보기 표시
  st.markdown("#### 👁️ 변환 결과 1페이지 미리보기")
  st.image(preview_img, caption="1페이지 미리보기")

  # 다운로드 버튼
  clean_name = f"{exam_title}_{academy}.pdf".replace(" ", "_")
  st.download_button(
      label=f"📥 {clean_name} 다운로드",
      data=out_pdf,
      file_name=clean_name,
      mime="application/pdf",
      type="primary",
  )
