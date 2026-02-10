import streamlit as st
import json
import os
import base64

# تنظیمات صفحه
st.set_page_config(page_title="سامانه تکلیف پیشرفته", layout="wide")

DB_FILE = "homework_db.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"teachers": {}}

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def imgs_to_base64(uploaded_files):
    encoded_screens = []
    for file in uploaded_files:
        encoded_screens.append(base64.b64encode(file.getvalue()).decode())
    return encoded_screens

data = load_data()

menu = st.sidebar.radio("منوی اصلی", ["خانه", "ارسال تکلیف (دانش‌آموز)", "پیگیری وضعیت", "پنل معلم"])

# --- بخش خانه ---
if menu == "خانه":
    st.title("📝 سامانه مدیریت تکالیف")
    st.info("دانش‌آموزان عزیز عکس تکالیف خود را ارسال و نمرات را در بخش پیگیری مشاهده کنید.")

# --- بخش ارسال تکلیف ---
elif menu == "ارسال تکلیف (دانش‌آموز)":
    st.header("📤 ارسال پاسخ (امکان انتخاب چند عکس)")
    teachers = list(data["teachers"].keys())
    if not teachers:
        st.warning("هنوز معلمی ثبت‌نام نکرده است.")
    else:
        teacher_name = st.selectbox("انتخاب معلم", teachers)
        assignments = data["teachers"][teacher_name]["assignments"]
        
        if not assignments:
            st.warning("تکلیفی تعریف نشده است.")
        else:
            asgn_titles = [v["title"] for k, v in assignments.items()]
            sel_title = st.selectbox("انتخاب تکلیف", asgn_titles)
            asgn_id = [k for k, v in assignments.items() if v["title"] == sel_title][0]
            
            student_name = st.text_input("نام و نام خانوادگی دانش‌آموز")
            content = st.text_area("توضیحات")
            # قابلیت accept_multiple_files اضافه شد
            uploaded_files = st.file_uploader("📸 انتخاب عکس‌ها (می‌توانید چند عکس انتخاب کنید)", type=["jpg", "png", "jpeg"], accept_multiple_files=True)
            
            if st.button("ارسال نهایی"):
                if student_name and uploaded_files:
                    img_list = imgs_to_base64(uploaded_files)
                    data["teachers"][teacher_name]["assignments"][asgn_id]["submissions"][student_name] = {
                        "content": content,
                        "images": img_list,
                        "status": "ارسال شده",
                        "feedback": "",
                        "grade": ""
                    }
                    save_data(data)
                    st.success(f"تعداد {len(uploaded_files)} عکس با موفقیت ارسال شد! ✅")
                else:
                    st.error("نام و حداقل یک عکس الزامی است.")

# --- بخش پیگیری وضعیت ---
elif menu == "پیگیری وضعیت":
    st.header("🔍 مشاهده نتیجه")
    student_query = st.text_input("نام خود را وارد کنید")
    if st.button("جستجو"):
        found = False
        for t_name, t_info in data["teachers"].items():
            for a_id, a_info in t_info["assignments"].items():
                if student_query in a_info["submissions"]:
                    found = True
                    sub = a_info["submissions"][student_query]
                    with st.expander(f"تکلیف: {a_info['title']} | معلم: {t_name}"):
                        st.write(f"**نمره:** {sub['grade'] if sub['grade'] else 'در حال بررسی...'}")
                        st.info(f"💬 بازخورد: {sub['feedback'] if sub['feedback'] else 'هنوز ثبت نشده'}")
        if not found: st.error("یافت نشد.")

# --- بخش پنل معلم ---
elif menu == "پنل معلم":
    st.header("👨‍🏫 پنل مدیریت معلمان")
    
    t_user = st.text_input("نام کاربری")
    t_pass = st.text_input("رمز عبور", type="password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("ورود"):
            if t_user in data["teachers"] and data["teachers"][t_user].get("password") == t_pass:
                st.session_state["logged_in_teacher"] = t_user
                st.success(f"خوش آمدید استاد {t_user}")
            else:
                st.error("نام کاربری یا رمز اشتباه است.")
                
    with col2:
        if st.button("ثبت‌نام معلم جدید"):
            if t_user and t_pass:
                if t_user not in data["teachers"]:
                    data["teachers"][t_user] = {"password": t_pass, "assignments": {}}
                    save_data(data)
                    st.success("حساب کاربری ساخته شد. حالا وارد شوید.")
                else: st.warning("این نام کاربری تکراری است.")
            else: st.error("نام و رمز را پر کنید.")

    if "logged_in_teacher" in st.session_state:
        t_user = st.session_state["logged_in_teacher"]
        st.divider()
        tab1, tab2 = st.tabs(["➕ تعریف تکلیف", "📝 تصحیح"])
        
        with tab1:
            new_title = st.text_input("عنوان تکلیف جدید")
            if st.button("ثبت"):
                a_id = str(len(data["teachers"][t_user]["assignments"]) + 1)
                data["teachers"][t_user]["assignments"][a_id] = {"title": new_title, "submissions": {}}
                save_data(data)
                st.success("تکلیف ایجاد شد.")

        with tab2:
            asgns = data["teachers"][t_user]["assignments"]
            if asgns:
                sel_a = st.selectbox("تکلیف را انتخاب کنید", list(asgns.keys()), format_func=lambda x: asgns[x]["title"])
                subs = asgns[sel_a]["submissions"]
                for s_name, s_data in subs.items():
                    with st.expander(f"👤 دانش‌آموز: {s_name}"):
                        if s_data.get("images"):
                            # نمایش تمام عکس‌های ارسالی
                            cols = st.columns(len(s_data["images"]))
                            for idx, img_b64 in enumerate(s_data["images"]):
                                with cols[idx]:
                                    st.image(base64.b64decode(img_b64), use_container_width=True)
                        
                        st.write(f"توضیحات: {s_data['content']}")
                        grade = st.text_input(f"نمره {s_name}", value=s_data["grade"], key=f"g_{s_name}")
                        fb = st.text_area(f"بازخورد {s_name}", value=s_data["feedback"], key=f"f_{s_name}")
                        if st.button(f"ذخیره نمره {s_name}"):
                            data["teachers"][t_user]["assignments"][sel_a]["submissions"][s_name].update({"grade": grade, "feedback": fb})
                            save_data(data)
                            st.rerun()