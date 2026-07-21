import flet as ft
import requests

# =====================================================================
# 1. نظام الترجمة واللغات (Language & i18n Simulation)
# =====================================================================
LANGUAGES_DB = {
    "en": {
        "dir": "ltr",
        "name": "English",
        "login": "Login",
        "email": "Email Address",
        "fullname": "Full Name",
        "wifi": "Wi-Fi Network",
        "dashboard": "Dashboard",
        "settings": "Settings",
        "language": "Language"
    },
    "ar": {
        "dir": "rtl",
        "name": "العربية",
        "login": "تسجيل الدخول",
        "email": "البريد الإلكتروني",
        "fullname": "الاسم الكامل",
        "wifi": "شبكة الواي فاي",
        "dashboard": "لوحة التحكم",
        "settings": "الإعدادات",
        "language": "اللغة"
    }
}

class LanguageManager:
    def __init__(self):
        self.current_lang = "en"
        
    def t(self, key: str) -> str:
        return LANGUAGES_DB[self.current_lang].get(key, key)
        
    @property
    def dir(self):
        return LANGUAGES_DB[self.current_lang]["dir"]

lang_mgr = LanguageManager()

# =====================================================================
# 2. إدارة حالة التطبيق والاتصال بالخادم (AppState & API Context)
# =====================================================================
class AppState:
    def __init__(self):
        self.user = None  # تخزين بيانات المستخدم المسجل
        self.base_url = "https://your-api-domain.com" # استبدله برابط السيرفر الفعلي

    def login_api(self, email: str, fullname: str = "", wifi: str = "") -> bool:
        try:
            # محاكاة لعمل الـ API الأصلي
            payload = {"email": email, "fullName": fullname, "wifiNetwork": wifi}
            # res = requests.post(f"{self.base_url}/login", json=payload)
            # if res.status_code == 200: ...
            
            # بيانات تجريبية ناجحة للمحاكاة والتجربة المباشرة
            self.user = {
                "email": email,
                "fullName": fullname if fullname else "User Dev",
                "wifiNetwork": wifi if wifi else "NestSafe_WiFi"
            }
            return True
        except Exception as e:
            print(f"Login error: {e}")
            return False

    def fetch_sensors_api(self):
        # محاكاة لجلب بيانات الحساسات
        return {
            "gas": {"reading": 12, "severity": "safe", "messageKey": "gas_ok"},
            "smoke": {"reading": 45, "severity": "warning", "messageKey": "smoke_warn"},
            "electricity": {"reading": 220, "severity": "safe", "messageKey": "elec_ok"}
        }

state = AppState()

# =====================================================================
# 3. مكونات واجهة المستخدم والصفحات (Flet Views & Components)
# =====================================================================

def login_view(page: ft.Page) -> ft.View:
    """صفحة تسجيل الدخول المقابلة لـ Login.tsx"""
    
    email_input = ft.TextField(label=lang_mgr.t("email"), icon=ft.Icons.EMAIL, width=340)
    name_input = ft.TextField(label=lang_mgr.t("fullname"), icon=ft.Icons.PERSON, width=340)
    wifi_input = ft.TextField(label=lang_mgr.t("wifi"), icon=ft.Icons.WIFI, width=340)
    
    def handle_login(e):
        if not email_input.value:
            page.open(ft.SnackBar(ft.Text("Email is required!"), open=True))
            return
            
        success = state.login_api(email_input.value, name_input.value, wifi_input.value)
        if success:
            page.go("/dashboard") # الراوتر الحديث في Flet ينتقل للصفحة فوراً
        else:
            page.open(ft.SnackBar(ft.Text("Login Failed"), open=True))

    def change_language(e):
        lang_mgr.current_lang = "ar" if lang_mgr.current_lang == "en" else "en"
        page.go("/login") # إعادة بناء الصفحة لتحديث اللغة والاتجاه

    return ft.View(
        route="/login",
        controls=[
            ft.AppBar(
                title=ft.Text(lang_mgr.t("login")), 
                actions=[
                    ft.IconButton(ft.Icons.LANGUAGE, on_click=change_language, tooltip=lang_mgr.t("language"))
                ]
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.SHIELD, size=50, color=ft.Colors.BLUE),
                        ft.Text(lang_mgr.t("login"), size=24, weight=ft.FontWeight.BOLD),
                        email_input,
                        name_input,
                        wifi_input,
                        ft.ElevatedButton(
                            text=lang_mgr.t("login"),
                            on_click=handle_login,
                            width=340,
                            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15
                ),
                alignment=ft.alignment.center,
                expand=True
            )
        ]
    )

def dashboard_view(page: ft.Page) -> ft.View:
    """صفحة لوحة التحكم المقابلة لـ Dashboard.tsx (محمية بطلب وجود مستخدم)"""
    
    # حماية المسار (Protected Route Context)
    if not state.user:
        # إذا لم يتم تسجيل الدخول يتم التحويل فوراً لصفحة الدخول
        page.open(ft.SnackBar(ft.Text("Access Denied. Please Login first."), open=True))
        return login_view(page)

    sensor_data = state.fetch_sensors_api()

    # بناء كروت عرض قراءات الحساسات
    def create_sensor_card(title, data):
        color = ft.Colors.GREEN if data["severity"] == "safe" else ft.Colors.ORANGE
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Text(title, size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Reading: {data['reading']}", size=20),
                    ft.Text(f"Status: {data['severity'].upper()}", color=color)
                ]),
                padding=15, width=150
            )
        )

    return ft.View(
        route="/dashboard",
        controls=[
            ft.AppBar(
                title=ft.Text(f"{lang_mgr.t('dashboard')} - {state.user['fullName']}"),
                leading=ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: page.go("/login"))
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text("System Status Monitor", size=22, weight=ft.FontWeight.W_600),
                    ft.Row([
                        create_sensor_card("Gas Sensor", sensor_data["gas"]),
                        create_sensor_card("Smoke Sensor", sensor_data["smoke"]),
                        create_sensor_card("Electricity", sensor_data["electricity"]),
                    ], wrap=True, spacing=10)
                ]),
                padding=20
            )
        ]
    )

# =====================================================================
# 4. محرك التشغيل ونظام التوجيه الرئيسي (App Root & Router)
# =====================================================================
def main(page: ft.Page):
    page.title = "NestSafe App"
    
    # دالة معالجة تغيير المسارات الديناميكية (توازي عمل Router/Switch في Wouter)
    def route_change(e):
        page.views.clear()
        
        # تفعيل اتجاه واجهة المستخدم بناءً على اللغة المحددة RTL / LTR
        page.rtl = (lang_mgr.dir == "rtl")
        
        # التوجيه بناءً على الرابط الحالي للمتصفح أو التطبيق
        if page.route == "/" or page.route == "/login":
            page.views.append(login_view(page))
        elif page.route == "/dashboard":
            page.views.append(dashboard_view(page))
        else:
            # صفحة غير موجودة (NotFound 404)
            page.views.append(ft.View(
                route="/not-found",
                controls=[ft.AppBar(title=ft.Text("404")), ft.Text("Page Not Found!")]
            ))
            
        page.update()

    # دالة التراجع للخلف في سجل التصفح
    def view_pop(e):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    # ربط الأحداث بالدوال المسؤولة عنها
    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # التوجيه المبدئي عند إقلاع التطبيق
    page.go(page.route)

# تشغيل التطبيق كـ Desktop App أو الويب مباشرة
ft.app(target=main)
