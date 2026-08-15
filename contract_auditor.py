import docx
from fpdf import FPDF
import google.generativeai as genai
import io
import pypdf
from pypdf import PdfReader
import streamlit as st

# إعداد الصفحة
st.set_page_config(
    page_title="مدقق العقود الذكي | AI Contract Auditor",
    page_icon="⚖️",
    layout="wide",
)

# إعداد مفتاح الـ API
genai.configure(api_key="AQ.Ab8RN6KGrVTWQAnZFqtyh0Tzv2b0ckKC-prbULKT79coQ0Cg")

# --- الشريط الجانبي (Sidebar) ---
with st.sidebar:
  st.image("https://img.icons8.com/color/96/contract.png", width=80)
  st.title("منصة تدقيق العقود")
  st.markdown("نظام ذكي متكامل لمراجعة وتحليل العقود القانونية.")
  st.markdown("---")
  st.subheader("💡 تعليمات الاستخدام:")
  st.markdown("1. ارفع العقد بصيغة **PDF** أو **Word**.")
  st.markdown("2. اضغط على **ابدأ التحليل الاحترافي**.")
  st.markdown("3. استعرض البنود الجوهرية والتقرير وحمله كـ PDF.")
  st.markdown("---")
  st.markdown("<p style='text-align: center; color: gray; font-size: 12px;'>تم التطوير بواسطة Micro-SaaS Team © 2026</p>", unsafe_allow_html=True)

# --- الواجهة الرئيسية ---
st.title("⚖️ منصة تدقيق العقود بالذكاء الاصطناعي")
st.markdown("قم برفع مستند العقد الخاص بك للحصول على تدقيق شامل واستخراج البنود الجوهرية.")

uploaded_file = st.file_uploader("اختر ملف العقد (PDF أو Word):", type=["pdf", "docx", "doc"])

def extract_text_from_file(uploaded_file):
  file_extension = uploaded_file.name.split(".")[-1].lower()
  text = ""
  if file_extension == "pdf":
    reader = PdfReader(uploaded_file)
    for page in reader.pages:
      extracted = page.extract_text()
      if extracted:
        text += extracted + "\n"
  elif file_extension in ["docx", "doc"]:
    doc = docx.Document(uploaded_file)
    for paragraph in doc.paragraphs:
      text += paragraph.text + "\n"
  return text

def create_pdf_report(summary_text, detail_text):
    pdf = FPDF()
    pdf.add_page()
    
    # إضافة عنوان احترافي
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, txt="Contract Audit Report", ln=True, align='C')
    pdf.ln(10)
    
    # قسم الملخص الجوهري
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt="Summary of Key Terms", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 8, txt=summary_text.encode("latin-1", "replace").decode("latin-1"))
    pdf.ln(5)
    
    # قسم التقرير المفصل
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt="Detailed Legal Audit", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 8, txt=detail_text.encode("latin-1", "replace").decode("latin-1"))
    
    return pdf.output(dest="S").encode("latin-1")

if uploaded_file is not None:
  st.info(f"📄 تم رفع الملف بنجاح: **{uploaded_file.name}**")

  if st.button("🚀 ابدأ التحليل الاحترافي", type="primary"):
    with st.spinner("⏳ جاري التحليل واستخراج البنود الجوهرية..."):
      text = extract_text_from_file(uploaded_file)
      model = genai.GenerativeModel("gemini-1.5-flash")
      
      # استخراج البنود الجوهرية
      summary_request = model.generate_content(f"استخرج أهم 5 بنود في العقد (اسم الطرفين، المدة، القيمة، شرط الإنهاء، الالتزامات) وضعها في جدول بالعربية:\n\n{text}")
      
      # استخراج التقرير المفصل
      report = model.generate_content(f"حلل العقد التالي بدقة، وحدد المخاطر والثغرات القانونية، وقدم تقريراً مفصلاً ومنسقاً بالعربية:\n\n{text}")

      st.markdown("---")
      st.subheader("📊 ملخص البنود الجوهرية:")
      st.markdown(summary_request.text)
      
      st.markdown("---")
      st.subheader("📋 التقرير القانوني المفصل:")
      st.markdown(report.text)

      st.markdown("---")
      st.download_button(
          label="📥 تحميل التقرير الرسمي (PDF)",
          data=create_pdf_report(summary_request.text, report.text),
          file_name="Contract_Audit_Report.pdf",
          mime="application/pdf",
      )
