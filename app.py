import streamlit as st

# 페이지 기본 설정 (탭 제목, 아이콘)
st.set_page_config(page_title="귀 지킴이 사운드 매니저", page_icon="🎧")

st.title("🎧 내 이어폰 & 귀 수명 지키기")
st.write("평소 이어폰 볼륨과 사용 시간을 입력하면 **귀 건강 상태**와 **배터리 소모량**을 알려드려요!")

st.divider()

# 1. [입력] 사용자 정보 받기
st.subheader("1️⃣ 나의 이어폰 사용 습관 입력")

col_in1, col_in2 = st.columns(2)
with col_in1:
    volume = st.slider("평소 이어폰 볼륨 (%)", min_value=10, max_value=100, value=60, step=5)
    earphone_type = st.selectbox(
        "사용하는 이어폰 종류",
        ["노이즈 캔슬링 (주변 소음 차단)", "일반 이어폰 (오픈형/유선)"]
    )
with col_in2:
    hours = st.slider("하루 이어폰 사용 시간 (시간)", min_value=0.5, max_value=8.0, value=2.0, step=0.5)

# 2. [전자전기] 볼륨(%) → 예상 소리 크기(dB) & 배터리 소모량 계산
# (볼륨 10% ≈ 46dB, 100% ≈ 100dB로 가정한 간단한 계산식)
estimated_db = int(40 + (volume * 0.6))
if "일반 이어폰" in earphone_type:
    estimated_db += 5  # 주변 소음 때문에 보통 더 크게 들림

# 볼륨이 높고 오래 쓸수록 전기 에너지(배터리) 소모 증가
battery_use = round((volume / 100) * hours * 15, 1)

# 3. [생명공학] 데시벨(dB)별 하루 권장 최대 청취 시간 계산
if estimated_db <= 70:
    safe_hours = 8.0
elif estimated_db <= 85:
    safe_hours = 4.0
elif estimated_db <= 95:
    safe_hours = 1.0
else:
    safe_hours = 0.25  # 15분

# 4. [소프트웨어] 결과 출력 및 조건문 판정
st.divider()
st.subheader("2️⃣ 분석 결과")

col1, col2, col3 = st.columns(3)
col1.metric("예상 소리 크기", f"{estimated_db} dB")
col2.metric("하루 권장 최대 시간", f"{safe_hours} 시간")
col3.metric("예상 배터리 소모", f"{battery_use}%")

# 조건문에 따른 안전 / 주의 / 위험 메시지 출력
if hours <= safe_hours:
    st.success("✅ **안전!** 지금 습관대로라면 귀가 편안하게 버틸 수 있는 수준이에요.")
elif hours <= safe_hours * 1.5:
    st.warning("⚠️ **주의!** 권장 시간보다 조금 많이 들었어요. 지금 **최소 15분**은 이어폰을 빼고 쉬어주세요.")
else:
    st.error("🚨 **위험!** 귀 안의 청각 세포가 매우 피로한 상태예요! 볼륨을 **50% 이하**로 낮추고 당장 휴식하세요.")

# 5. [소프트웨어] 볼륨별 권장 안전 시간 비교 그래프
st.divider()
st.subheader("3️⃣ 한눈에 보는 볼륨별 안전 청취 시간 (시간)")
chart_data = {
    "50% (70dB)": 8.0,
    "75% (85dB)": 4.0,
    "90% (95dB)": 1.0,
    "100% (100dB)": 0.25,
}
st.bar_chart(chart_data)

# 하단 간단 팁
st.info("💡 **알고 계셨나요?** WHO(세계보건기구)에서는 이어폰 볼륨을 **60% 이하**, 하루 **60분 이하**로 듣는 '60-60 법칙'을 권장합니다.")
