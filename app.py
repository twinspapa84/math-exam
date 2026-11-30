import os
import urllib.request
import fitz  # PyMuPDF
from PIL import Image
import streamlit as st

st.set_page_config(page_title="수학을 집어 삼키다", page_icon="📐")

st.title("📐 수학을 집어 삼키다")
st.caption("기출문제 시험지 학원 양식 자동 변환기")


# 한글 폰트(나눔고딕) 다운로드 및 캐싱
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
      "상단 표기", "2025년 강남중 2-2 기말고사 · 학교기출"
  )
with col2:
  academy_right = st.text_input("우측 학원명", "수학을 집어 삼키다")

col_opt1, col_opt2 = st.columns(2)
with col_opt1:
  remove_watermark = st.checkbox("배경 워터마크 자동 제거", value=True)
with col_opt2:
  clean_first_page_box = st.checkbox(
      "1페이지 대형 타이틀 박스 가리기", value=False
  )

with st.expander("🏫 기본 학원 정보 (필요 시 수정)"):
  academy = st.text_input("학원명", "수학을 집어 삼키다")
  phone = st.text_input("학원 연락처", "052.294.2121")

# -------------------------------------------------------------
# 2. 파일 업로드 및 변환
# -------------------------------------------------------------
st.markdown("#### 📄 시험지 파일 올리기")
uploaded_file = st.file_uploader("PDF 파일을 선택하세요", type=["pdf"])

if uploaded_file and st.button(
    "🚀 '수학을 집어 삼키다' 양식으로 변환하기", type="primary"
):
  with st.spinner("기출문제를 '수학을 집어 삼키다' 양식으로 변환 중..."):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")

    for i, page in enumerate(doc):
      r = page.rect
      scale = 1.3 if r.height > 1000 else 1.0

      # 배경 워터마크 이미지 제거 옵션
      if remove_watermark:
        img_list = page.get_images(full=True)
        for img in img_list:
          xref = img[0]
          try:
            page.delete_image(xref)
          except Exception:
            pass

      # 마스킹 높이 설정
      if i == 0 and clean_first_page_box:
        top_mask_h = 245 * scale if r.height > 1000 else 180
      else:
        top_mask_h = 105 * scale if r.height > 1000 else 70

      bottom_mask_h = 100 * scale if r.height > 1000 else 55

      # 1. 상단 / 하단 기존 영역 마스킹 (깨끗한 흰색 덮기)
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

      # 2. 상단 좌측: 학원 로고 및 연락처
      page.insert_text(
          fitz.Point(36 * scale, 32 * scale),
          academy,
          fontsize=16 * scale,
          fontfile=font_path,
          color=(0.1, 0.1, 0.1),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(36 * scale, 52 * scale),
          f"수학 전문학원 ☎ {phone}",
          fontsize=10 * scale,
          fontfile=font_path,
          color=(0.35, 0.35, 0.35),
          overlay=True,
      )

      # 3. 상단 우측: 시험 정보 및 학원명
      right_x = r.width - (320 * scale)
      page.insert_text(
          fitz.Point(right_x, 32 * scale),
          exam_sub,
          fontsize=10.5 * scale,
          fontfile=font_path,
          color=(0.3, 0.3, 0.3),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(right_x, 52 * scale),
          academy_right,
          fontsize=14 * scale,
          fontfile=font_path,
          color=(0.1, 0.1, 0.1),
          overlay=True,
      )

      # 상단 구분선
      page.draw_line(
          fitz.Point(36 * scale, 65 * scale),
          fitz.Point(r.width - (36 * scale), 65 * scale),
          color=(0.8, 0.8, 0.8),
          width=1.0,
          overlay=True,
      )

      # 4. 하단 저작권 띠지 & 구분선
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
          fontsize=9.5 * scale,
          fontfile=font_path,
          color=(0.4, 0.4, 0.4),
          overlay=True,
      )
      page.insert_text(
          fitz.Point(r.width - (220 * scale), r.height - (26 * scale)),
          f"{i+1}   {academy} · {phone}",
          fontsize=9.5 * scale,
          fontfile=font_path,
          color=(0.4, 0.4, 0.4),
          overlay=True,
      )

    # 실시간 1페이지 미리보기 생성
    pix = doc[0].get_pixmap(dpi=150)
    preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    out_pdf = doc.write()
    doc.close()

  st.success("✨ 변환이 완료되었습니다!")

  # 1페이지 화면 미리보기
  st.markdown("#### 👁️ 변환 결과 1페이지 미리보기")
  st.image(preview_img, caption="1페이지 변환 결과")

  # 다운로드 버튼
  clean_name = f"{exam_sub}_{academy}.pdf".replace(" ", "_").replace("·", "_")
  st.download_button(
      label=f"📥 {clean_name} 다운로드",
      data=out_pdf,
      file_name=clean_name,
      mime="application/pdf",
      type="primary",
  )
