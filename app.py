aimport os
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
import os
import urllib.request
import fitz  # PyMuPDF
from PIL import Image
import streamlit as st

st.set_page_config(page_title="수학을 집어 삼키다", page_icon="📐")

st.title("📐 수학을 집어 삼키다")
st.caption("기출문제 시험지 학원 전용 양식 자동 변환기")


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
# 1. 메인 화면 설정
# -------------------------------------------------------------
st.markdown("#### 📝 시험 및 학원 정보")
col1, col2 = st.columns(2)
with col1:
  exam_sub = st.text_input(
      "상단 표기", "2025년 강남중 2-2 기말고사 · 학교기출"
  )
with col2:
  academy_right = st.text_input("우측 학원명", "수학을 집어 삼키다")

col_opt1, col_opt2 = st.columns(2)
with col_opt1:
  add_academy_watermark = st.checkbox(
      "🛡️ '수학을 집어 삼키다' 배경 워터마크 넣기", value=True
  )
with col_opt2:
  remove_old_watermark = st.checkbox(
      "🧹 기존 타 학원 워터마크 지우기", value=True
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
  with st.spinner("학원 로고와 워터마크를 입히는 중..."):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")

    for i, page in enumerate(doc):
      r = page.rect
      scale = 1.3 if r.height > 1000 else 1.0

      # 1. 기존 워터마크 이미지 객체 제거 (옵션 선택 시)
      if remove_old_watermark:
        for img in page.get_images(full=True):
          try:
            page.delete_image(img[0])
          except Exception:
            pass

      # 2. 우리 학원 배경 워터마크 삽입 (중앙에 연한 회색으로 글씨 뒤편 배치)
      if add_academy_watermark:
        wm_text = academy
        wm_font_size = 42 * scale
        # 대략적인 중앙 좌표 계산
        wm_x = (r.width / 2) - (len(wm_text) * wm_font_size * 0.45)
        wm_y = r.height / 2
        page.insert_text(
            fitz.Point(wm_x, wm_y),
            wm_text,
            fontsize=wm_font_size,
            fontfile=font_path,
            color=(0.91, 0.91, 0.91),  # 아주 연한 회색
            overlay=False,  # 문제 글씨 뒤편에 배치
        )

      # 3. 상단 / 하단 기존 영역 마스킹 (깨끗한 흰색 덮기)
      top_mask_h = 105 * scale if r.height > 1000 else 70
      bottom_mask_h = 100 * scale if r.height > 1000 else 55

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

      # 4. 상단 좌측: 학원 로고 및 연락처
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

      # 5. 상단 우측: 시험 정보 및 학원명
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

      # 상단 가로 구분선
      page.draw_line(
          fitz.Point(36 * scale, 65 * scale),
          fitz.Point(r.width - (36 * scale), 65 * scale),
          color=(0.8, 0.8, 0.8),
          width=1.0,
          overlay=True,
      )

      # 6. 하단 저작권 띠지 & 구분선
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

    # 1페이지 미리보기 생성
    pix = doc[0].get_pixmap(dpi=150)
    preview_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    out_pdf = doc.write()
    doc.close()

  st.success("✨ 변환이 완료되었습니다!")

  # 1페이지 화면 미리보기
  st.markdown("#### 👁️ 변환 결과 1페이지 미리보기")
  st.image(
      preview_img, caption="1페이지 변환 결과 (학원 로고 및 배경 워터마크 적용)"
  )

  # 다운로드 버튼
  clean_name = f"{exam_sub}_{academy}.pdf".replace(" ", "_").replace("·", "_")
  st.download_button(
      label=f"📥 {clean_name} 다운로드",
      data=out_pdf,
      file_name=clean_name,
      mime="application/pdf",
      type="primary",
  )
