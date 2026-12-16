import streamlit as st
import re, socket, ipaddress
from urllib.parse import urlparse

try:
    import phonenumbers
    from phonenumbers import geocoder, carrier, number_type
except ImportError:
    phonenumbers = None

st.set_page_config(page_title="NEXUS OSINT", page_icon="🧭", layout="centered")
st.markdown("""
<style>
.stApp{background:#0b1020;color:#edf2ff}
.block-container{max-width:800px;padding-top:1.2rem}
.hero,.panel{padding:18px;border:1px solid #293957;border-radius:17px;background:#121d33;margin:10px 0}
.hero{background:linear-gradient(135deg,#1b2b4a,#111a2e)}
.muted{color:#9baac6;font-size:.88rem}
.kv{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #293957}
.kv:last-child{border:0}.key{color:#9baac6}.val{text-align:right;font-weight:600;overflow-wrap:anywhere}
div.stButton>button{min-height:44px;border-radius:11px;background:#263b63;color:white;border:1px solid #40547a}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><div class="muted">MOBILE INVESTIGATION WORKSPACE</div><h1>NEXUS OSINT</h1><div class="muted">Карточки • Телефоны • Домены • Анализ</div></div>', unsafe_allow_html=True)

if "d" not in st.session_state:
    st.session_state.d = {k:"" for k in ["Юзернейм","Номер","Страна","Имя","Фамилия","Источник","Заметки"]}
    st.session_state.d["Достоверность"] = "Не проверено"

tabs = st.tabs(["Доска сведений","Телефон","Домен / IP","Хеш / URL"])

with tabs[0]:
    st.subheader("Доска сведений")
    st.caption("Заполняй свои данные, учебные примеры или сведения, предоставленные с согласия владельца.")
    d=st.session_state.d
    with st.form("profile"):
        for key, placeholder in [("Юзернейм","@username"),("Номер","+7 700 000 00 00"),("Страна",""),("Имя",""),("Фамилия",""),("Источник","Например: предоставлено владельцем")]:
            d[key]=st.text_input(key, value=d[key], placeholder=placeholder)
        d["Достоверность"]=st.selectbox("Достоверность",["Не проверено","Подтверждено владельцем","Публичный источник","Предположение"])
        d["Заметки"]=st.text_area("Заметки",value=d["Заметки"],height=85)
        st.form_submit_button("Сохранить карточку",use_container_width=True)
    st.markdown('<div class="panel"><div class="muted">DOSSIER / PROFILE</div><h3>Карточка сведений</h3>',unsafe_allow_html=True)
    for k,v in d.items():
        st.markdown(f'<div class="kv"><span class="key">{k}</span><span class="val">{v or "—"}</span></div>',unsafe_allow_html=True)
    st.markdown("</div>",unsafe_allow_html=True)
    txt="\n".join(f"{k}: {v or '—'}" for k,v in d.items())
    st.download_button("Экспорт карточки TXT",txt,"dossier.txt",use_container_width=True)

with tabs[1]:
    st.subheader("Анализ номера")
    st.caption("Показывает формат и общие сведения о нумерации. Не определяет владельца или местоположение.")
    num=st.text_input("Номер в международном формате",placeholder="+7 700 000 00 00")
    region=st.selectbox("Регион для номера без +кода",["KZ","RU","US","GB","DE","TR"])
    if st.button("Проверить номер",use_container_width=True):
        if not num.strip(): st.warning("Введи номер.")
        elif phonenumbers is None: st.error("Не установлена библиотека phonenumbers из requirements.txt.")
        else:
            try:
                p=phonenumbers.parse(num,region)
                typ=number_type(p)
                names={0:"Стационарный",1:"Мобильный",2:"Стационарный или мобильный",3:"Бесплатный",4:"Платный сервис",5:"Персональный",6:"VoIP",7:"Пейджер",8:"Неизвестный"}
                st.markdown('<div class="panel">',unsafe_allow_html=True)
                st.write("**Международный формат:**",phonenumbers.format_number(p,phonenumbers.PhoneNumberFormat.INTERNATIONAL))
                st.write("**Возможен по плану нумерации:**","Да" if phonenumbers.is_possible_number(p) else "Нет")
                st.write("**Валиден по плану нумерации:**","Да" if phonenumbers.is_valid_number(p) else "Нет / не подтверждено")
                st.write("**Регион нумерации:**",geocoder.description_for_number(p,"ru") or "Нет данных")
                st.write("**Тип линии:**",names.get(typ,"Неизвестен"))
                st.write("**Операторский префикс:**",carrier.name_for_number(p,"ru") or "Нет данных")
                st.markdown("</div>",unsafe_allow_html=True)
                st.info("Это не подтверждает владельца номера. После переноса номера сведения об операторе могут быть неточными.")
            except Exception: st.error("Не удалось разобрать номер. Проверь код страны и формат.")

with tabs[2]:
    st.subheader("Домен и IP")
    domain=st.text_input("Домен",placeholder="example.com")
    if st.button("DNS-проверка",use_container_width=True):
        raw=domain.strip()
        host=urlparse(raw if "://" in raw else "https://"+raw).hostname
        if not host or "." not in host: st.error("Введи корректный домен.")
        else:
            try:
                ips=sorted({x[4][0] for x in socket.getaddrinfo(host,None)})
                st.write("**Домен:**",host)
                st.write("**DNS-адреса:**")
                for x in ips: st.code(x)
                st.caption("DNS-ответ не устанавливает владельца сайта и не гарантирует безопасность.")
            except Exception: st.error("Не удалось получить DNS-ответ.")
    ip=st.text_input("IP для проверки формата",placeholder="1.1.1.1")
    if st.button("Проверить IP",use_container_width=True):
        try:
            obj=ipaddress.ip_address(ip.strip())
            st.success(f"Корректный IPv{obj.version}")
            st.write("Глобальный:", "Да" if obj.is_global else "Нет")
            st.write("Частный:", "Да" if obj.is_private else "Нет")
            st.write("Loopback:", "Да" if obj.is_loopback else "Нет")
        except ValueError: st.error("Некорректный IP.")

with tabs[3]:
    st.subheader("Хеш-анализатор")
    h=st.text_input("Хеш",placeholder="Вставь шестнадцатеричную строку")
    if st.button("Определить вероятный формат",use_container_width=True):
        sizes={32:"MD5 или другой 128-битный хеш",40:"SHA-1 или другой 160-битный хеш",64:"SHA-256 или другой 256-битный хеш",96:"SHA-384 или другой 384-битный хеш",128:"SHA-512 или другой 512-битный хеш"}
        if not re.fullmatch(r"[0-9a-fA-F]+",h.strip()): st.error("Ожидается шестнадцатеричная строка.")
        else:
            st.info(f"Длина: {len(h.strip())} символов. Вероятный формат: {sizes.get(len(h.strip()),'Не определён')}")
            st.caption("По длине нельзя достоверно определить алгоритм.")
    st.divider()
    st.subheader("Базовые признаки URL")
    url=st.text_input("Ссылка",placeholder="https://example.com/login")
    if st.button("Проверить URL",use_container_width=True):
        p=urlparse(url.strip())
        if not p.hostname: st.error("Укажи полную ссылку.")
        else:
            flags=[]
            if p.scheme!="https": flags.append("Нет HTTPS")
            if p.username or p.password: flags.append("Перед @ указаны данные")
            if p.hostname.startswith("xn--"): flags.append("Домен использует Punycode")
            if len(url)>180: flags.append("Необычно длинная ссылка")
            if re.search(r"(login|verify|password|wallet|gift|free|claim)",url,re.I): flags.append("Есть слова, часто используемые в приманках")
            if flags:
                st.warning("Обрати внимание:")
                for f in flags: st.write("•",f)
            else: st.success("Простые эвристики не нашли очевидных признаков.")
            st.caption("Это не антивирус и не гарантия безопасности. Не открывай подозрительные ссылки.")

st.divider()
st.caption("NEXUS OSINT • Учебный инструмент. Проверяй только свои данные, данные с согласия владельца и системы, на анализ которых есть разрешение.")