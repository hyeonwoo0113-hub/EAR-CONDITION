import streamlit as st
import pandas as pd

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

# 2. [전자전기] 볼륨(%) → 예상 소리 크기(dB) & 배터리 소모량 계산 함수
def calc_db(vol, ep_type):
    db = 40 + (vol * 0.6)
    if "일반 이어폰" in ep_type:
        db += 5  # 주변 소음 때문에 보통 더 크게 들림
    return int(db)

estimated_db = calc_db(volume, earphone_type)

# 볼륨이 높고 오래 쓸수록 전기 에너지(배터리) 소모 증가
battery_use = round((volume / 100) * hours * 15, 1)

# 3. [생명공학] WHO-ITU 기준 데시벨(dB)별 하루 권장 최대 청취 시간 계산 (살짝 강화된 0.8배 기준 적용)
# 기준: 80dB에서 주 40시간(하루 약 5.71시간), 3dB 증가할 때마다 허용 시간 절반으로 감소
def calc_who_daily_safe_hours(db, strict_factor=0.8):
    if db < 80:
        return round(8.0 * strict_factor, 2)  # 80dB 미만 구간에도 동일하게 강화 기준 반영 (최대 6.4시간)
    weekly_hours = 40 * (0.5 ** ((db - 80) / 3))
    daily_hours = (weekly_hours / 7) * strict_factor
    return round(daily_hours, 2)

safe_hours = calc_who_daily_safe_hours(estimated_db)

# 4. [소프트웨어] 결과 출력 및 조건문 판정 (그래프와 동일한 safe_hours 기준)
st.divider()
st.subheader("2️⃣ 분석 결과")

col1, col2, col3 = st.columns(3)
col1.metric("예상 소리 크기", f"{estimated_db} dB")
col2.metric("하루 권장 최대 시간", f"{safe_hours} 시간" if estimated_db >= 80 else f"안전 ({safe_hours}시간+)")
col3.metric("예상 배터리 소모", f"{battery_use}%")

# 조건문에 따른 안전 / 주의 / 위험 메시지 출력
if hours <= safe_hours:
    st.success("✅ **안전!** 보수적으로 잡은 WHO 권장 기준 안에 들어와 귀가 편안한 수준이에요.")
elif hours <= safe_hours * 1.375:  # 원래 권장 시간의 약 1.1배 수준 (0.8 * 1.375 = 1.1)
    st.warning("⚠️ **주의!** 권장 시간에 거의 다다랐거나 조금 넘었어요. 지금 **최소 15분**은 이어폰을 빼고 쉬어주세요.")
else:
    st.error("🚨 **위험!** 귀 안의 청각 세포가 매우 피로한 상태예요! 볼륨을 **60% 이하**로 낮추고 당장 휴식하세요.")

# 5. [소프트웨어] 볼륨별 권장 안전 시간 선 그래프 (10% 간격, 위 안전도 기준과 동일 적용)
st.divider()
st.subheader("3️⃣ 한눈에 보는 볼륨별 안전 청취 시간 (시간)")

volumes = list(range(10, 101, 10))  # 10%, 20%, ..., 100%
safe_times = [calc_who_daily_safe_hours(calc_db(v, earphone_type)) for v in volumes]

# X축 정렬이 흐트러지지 않도록 문자열 대신 숫자 볼륨(%)을 인덱스로 사용
chart_df = pd.DataFrame(
    {"하루 권장 안전 시간 (시간)": safe_times},
    index=pd.Index(volumes, name="평소 이어폰 볼륨 (%)")
)
st.line_chart(chart_df)

# 하단 간단 팁
st.info(
    "💡 **알고 계셨나요?** WHO(세계보건기구)는 **80dB 이하에서 주 40시간(하루 약 5.7시간)** 이내로 듣는 것을 권장하며, "
    "볼륨은 최대의 **60% 이하**로 유지할 것을 안내합니다. (이 앱은 귀 건강 보호를 위해 기존 권장 시간보다 **20% 더 여유를 둔 보수적 기준**을 적용하고 있습니다.)"
)
