import streamlit as st
import requests
import io
import os
from PIL import Image

API_BASE    = os.environ.get("API_BASE", "http://localhost:8000/api/v1")
ANALYZE_URL = f"{API_BASE}/analyze"
EVALUATE_URL = f"{API_BASE}/evaluate"

st.set_page_config(
    page_title="FaceInsight AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=DM+Sans:wght@300;400;500&display=swap');
  html,body,[class*="css"]{ font-family:'DM Sans',sans-serif; background:#0d0d0d; color:#e8e2d9; }
  .main .block-container{ padding-top:2rem; padding-bottom:4rem; max-width:1200px; }
  .hero-title{ font-family:'Cormorant Garamond',serif; font-size:3.8rem; font-weight:300; letter-spacing:.12em; color:#e8e2d9; text-transform:uppercase; line-height:1; margin-bottom:.2rem; }
  .hero-sub{ font-size:.85rem; font-weight:300; letter-spacing:.25em; color:#8a7f72; text-transform:uppercase; margin-bottom:3rem; }
  .thin-rule{ border:none; border-top:1px solid #2a2a2a; margin:2rem 0; }
  .section-label{ font-size:.7rem; font-weight:500; letter-spacing:.3em; text-transform:uppercase; color:#c9b99a; margin-bottom:1rem; margin-top:2rem; }
  .summary-card{ background:#161616; border:1px solid #2a2a2a; border-left:4px solid #c9b99a; padding:1.5rem 2rem; margin:1.5rem 0; font-size:1.05rem; line-height:1.8; color:#d4ccc2; }

  /* ── Zone card ── */
  .zone-card{ background:#111; border:1px solid #222; margin-bottom:1.2rem; overflow:hidden; }
  .zone-header{ display:flex; align-items:center; justify-content:space-between; padding:.9rem 1.4rem; border-bottom:1px solid #1e1e1e; }
  .zone-header-left{ display:flex; align-items:center; gap:12px; }
  .zone-icon{ width:36px; height:36px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:14px; font-weight:600; flex-shrink:0; }
  .icon-high{ background:#2a0f0f; color:#e05050; border:1px solid #5a1a1a; }
  .icon-medium{ background:#2a1f0a; color:#e0a030; border:1px solid #5a3a10; }
  .icon-low{ background:#0a1a2a; color:#4090d0; border:1px solid #103050; }
  .icon-none{ background:#1a1a1a; color:#6a6058; border:1px solid #2a2a2a; }
  .zone-name{ font-family:'Cormorant Garamond',serif; font-size:1.2rem; font-weight:500; color:#e8e2d9; }
  .zone-name-ar{ font-size:.78rem; color:#8a7f72; margin-top:1px; }
  .urgency-badge{ font-size:.62rem; letter-spacing:.15em; text-transform:uppercase; padding:.2rem .7rem; border:1px solid; border-radius:2px; }
  .urgency-high{ color:#e05050; border-color:#5a1a1a; background:#1a0808; }
  .urgency-medium{ color:#e0a030; border-color:#5a3a10; background:#1a1008; }
  .urgency-low{ color:#4090d0; border-color:#103050; background:#080f1a; }
  .zone-concern{ padding:.8rem 1.4rem; font-size:.88rem; color:#9a9188; line-height:1.6; border-bottom:1px solid #1a1a1a; }
  .zone-concern-label{ font-size:.65rem; letter-spacing:.2em; text-transform:uppercase; color:#5a5248; margin-bottom:.3rem; }

  /* ── Treatment rows ── */
  .treatment-row{ display:grid; grid-template-columns:200px 1fr 1fr 1fr; gap:0; border-bottom:1px solid #181818; }
  .treatment-row:last-child{ border-bottom:none; }
  .treatment-cell{ padding:.75rem 1rem; font-size:.83rem; }
  .treatment-cell:not(:last-child){ border-right:1px solid #181818; }
  .t-type{ font-weight:500; color:#e8e2d9; font-size:.88rem; }
  .t-label{ font-size:.62rem; letter-spacing:.15em; text-transform:uppercase; color:#5a5248; margin-bottom:.3rem; }
  .t-value{ color:#b0a898; line-height:1.5; }
  .t-dosage{ color:#c9b99a; font-weight:500; font-size:.92rem; }
  .t-result{ color:#8aaa8a; font-style:italic; }
  .no-treatment{ padding:1rem 1.4rem; font-size:.82rem; color:#3a3530; font-style:italic; }

  /* ── Do not row ── */
  .do-not-row{ padding:.7rem 1.4rem; background:#120a0a; border-top:1px solid #1e1818; font-size:.8rem; color:#8a4040; display:flex; gap:.6rem; align-items:flex-start; }
  .do-not-x{ color:#aa4040; font-weight:600; flex-shrink:0; }

  /* ── Priority list ── */
  .priority-row{ display:flex; align-items:center; gap:14px; padding:.6rem 0; border-bottom:1px solid #1a1a1a; }
  .priority-num{ font-family:'Cormorant Garamond',serif; font-size:1.6rem; font-weight:300; color:#c9b99a; min-width:28px; text-align:center; }
  .priority-zone{ font-size:.88rem; color:#e8e2d9; font-weight:500; }
  .priority-reason{ font-size:.78rem; color:#6a6058; }

  /* ── Cost card ── */
  .cost-card{ background:#0f0f0f; border:1px solid #2a2a2a; padding:1.2rem 1.8rem; display:flex; align-items:center; gap:1.5rem; margin:1rem 0; }
  .cost-amount{ font-family:'Cormorant Garamond',serif; font-size:2rem; font-weight:300; color:#c9b99a; }
  .cost-label{ font-size:.7rem; letter-spacing:.2em; text-transform:uppercase; color:#5a5248; }
  .cost-note{ font-size:.78rem; color:#6a6058; }

  /* ── Disclaimer ── */
  .disclaimer{ background:#0a0a0a; border:1px solid #1a1a1a; padding:1.2rem 1.8rem; font-size:.75rem; color:#4a4440; line-height:1.7; margin-top:2rem; font-style:italic; }

  /* ── Quality bar ── */
  .quality-bar-bg{ background:#1a1a1a; height:3px; width:100%; margin-top:.4rem; }
  .quality-bar-fill{ height:3px; background:linear-gradient(90deg,#c9b99a,#8a7f72); }

  [data-testid="stFileUploader"]{ background:#111 !important; border:1px dashed #2a2a2a !important; border-radius:0 !important; }
  .stButton>button{ background:#c9b99a !important; color:#0d0d0d !important; border:none !important; border-radius:0 !important; font-size:.78rem !important; letter-spacing:.2em !important; text-transform:uppercase !important; padding:.75rem 2.5rem !important; font-weight:500 !important; }
  .stButton>button:hover{ background:#e8d8b8 !important; }
  #MainMenu,footer,header{ visibility:hidden; }

  /* ── Treatment header row ── */
  .treatment-header{ display:grid; grid-template-columns:200px 1fr 1fr 1fr; gap:0; background:#0d0d0d; border-bottom:1px solid #222; }
  .th-cell{ padding:.5rem 1rem; font-size:.62rem; letter-spacing:.15em; text-transform:uppercase; color:#4a4440; }
  .th-cell:not(:last-child){ border-right:1px solid #1a1a1a; }
</style>
""", unsafe_allow_html=True)

# ── session state ──────────────────────────────────────────────────────────────
for k, v in [("result", None), ("error_msg", None), ("evaluation", None), ("eval_error", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── constants ──────────────────────────────────────────────────────────────────
URGENCY_ICON = {"high": "!", "medium": "~", "low": "·"}
INTERVENTION_COLOR = {
    "high": "icon-high", "specialist": "icon-high",
    "medium": "icon-medium",
    "low": "icon-low", "none": "icon-none",
}

ZONE_ORDER = [
    "forehead", "glabella", "temples", "under_eye",
    "cheeks", "nose", "lips", "chin", "jaw", "neck", "skin_overall",
]


def urgency_class(u: str) -> str:
    return f"urgency-{u}" if u in ("high", "medium", "low") else "urgency-low"


def zone_icon_class(zone: dict) -> str:
    urgency = zone.get("urgency", "low")
    if urgency == "high":   return "icon-high"
    if urgency == "medium": return "icon-medium"
    return "icon-low"


def render_zone_card(zone: dict) -> None:
    urgency     = zone.get("urgency", "low")
    zone_name   = zone.get("zone_name", zone.get("zone_id", ""))
    zone_name_ar= zone.get("zone_name_ar", "")
    concern     = zone.get("concern", "")
    treatments  = zone.get("treatments", [])
    do_not      = zone.get("do_not", "")
    icon_lbl    = URGENCY_ICON.get(urgency, "·")
    icon_cls    = zone_icon_class(zone)
    u_cls       = urgency_class(urgency)
    urgency_lbl = {"high": "عالية", "medium": "متوسطة", "low": "منخفضة"}.get(urgency, urgency)

    has_concern = concern and "No significant" not in concern and concern.strip()

    if not has_concern and not treatments:
        return

    html = f"""
    <div class="zone-card">
      <div class="zone-header">
        <div class="zone-header-left">
          <div class="zone-icon {icon_cls}">{icon_lbl}</div>
          <div>
            <div class="zone-name">{zone_name}</div>
            <div class="zone-name-ar">{zone_name_ar}</div>
          </div>
        </div>
        <span class="urgency-badge {u_cls}">أولوية {urgency_lbl}</span>
      </div>
    """

    if has_concern:
        html += f"""
      <div class="zone-concern">
        <div class="zone-concern-label">المشكلة المُلاحَظة</div>
        {concern}
      </div>
        """

    if treatments:
        html += """
      <div class="treatment-header">
        <div class="th-cell">نوع العلاج</div>
        <div class="th-cell">الجرعة / الكمية</div>
        <div class="th-cell">النتيجة المتوقعة</div>
        <div class="th-cell">عدد الجلسات</div>
      </div>
        """
        for t in treatments:
            t_type    = t.get("treatment_type", "")
            product   = t.get("product_example", "")
            dosage    = t.get("dosage", "—")
            result    = t.get("expected_result", "")
            sessions  = t.get("sessions_needed", "—")
            technique = t.get("technique", "")

            html += f"""
      <div class="treatment-row">
        <div class="treatment-cell">
          <div class="t-type">{t_type}</div>
          <div class="t-value" style="font-size:.75rem;color:#5a5248;margin-top:2px;">{product}</div>
          {f'<div class="t-value" style="font-size:.72rem;color:#4a4440;margin-top:4px;">{technique}</div>' if technique else ''}
        </div>
        <div class="treatment-cell">
          <div class="t-dosage">{dosage}</div>
        </div>
        <div class="treatment-cell">
          <div class="t-result">{result}</div>
        </div>
        <div class="treatment-cell">
          <div class="t-value">{sessions}</div>
        </div>
      </div>
            """
    else:
        html += '<div class="no-treatment">لا يوجد علاج موصى به لهذه المنطقة حالياً</div>'

    if do_not and do_not.strip():
        html += f"""
      <div class="do-not-row">
        <span class="do-not-x">✕</span>
        <span>تجنب: {do_not}</span>
      </div>
        """

    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def render_priority_list(priority_order: list, zones_by_id: dict) -> None:
    if not priority_order:
        return
    st.markdown('<div class="section-label">الأولويات — الأعلى تأثيراً أولاً</div>', unsafe_allow_html=True)
    html = ""
    for item in priority_order[:5]:
        rank      = item.get("rank", "")
        zone_id   = item.get("zone_id", "")
        reason    = item.get("reason", "")
        zone      = zones_by_id.get(zone_id, {})
        zone_name = zone.get("zone_name", zone_id.replace("_", " ").title())
        zone_ar   = zone.get("zone_name_ar", "")
        html += f"""
        <div class="priority-row">
          <div class="priority-num">{rank}</div>
          <div>
            <div class="priority-zone">{zone_name} <span style="color:#5a5248;font-size:.8rem;">— {zone_ar}</span></div>
            <div class="priority-reason">{reason}</div>
          </div>
        </div>
        """
    st.markdown(html, unsafe_allow_html=True)


def show_report(result: dict) -> None:
    report  = result.get("report", {})
    quality = result.get("quality_check", {})

    pct = int(quality.get("score", 1.0) * 100)
    st.markdown(
        f'<div style="margin:.5rem 0 2rem 0;">'
        f'<span class="section-label" style="margin:0;">جودة الصورة — {pct}%</span>'
        f'<div class="quality-bar-bg"><div class="quality-bar-fill" style="width:{pct}%;"></div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    summary = report.get("overall_summary", "")
    if summary:
        st.markdown(f'<div class="summary-card">{summary}</div>', unsafe_allow_html=True)

    zones        = report.get("face_zones", [])
    priority_ord = report.get("priority_order", [])
    cost_range   = report.get("total_estimated_cost_range", "")
    disclaimer   = report.get("overall_disclaimer", "")

    zones_by_id = {z.get("zone_id", ""): z for z in zones}

    # ── Priority list
    render_priority_list(priority_ord, zones_by_id)

    st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)

    # ── Zone cards — sorted by urgency then ZONE_ORDER
    urgency_rank = {"high": 0, "medium": 1, "low": 2}

    def zone_sort_key(z):
        ur = urgency_rank.get(z.get("urgency", "low"), 2)
        try:
            pos = ZONE_ORDER.index(z.get("zone_id", ""))
        except ValueError:
            pos = 99
        return (ur, pos)

    sorted_zones = sorted(zones, key=zone_sort_key)

    high_zones   = [z for z in sorted_zones if z.get("urgency") == "high"]
    medium_zones = [z for z in sorted_zones if z.get("urgency") == "medium"]
    low_zones    = [z for z in sorted_zones if z.get("urgency") == "low"]

    if high_zones:
        st.markdown('<div class="section-label" style="color:#e05050;">مناطق عالية الأولوية</div>', unsafe_allow_html=True)
        for z in high_zones:
            render_zone_card(z)

    if medium_zones:
        st.markdown('<div class="section-label" style="color:#e0a030;">مناطق متوسطة الأولوية</div>', unsafe_allow_html=True)
        for z in medium_zones:
            render_zone_card(z)

    if low_zones:
        st.markdown('<div class="section-label" style="color:#4090d0;">مناطق منخفضة الأولوية / وقاية</div>', unsafe_allow_html=True)
        for z in low_zones:
            render_zone_card(z)

    # ── Cost estimate
    if cost_range:
        st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="cost-card">'
            f'<div><div class="cost-label">تكلفة الخطة الكاملة (تقديرية)</div>'
            f'<div class="cost-amount">{cost_range}</div></div>'
            f'<div class="cost-note">التكاليف تقديرية وتختلف حسب العيادة والمنطقة الجغرافية</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ── Disclaimer
    if disclaimer:
        st.markdown(f'<div class="disclaimer">{disclaimer}</div>', unsafe_allow_html=True)

    # ── Evaluation
    st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)
    if st.session_state.evaluation is None and st.session_state.eval_error is None:
        if st.button("تقييم جودة التحليل →"):
            with st.spinner("جارٍ تقييم التقرير…"):
                do_evaluation(result.get("raw_json", report))

    if st.session_state.eval_error:
        st.warning(f"التقييم غير متاح: {st.session_state.eval_error}")

    if st.session_state.evaluation:
        render_evaluation(st.session_state.evaluation)

    with st.expander("Raw JSON Output"):
        st.json(result.get("raw_json", {}))


def render_evaluation(ev: dict) -> None:
    scores  = ev.get("scores", {})
    total   = ev.get("total", 0)
    verdict = ev.get("verdict", "")
    issues  = ev.get("top_issues", [])
    best    = ev.get("strongest_point", "")

    v_cls = "color:#5a9a5a;" if verdict == "PASS" else "color:#aa5a5a;"
    card_border = "border-left:4px solid #3a8a3a;" if verdict == "PASS" else "border-left:4px solid #8a3a3a;"

    DIM_AR = {
        "specificity": "التخصص",
        "internal_consistency": "الاتساق الداخلي",
        "escalation_order": "ترتيب التصاعد",
        "tone_compliance": "أسلوب الكتابة",
        "ethics_compliance": "الالتزام الأخلاقي",
        "clinical_plausibility": "المصداقية السريرية",
        "completeness": "الاكتمال",
    }

    st.markdown('<div class="section-label">تقييم جودة التقرير</div>', unsafe_allow_html=True)
    html = f'<div style="background:#111;border:1px solid #222;{card_border}padding:1.5rem 2rem;margin:1rem 0;">'
    html += f'<div style="display:flex;align-items:baseline;gap:1rem;margin-bottom:1.2rem;"><span style="font-family:\'Cormorant Garamond\',serif;font-size:2.5rem;font-weight:300;color:#e8e2d9;">{total}<span style="font-size:1rem;color:#5a5248;">/35</span></span><span style="{v_cls}font-size:.8rem;letter-spacing:.2em;text-transform:uppercase;">{verdict}</span></div>'

    for key, label_ar in DIM_AR.items():
        dim = scores.get(key, {})
        s   = dim.get("score", 0)
        j   = dim.get("justification", "")
        stars = "★" * s + "☆" * (5 - s)
        color = ["", "#aa5a5a", "#aa7a5a", "#aaa05a", "#8aaa5a", "#5a9a5a"][s]
        html += f'<div style="display:flex;justify-content:space-between;align-items:center;padding:.6rem 0;border-bottom:1px solid #1e1e1e;font-size:.85rem;"><div><div style="color:#9a9188;">{label_ar}</div><div style="font-size:.72rem;color:#4a4440;font-style:italic;margin-top:2px;">{j}</div></div><div style="color:{color};font-size:.9rem;">{stars}</div></div>'

    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    if best:
        st.markdown(f'<div style="background:#0f1a0f;border-left:2px solid #5a9a5a;padding:.6rem 1rem;margin:.4rem 0;font-size:.82rem;color:#80c090;">✓ {best}</div>', unsafe_allow_html=True)
    for issue in issues:
        if issue:
            st.markdown(f'<div style="background:#1a0f0f;border-left:2px solid #aa5a5a;padding:.6rem 1rem;margin:.4rem 0;font-size:.82rem;color:#c09080;">↳ {issue}</div>', unsafe_allow_html=True)


def do_analysis(image_bytes: bytes, filename: str) -> None:
    try:
        resp   = requests.post(ANALYZE_URL, files={"file": (filename, image_bytes, "image/jpeg")}, timeout=120)
        result = resp.json()
        status = resp.status_code
    except requests.exceptions.ConnectionError:
        st.session_state.error_msg = "لا يمكن الاتصال بالـ backend. تأكد من تشغيل FastAPI."
        st.session_state.result = None
        return
    except requests.exceptions.Timeout:
        st.session_state.error_msg = "انتهت مهلة الطلب. حاول مجدداً."
        st.session_state.result = None
        return
    except Exception as e:
        st.session_state.error_msg = f"خطأ غير متوقع: {e}"
        st.session_state.result = None
        return

    if status != 200:
        err = result.get("error", result)
        if isinstance(err, dict) and "issues" in err:
            st.session_state.error_msg = "quality_fail:" + "|".join(err.get("issues", []))
        else:
            st.session_state.error_msg = f"خطأ {status}: {err}"
        st.session_state.result = None
        return

    st.session_state.result    = result
    st.session_state.error_msg = None
    st.session_state.evaluation = None
    st.session_state.eval_error = None


def do_evaluation(report_data: dict) -> None:
    try:
        resp = requests.post(EVALUATE_URL, json={"report": report_data}, timeout=60)
        data = resp.json()
    except Exception as e:
        st.session_state.eval_error = f"فشل طلب التقييم: {e}"
        return
    if resp.status_code != 200 or not data.get("success"):
        st.session_state.eval_error = data.get("error", f"HTTP {resp.status_code}")
        return
    st.session_state.evaluation = data.get("evaluation")
    st.session_state.eval_error = None


# ── page ───────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">FaceInsight</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">تحليل تجميلي بالذكاء الاصطناعي · سري · فوري</div>', unsafe_allow_html=True)
st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)

col_left, col_right = st.columns([1.6, 1])

with col_left:
    st.markdown('<div class="section-label">ارفع صورتك</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="font-size:.88rem;color:#9a9188;margin-bottom:1rem;line-height:1.6;">'
        'صورة شخصية واضحة، إضاءة جيدة، وجه أمامي مباشر. بدون نظارات شمسية أو فلاتر.'
        '</div>',
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader("اختر صورة", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")

with col_right:
    st.markdown('<div class="section-label">ماذا ستحصل</div>', unsafe_allow_html=True)
    for item in [
        "تحليل كل منطقة من الوجه",
        "نوع العلاج المناسب لكل منطقة",
        "الكمية والجرعة التقديرية",
        "ترتيب الأولويات حسب التأثير",
        "تكلفة الخطة الكاملة",
        "ما يجب تجنبه لكل منطقة",
    ]:
        st.markdown(f'<div style="font-size:.88rem;color:#9a9188;padding:.25rem 0;">· {item}</div>', unsafe_allow_html=True)

if uploaded is not None:
    try:
        img = Image.open(uploaded)
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=92)
        img_bytes = buf.getvalue()
    except Exception as e:
        st.error(f"لا يمكن قراءة الصورة: {e}")
        st.stop()

    st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)

    c1, c2 = st.columns([1, 2])
    with c1:
        st.image(img, use_container_width=True)
    with c2:
        st.markdown('<div class="section-label">جاهز</div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:.88rem;color:#9a9188;margin-bottom:1.5rem;">'
            'تتم المعالجة بشكل آمن. التحليل يستغرق 20–40 ثانية.'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("تحليل الوجه →"):
            st.session_state.result     = None
            st.session_state.evaluation = None
            st.session_state.error_msg  = None
            st.session_state.eval_error = None
            with st.spinner("جارٍ التحليل…"):
                do_analysis(img_bytes, uploaded.name)

    st.markdown('<hr class="thin-rule">', unsafe_allow_html=True)

    if st.session_state.error_msg:
        msg = st.session_state.error_msg
        if msg.startswith("quality_fail:"):
            st.error("فشل فحص جودة الصورة.")
            for issue in msg.replace("quality_fail:", "").split("|"):
                st.markdown(f'<div style="background:#1a1008;border-left:3px solid #aa6a20;padding:1rem 1.5rem;margin-bottom:.8rem;font-size:.88rem;color:#c09060;">⚠ {issue}</div>', unsafe_allow_html=True)
        else:
            st.error(msg)

    if st.session_state.result is not None:
        show_report(st.session_state.result)

else:
    st.session_state.result     = None
    st.session_state.evaluation = None
    st.session_state.error_msg  = None
    st.session_state.eval_error = None
    st.markdown(
        '<div style="margin-top:4rem;text-align:center;">'
        '<div style="font-family:\'Cormorant Garamond\',serif;font-size:4rem;font-weight:300;color:#2a2a2a;">✦</div>'
        '<div style="font-size:.75rem;letter-spacing:.3em;text-transform:uppercase;color:#2a2520;">ارفع صورة للبدء</div>'
        '</div>',
        unsafe_allow_html=True,
    )