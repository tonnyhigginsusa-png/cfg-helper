"""Multi-language UI strings (EN, AR, FR, ES, ZH, PT, RU, TR) with newbie-friendly button guides & examples."""

from __future__ import annotations

LANGS = ("en", "ar", "fr", "es", "zh", "pt", "ru", "tr")
LANG_LABELS = {
    "en": "🇬🇧 English",
    "ar": "🇸🇦 العربية",
    "fr": "🇫🇷 Français",
    "es": "🇪🇸 Español",
    "zh": "🇨🇳 中文",
    "pt": "🇧🇷 Português",
    "ru": "🇷🇺 Русский",
    "tr": "🇹🇷 Türkçe",
}

STRINGS: dict[str, dict[str, str]] = {
    # ── Main Menu Buttons ──
    "btn_enter_link": {
        "en": "🔗 1. Send / New Link",
        "ar": "🔗 1. أرسل / جدّد رابطي",
        "fr": "🔗 1. Envoyer / Changer lien",
        "es": "🔗 1. Enviar / Cambiar enlace",
        "zh": "🔗 1. 发送 / 更换链接",
        "pt": "🔗 1. Enviar / Trocar link",
        "ru": "🔗 1. Отправить / Сменить",
        "tr": "🔗 1. Link Gönder / Yenile",
    },
    "btn_next_help": {
        "en": "🤝 2. Help Someone",
        "ar": "🤝 2. ساعد عضواً",
        "fr": "🤝 2. Aider un membre",
        "es": "🤝 2. Ayudar a alguien",
        "zh": "🤝 2. 帮助他人",
        "pt": "🤝 2. Ajudar alguém",
        "ru": "🤝 2. Помочь другу",
        "tr": "🤝 2. Birine Yardım Et",
    },
    "btn_my_status": {
        "en": "📊 3. My Status",
        "ar": "📊 3. حالتي وتقدمي",
        "fr": "📊 3. Mon statut",
        "es": "📊 3. Mi estado",
        "zh": "📊 3. 我的状态",
        "pt": "📊 3. Meu status",
        "ru": "📊 3. Мой статус",
        "tr": "📊 3. Durumum",
    },
    "btn_qr_connect": {
        "en": "📱 4. Connect TikTok",
        "ar": "📱 4. ربط تيك توك",
        "fr": "📱 4. Lier TikTok",
        "es": "📱 4. Conectar TikTok",
        "zh": "📱 4. 绑定 TikTok",
        "pt": "📱 4. Conectar TikTok",
        "ru": "📱 4. Привязать TikTok",
        "tr": "📱 4. TikTok Bağla",
    },
    "btn_set_value": {
        "en": "💰 Set Value",
        "ar": "💰 تعديل القيمة",
        "fr": "💰 Définir valeur",
        "es": "💰 Poner valor",
        "zh": "💰 设置金额",
        "pt": "💰 Definir valor",
        "ru": "💰 Сумма",
        "tr": "💰 Tutar Gir",
    },
    "btn_set_timer": {
        "en": "⏱ Set Timer",
        "ar": "⏱ وقت تيك توك",
        "fr": "⏱ Minuteur",
        "es": "⏱ Tiempo",
        "zh": "⏱ 倒计时",
        "pt": "⏱ Tempo",
        "ru": "⏱ Таймер",
        "tr": "⏱ Süre Gir",
    },
    "btn_clear_value": {
        "en": "🗑 Clear Value & Timer",
        "ar": "🗑 مسح القيمة والوقت",
        "fr": "🗑 Effacer valeur & chrono",
        "es": "🗑 Borrar valor y tiempo",
        "zh": "🗑 清除金额和倒计时",
        "pt": "🗑 Limpar valor e tempo",
        "ru": "🗑 Сбросить сумму и таймер",
        "tr": "🗑 Tutarı ve Süreyi Sil",
    },
    "btn_lb": {
        "en": "🏆 Leaderboard",
        "ar": "🏆 المتصدرون",
        "fr": "🏆 Classement",
        "es": "🏆 Clasificación",
        "zh": "🏆 排行榜",
        "pt": "🏆 Ranking",
        "ru": "🏆 Топ",
        "tr": "🏆 Liderler",
    },
    "btn_proofs": {
        "en": "📸 Winner Proofs",
        "ar": "📸 إثباتات الفوز",
        "fr": "📸 Preuves Gagnants",
        "es": "📸 Pruebas Reales",
        "zh": "📸 中奖实拍",
        "pt": "📸 Provas Reais",
        "ru": "📸 Доказательства",
        "tr": "📸 Kazanan Kanıtları",
    },
    "btn_howto": {
        "en": "❓ Guide",
        "ar": "❓ الشرح",
        "fr": "❓ Guide",
        "es": "❓ Guía",
        "zh": "❓ 指南",
        "pt": "❓ Guia",
        "ru": "❓ Помощь",
        "tr": "❓ Rehber",
    },
    "btn_lang": {
        "en": "🌐 Language",
        "ar": "🌐 اللغة",
        "fr": "🌐 Langue",
        "es": "🌐 Idioma",
        "zh": "🌐 语言",
        "pt": "🌐 Idioma",
        "ru": "🌐 Язык",
        "tr": "🌐 Dil",
    },
    "btn_admin": {
        "en": "🛡 Admin Panel",
        "ar": "🛡 لوحة الإدارة",
        "fr": "🛡 Panneau Admin",
        "es": "🛡 Panel Admin",
        "zh": "🛡 管理面板",
        "pt": "🛡 Painel Admin",
        "ru": "🛡 Админ панель",
        "tr": "🛡 Yönetim Paneli",
    },
    "btn_refresh": {
        "en": "🔄 Refresh",
        "ar": "🔄 تحديث",
        "fr": "🔄 Actualiser",
        "es": "🔄 Actualizar",
        "zh": "🔄 刷新",
        "pt": "🔄 Atualizar",
        "ru": "🔄 Обновить",
        "tr": "🔄 Yenile",
    },
    "btn_menu": {
        "en": "🏠 Main Menu",
        "ar": "🏠 القائمة الرئيسية",
        "fr": "🏠 Menu principal",
        "es": "🏠 Menú principal",
        "zh": "🏠 主菜单",
        "pt": "🏠 Menu principal",
        "ru": "🏠 Главное меню",
        "tr": "🏠 Ana Menü",
    },
    "btn_cancel": {
        "en": "✖️ Cancel",
        "ar": "✖️ إلغاء",
        "fr": "✖️ Annuler",
        "es": "✖️ Cancelar",
        "zh": "✖️ 取消",
        "pt": "✖️ Cancelar",
        "ru": "✖️ Отмена",
        "tr": "✖️ İptal",
    },
    "btn_done": {
        "en": "✅ I helped",
        "ar": "✅ قمت بالمساعدة",
        "fr": "✅ J'ai aidé",
        "es": "✅ Ya ayudé",
        "zh": "✅ 我已助力",
        "pt": "✅ Já ajudei",
        "ru": "✅ Я помог(ла)",
        "tr": "✅ Yardım Ettim",
    },
    "btn_cant_help": {
        "en": "❌ Unsuccessful / Can't help",
        "ar": "❌ لم تنجح / تعذر المساعدة",
        "fr": "❌ Échec / Impossible d'aider",
        "es": "❌ Sin éxito / No pude ayudar",
        "zh": "❌ 助力失败 / 无法助力",
        "pt": "❌ Sem sucesso / Não deu",
        "ru": "❌ Неудачно / Не получилось",
        "tr": "❌ Başarısız / Yardım Edemedim",
    },
    "btn_already_helped": {
        "en": "🔁 Helped this friend before",
        "ar": "🔁 ساعدت هذا الصديق من قبل",
        "fr": "🔁 Déjà aidé cet ami avant",
        "es": "🔁 Ya ayudé a este amigo antes",
        "zh": "🔁 之前已帮过这位好友",
        "pt": "🔁 Já ajudei este amigo antes",
        "ru": "🔁 Уже помогал(а) этому другу",
        "tr": "🔁 Bu arkadaşa daha önce yardım ettim",
    },
    "btn_target_maxed": {
        "en": "✋ TikTok: Reached invite limit",
        "ar": "✋ تيك توك: وصل للحد الأقصى للدعوات",
        "fr": "✋ TikTok : Limite d'invitations",
        "es": "✋ TikTok: Límite de invitaciones",
        "zh": "✋ TikTok：对方已达邀请上限",
        "pt": "✋ TikTok: Limite de convites",
        "ru": "✋ TikTok: Лимит приглашений",
        "tr": "✋ TikTok: Davet limitine ulaştı",
    },
    "btn_daily_cap": {
        "en": "🛑 Reached my daily help limit",
        "ar": "🛑 وصلت للحد اليومي للمساعدات",
        "fr": "🛑 Limite quotidienne atteinte",
        "es": "🛑 Alcancé mi límite diario",
        "zh": "🛑 今日助力次数已达上限",
        "pt": "🛑 Atingi meu limite diário",
        "ru": "🛑 Дневной лимит исчерпан",
        "tr": "🛑 Günlük yardım limitim doldu",
    },
    "btn_skip": {
        "en": "⏭ Skip",
        "ar": "⏭ تخطي",
        "fr": "⏭ Passer",
        "es": "⏭ Saltar",
        "zh": "⏭ 跳过",
        "pt": "⏭ Pular",
        "ru": "⏭ Пропустить",
        "tr": "⏭ Geç",
    },
    "btn_report_fake": {
        "en": "❌ Report fake (didn't count)",
        "ar": "❌ إبلاغ عن غش (لم يُحتسب)",
        "fr": "❌ Signaler un faux (non compté)",
        "es": "❌ Reportar falso (no contó)",
        "zh": "❌ 举报虚假助力",
        "pt": "❌ Denunciar falso (não contou)",
        "ru": "❌ Пожаловаться (не засчитано)",
        "tr": "❌ Sahte Bildir (sayılmadı)",
    },
    "btn_help_counted": {
        "en": "🎉 Yes, it counted!",
        "ar": "🎉 نعم، تم احتسابها!",
        "fr": "🎉 Oui, ça a compté !",
        "es": "🎉 ¡Sí, sí contó!",
        "zh": "🎉 已生效，谢谢！",
        "pt": "🎉 Sim, contou!",
        "ru": "🎉 Да, засчиталось!",
        "tr": "🎉 Evet, sayıldı!",
    },
    "btn_conn_user": {
        "en": "👤 Easiest: By @username",
        "ar": "👤 الأسهل: عبر اسم المستخدم @",
        "fr": "👤 Plus simple : Par @pseudo",
        "es": "👤 Más fácil: Por @usuario",
        "zh": "👤 最简单：输入 @用户名",
        "pt": "👤 Mais fácil: Por @usuario",
        "ru": "👤 Проще всего: По @username",
        "tr": "👤 En Kolay: @kullanıcıadı",
    },
    "btn_conn_qr": {
        "en": "📷 By QR Code (Same Phone)",
        "ar": "📷 عبر رمز QR (نفس الهاتف)",
        "fr": "📷 Par code QR (Même tél.)",
        "es": "📷 Por código QR (Mismo móvil)",
        "zh": "📷 二维码扫码（同手机）",
        "pt": "📷 Por QR Code (Mesmo celular)",
        "ru": "📷 По QR-коду (с того же тел.)",
        "tr": "📷 QR Kod ile (Aynı Telefon)",
    },
    "btn_conn_cookie": {
        "en": "🍪 Advanced: Paste Cookie",
        "ar": "🍪 متقدم: لصق الكوكيز",
        "fr": "🍪 Avancé : Coller cookie",
        "es": "🍪 Avanzado: Pegar cookie",
        "zh": "🍪 高级：粘贴 Cookie",
        "pt": "🍪 Avançado: Colar cookie",
        "ru": "🍪 Продвинутый: Cookie",
        "tr": "🍪 Gelişmiş: Cookie Yapıştır",
    },

    # ── Single Newbie-Friendly Menu Explaining EVERY Button With an Example ──
    "welcome": {
        "en": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>Trade real Slash &amp; Free clicks! Each TikTok account can slash ~2x/day (resets midnight EST).</i>\n\n"
            "<b>YOUR PROGRESS</b>\n"
            "{checklist}\n\n"
            "<b>📖 WHAT EVERY BUTTON DOES (WITH EXAMPLES)</b>\n"
            "• <b>🔗 1. Send / New Link</b> — Add your Slash link or replace an expired one anytime.\n"
            "  <i>Ex: Tap it (or just paste here)</i> <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Help Someone</b> — Slash a member's link in TikTok, then tap <b>✅ I helped</b>.\n"
            "  <i>Ex: Open link → Slash → come back &amp; tap ✅</i>\n"
            "• <b>📊 3. My Status</b> — Track clicks (<code>1/{slots}</code>), change goal, or mark expired.\n"
            "• <b>📱 4. Connect TikTok</b> — Optional! Link your profile (<code>@yourname</code>).\n"
            "• <b>📸 Winner Proofs</b> — Browse real verified wins &amp; screenshots\n"
            "• <b>🏆 Leaderboard</b> · <b>❓ Guide</b> · <b>🌐 Language</b>\n\n"
            "👉 <b>Next step:</b> {next_hint}"
        ),
        "ar": (
            "<b>⚔️ تيك توك سلاش آند فري (Slash 4 Slash)</b>\n"
            "<i>تبادل ضغطات سلاش الحقيقية! كل حساب يمكنه المساعدة مرتين يومياً تقريباً (يتجدد منتصف الليل EST).</i>\n\n"
            "<b>تقدمك الآن</b>\n"
            "{checklist}\n\n"
            "<b>📖 شرح كل زر بالأمثلة</b>\n"
            "• <b>🔗 1. أرسل / جدّد رابطي</b> — أضف رابطك أو استبدله فوراً إذا انتهى.\n"
            "  <i>مثال: الصق هنا مباشرة</i> <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. ساعد عضواً</b> — افتح رابط عضو واضغط سلاش في تيك توك ثم <b>✅ قمت بالمساعدة</b>.\n"
            "  <i>مثال: افتح الرابط ← ساعد ← ارجع واضغط ✅</i>\n"
            "• <b>📊 3. حالتي وتقدمي</b> — راقب المساعدات (<code>1/{slots}</code>) أو استبدل الرابط المنتهي.\n"
            "• <b>📱 4. ربط تيك توك</b> — اختياري! مثال: <code>@yourname</code>\n"
            "• <b>📸 إثباتات الفوز</b> — شاهد أحدث الفائزين واللقطات الحقيقية\n"
            "• <b>🏆 المتصدرون</b> · <b>❓ الشرح</b> · <b>🌐 اللغة</b>\n\n"
            "👉 <b>الخطوة التالية:</b> {next_hint}"
        ),
        "fr": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>Échangez de vrais clics Slash &amp; Free ! (~2 slashs/jour par compte, reset minuit EST).</i>\n\n"
            "<b>VOTRE PROGRESSION</b>\n"
            "{checklist}\n\n"
            "<b>📖 RÔLE DE CHAQUE BOUTON (AVEC EXEMPLES)</b>\n"
            "• <b>🔗 1. Envoyer / Changer lien</b> — Ajouter ou remplacer un lien expiré à tout moment.\n"
            "  <i>Ex : Collez ici</i> <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Aider un membre</b> — Ouvrir, slasher dans TikTok, puis toucher <b>✅ J'ai aidé</b>.\n"
            "  <i>Ex : Ouvrir → Slash → revenir &amp; toucher ✅</i>\n"
            "• <b>📊 3. Mon statut</b> — Aides reçues (<code>1/{slots}</code>), objectif &amp; lien expiré.\n"
            "• <b>📱 4. Lier TikTok</b> — Optionnel ! <i>Ex :</i> <code>@votre_pseudo</code>\n"
            "• <b>📸 Preuves Gagnants</b> — Voir les vraies victoires vérifiées\n"
            "• <b>🏆 Classement</b> · <b>❓ Guide</b> · <b>🌐 Langue</b>\n\n"
            "👉 <b>Prochaine action :</b> {next_hint}"
        ),
        "es": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>¡Intercambia clics reales de Slash &amp; Free! (~2 clics al día por cuenta, reinicia medianoche EST).</i>\n\n"
            "<b>TU PROGRESO</b>\n"
            "{checklist}\n\n"
            "<b>📖 QUÉ HACE CADA BOTÓN (CON EJEMPLOS)</b>\n"
            "• <b>🔗 1. Enviar / Cambiar enlace</b> — Añade o reemplaza un enlace expirado.\n"
            "  <i>Ej: Pega aquí</i> <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Ayudar a alguien</b> — Abre, haz Slash en TikTok y toca <b>✅ Ya ayudé</b>.\n"
            "• <b>📊 3. Mi estado</b> — Ayudas (<code>1/{slots}</code>), meta y enlace expirado.\n"
            "• <b>📱 4. Conectar TikTok</b> — Opcional (<code>@tuusuario</code>)\n"
            "• <b>📸 Pruebas Reales</b> — Ver ganadores y capturas verificadas\n"
            "• <b>🏆 Clasificación</b> · <b>❓ Guía</b> · <b>🌐 Idioma</b>\n\n"
            "👉 <b>Siguiente paso:</b> {next_hint}"
        ),
        "zh": (
            "<b>⚔️ TikTok Slash &amp; Free（免费砍价互助）</b>\n"
            "<i>真实互砍队列！每个账号每天约可帮别人砍 2 次（美东午夜重置）。</i>\n\n"
            "<b>当前进度</b>\n"
            "{checklist}\n\n"
            "<b>📖 按钮功能与示例</b>\n"
            "• <b>🔗 1. 发送 / 更换链接</b> — 随时添加或替换过期链接：<code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. 帮助他人</b> — 打开链接助力后点 <b>✅ 我已助力</b>\n"
            "• <b>📊 3. 我的状态</b> — 查看助力次数（<code>1/{slots}</code>）、调整目标或更换链接\n"
            "• <b>📱 4. 绑定 TikTok</b> — 可选（输入 <code>@用户名</code>）\n"
            "• <b>📸 中奖实拍</b> — 查看最新真实中奖记录与截图\n\n"
            "👉 <b>下一步：</b> {next_hint}"
        ),
        "pt": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>Troque cliques reais no Slash &amp; Free! (~2 ajudas por dia por conta, reseta meia-noite EST).</i>\n\n"
            "<b>SEU PROGRESSO</b>\n"
            "{checklist}\n\n"
            "<b>📖 PARA QUE SERVE CADA BOTÃO</b>\n"
            "• <b>🔗 1. Enviar / Trocar link</b> — Adicione ou troque um link expirado: <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Ajudar alguém</b> — Abra, ajude no TikTok e toque <b>✅ Já ajudei</b>\n"
            "• <b>📊 3. Meu status</b> — Veja ajudas (<code>1/{slots}</code>), meta ou troque o link\n"
            "• <b>📱 4. Conectar TikTok</b> — Opcional (<code>@seuusuario</code>)\n"
            "• <b>📸 Provas Reais</b> — Veja vitórias e prints verificados\n\n"
            "👉 <b>Próximo passo:</b> {next_hint}"
        ),
        "ru": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>Честный взаимообмен кликами Slash &amp; Free (~2 помощи в день на аккаунт, сброс в полночь EST).</i>\n\n"
            "<b>ВАШ ПРОГРЕСС</b>\n"
            "{checklist}\n\n"
            "<b>📖 КНОПКИ И ПРИМЕРЫ</b>\n"
            "• <b>🔗 1. Отправить / Сменить</b> — вставьте или замените ссылку: <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Помочь другу</b> — откройте в TikTok и нажмите <b>✅ Я помог(ла)</b>\n"
            "• <b>📊 3. Мой статус</b> — прогресс (<code>1/{slots}</code>), цель и смена ссылки\n"
            "• <b>📱 4. Привязать TikTok</b> — по желанию (<code>@ваш_ник</code>)\n"
            "• <b>📸 Доказательства</b> — свежие фото и квитанции побед\n\n"
            "👉 <b>Следующий шаг:</b> {next_hint}"
        ),
        "tr": (
            "<b>⚔️ TikTok Slash &amp; Free • Slash 4 Slash</b>\n"
            "<i>Gerçek Slash &amp; Free yardımlaşma! (Hesap başına günde ~2 yardım, EST gece yarısı sıfırlanır).</i>\n\n"
            "<b>İLERLEMENİZ</b>\n"
            "{checklist}\n\n"
            "<b>📖 DÜĞMELER VE ÖRNEKLER</b>\n"
            "• <b>🔗 1. Link Gönder / Yenile</b> — yeni veya süresi biten linki yapıştır: <code>https://www.tiktok.com/d/1/...</code>\n"
            "• <b>🤝 2. Birine Yardım Et</b> — TikTok'ta tıkla ve <b>✅ Yardım Ettim</b>'e bas\n"
            "• <b>📊 3. Durumum</b> — yardımlar (<code>1/{slots}</code>), hedef ve link yenileme\n"
            "• <b>📱 4. TikTok Bağla</b> — isteğe bağlı (<code>@kullanıcıadın</code>)\n"
            "• <b>📸 Kazanan Kanıtları</b> — Gerçek kazanan görsellerini gör\n\n"
            "👉 <b>Sıradaki adım:</b> {next_hint}"
        ),
    },

    "ask_value": {
        "en": "💰 <b>Update Total Value</b>\n\nType the number shown on your TikTok screen.\n<i>Example:</i> <code>42.15</code> or <code>99.41</code>",
        "ar": "💰 <b>تحديث القيمة الإجمالية</b>\n\nاكتب الرقم الظاهر في شاشة تيك توك.\n<i>مثال:</i> <code>42.15</code> أو <code>99.41</code>",
        "fr": "💰 <b>Modifier la valeur totale</b>\n\nEnvoyez le montant affiché sur TikTok.\n<i>Exemple :</i> <code>42.15</code> ou <code>99.41</code>",
        "es": "💰 <b>Actualizar valor total</b>\n\nEscribe el número que ves en TikTok.\n<i>Ejemplo:</i> <code>42.15</code> o <code>99.41</code>",
        "zh": "💰 <b>更新总金额</b>\n\n请输入 TikTok 页面上显示的数字。\n<i>示例：</i> <code>42.15</code> 或 <code>99.41</code>",
        "pt": "💰 <b>Atualizar valor total</b>\n\nDigite o número mostrado no TikTok.\n<i>Exemplo:</i> <code>42.15</code> ou <code>99.41</code>",
        "ru": "💰 <b>Обновить сумму</b>\n\nОтправьте сумму с экрана TikTok.\n<i>Пример:</i> <code>42.15</code> или <code>99.41</code>",
        "tr": "💰 <b>Toplam Tutarı Güncelle</b>\n\nTikTok ekranındaki tutarı yazın.\n<i>Örnek:</i> <code>42.15</code> veya <code>99.41</code>",
    },
    "ask_timer": {
        "en": "⏱ <b>Set TikTok Countdown Timer</b>\n\nType how much time is left in TikTok.\n<i>Examples:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "ar": "⏱ <b>تحديد وقت انتهاء تيك توك</b>\n\nاكتب الوقت المتبقي في تيك توك.\n<i>أمثلة:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "fr": "⏱ <b>Définir le minuteur TikTok</b>\n\nIndiquez le temps restant dans TikTok.\n<i>Exemples :</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "es": "⏱ <b>Configurar tiempo de TikTok</b>\n\nEscribe cuánto tiempo queda en TikTok.\n<i>Ejemplos:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "zh": "⏱ <b>设置 TikTok 倒计时</b>\n\n请输入 TikTok 剩余时间。\n<i>示例：</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "pt": "⏱ <b>Definir tempo do TikTok</b>\n\nDigite quanto tempo falta no TikTok.\n<i>Exemplos:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "ru": "⏱ <b>Установить таймер TikTok</b>\n\nНапишите, сколько времени осталось в TikTok.\n<i>Примеры:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
        "tr": "⏱ <b>TikTok Süresini Ayarla</b>\n\nTikTok'ta kalan süreyi yazın.\n<i>Örnekler:</i> <code>32m</code> · <code>2h 15m</code> · <code>00:32:58</code>",
    },
    "ask_username": {
        "en": "👤 <b>Connect by @username (Easiest)</b>\n\nJust type your TikTok username.\n<i>Example:</i> <code>@yourname</code>",
        "ar": "👤 <b>الربط باسم المستخدم @ (الأسهل)</b>\n\nفقط اكتب اسم حسابك في تيك توك.\n<i>مثال:</i> <code>@yourname</code>",
        "fr": "👤 <b>Connexion par @pseudo (Plus simple)</b>\n\nTapez simplement votre pseudo TikTok.\n<i>Exemple :</i> <code>@yourname</code>",
        "es": "👤 <b>Conectar por @usuario (Más fácil)</b>\n\nSolo escribe tu usuario de TikTok.\n<i>Ejemplo:</i> <code>@yourname</code>",
        "zh": "👤 <b>通过 @用户名 绑定（最简单）</b>\n\n只需发送你的 TikTok 用户名。\n<i>示例：</i> <code>@yourname</code>",
        "pt": "👤 <b>Conectar por @usuario (Mais fácil)</b>\n\nDigite apenas seu @ do TikTok.\n<i>Exemplo:</i> <code>@yourname</code>",
        "ru": "👤 <b>Привязка по @username (Проще всего)</b>\n\nПросто отправьте ваш ник в TikTok.\n<i>Пример:</i> <code>@yourname</code>",
        "tr": "👤 <b>@kullanıcıadı ile Bağla (En Kolay)</b>\n\nSadece TikTok kullanıcı adını yaz.\n<i>Örnek:</i> <code>@yourname</code>",
    },

    "step1_todo": {
        "en": "⬜ <b>Step 1:</b> Send your TikTok invite link",
        "ar": "⬜ <b>الخطوة 1:</b> أرسل رابط الدعوة الخاص بك",
        "fr": "⬜ <b>Étape 1 :</b> Envoyez votre lien d'invitation",
        "es": "⬜ <b>Paso 1:</b> Envía tu enlace de invitación",
        "zh": "⬜ <b>第1步：</b> 发送你的 TikTok 邀请链接",
        "pt": "⬜ <b>Passo 1:</b> Envie seu link de convite",
        "ru": "⬜ <b>Шаг 1:</b> Отправьте свою ссылку TikTok",
        "tr": "⬜ <b>Adım 1:</b> TikTok davet linkini gönder",
    },
    "step1_done": {
        "en": "✅ <b>Step 1:</b> Link active (<code>{code}</code>)",
        "ar": "✅ <b>الخطوة 1:</b> الرابط نشط (<code>{code}</code>)",
        "fr": "✅ <b>Étape 1 :</b> Lien actif (<code>{code}</code>)",
        "es": "✅ <b>Paso 1:</b> Enlace activo (<code>{code}</code>)",
        "zh": "✅ <b>第1步：</b> 链接已保存 (<code>{code}</code>)",
        "pt": "✅ <b>Passo 1:</b> Link ativo (<code>{code}</code>)",
        "ru": "✅ <b>Шаг 1:</b> Ссылка активна (<code>{code}</code>)",
        "tr": "✅ <b>Adım 1:</b> Link aktif (<code>{code}</code>)",
    },
    "step2_todo": {
        "en": "⬜ <b>Step 2:</b> Help 1+ member to enter the draw",
        "ar": "⬜ <b>الخطوة 2:</b> ساعد عضواً واحداً لدخول السحب",
        "fr": "⬜ <b>Étape 2 :</b> Aidez 1+ membre pour entrer au tirage",
        "es": "⬜ <b>Paso 2:</b> Ayuda a 1+ miembro para entrar al sorteo",
        "zh": "⬜ <b>第2步：</b> 至少助力 1 位成员以解锁抽奖",
        "pt": "⬜ <b>Passo 2:</b> Ajude 1+ membro para entrar no sorteio",
        "ru": "⬜ <b>Шаг 2:</b> Помогите 1+ участнику для розыгрыша",
        "tr": "⬜ <b>Adım 2:</b> Çekiliş için en az 1 kişiye yardım et",
    },
    "step2_done": {
        "en": "✅ <b>Step 2:</b> Helped <b>{helps}</b> member(s)",
        "ar": "✅ <b>الخطوة 2:</b> ساعدت <b>{helps}</b> عضو/أعضاء",
        "fr": "✅ <b>Étape 2 :</b> Vous avez aidé <b>{helps}</b> membre(s)",
        "es": "✅ <b>Paso 2:</b> Ayudaste a <b>{helps}</b> miembro(s)",
        "zh": "✅ <b>第2步：</b> 已助力 <b>{helps}</b> 位成员",
        "pt": "✅ <b>Passo 2:</b> Ajudou <b>{helps}</b> membro(s)",
        "ru": "✅ <b>Шаг 2:</b> Вы помогли <b>{helps}</b> участн.",
        "tr": "✅ <b>Adım 2:</b> <b>{helps}</b> kişiye yardım edildi",
    },
    "step3_wait": {
        "en": "⏳ <b>Step 3:</b> {filled}/{needed} helpers received → draw",
        "ar": "⏳ <b>الخطوة 3:</b> وصلت {filled}/{needed} مساعدات ← السحب",
        "fr": "⏳ <b>Étape 3 :</b> {filled}/{needed} aides reçues → tirage",
        "es": "⏳ <b>Paso 3:</b> {filled}/{needed} ayudas recibidas → sorteo",
        "zh": "⏳ <b>第3步：</b> 已获 {filled}/{needed} 次助力 → 进入抽奖",
        "pt": "⏳ <b>Passo 3:</b> {filled}/{needed} ajudas recebidas → sorteio",
        "ru": "⏳ <b>Шаг 3:</b> Получено {filled}/{needed} помощи → розыгрыш",
        "tr": "⏳ <b>Adım 3:</b> {filled}/{needed} yardım alındı → çekiliş",
    },
    "step3_ready": {
        "en": "✅ <b>Step 3:</b> READY ({filled}/{needed}) — in the {hours}h draw!",
        "ar": "✅ <b>الخطوة 3:</b> جاهز ({filled}/{needed}) — دخلت السحب!",
        "fr": "✅ <b>Étape 3 :</b> PRÊT ({filled}/{needed}) — inscrit au tirage !",
        "es": "✅ <b>Paso 3:</b> ¡LISTO ({filled}/{needed}) — en el sorteo!",
        "zh": "✅ <b>第3步：</b> 已就绪 ({filled}/{needed}) — 已进入抽奖！",
        "pt": "✅ <b>Passo 3:</b> PRONTO ({filled}/{needed}) — no sorteio!",
        "ru": "✅ <b>Шаг 3:</b> ГОТОВО ({filled}/{needed}) — вы в розыгрыше!",
        "tr": "✅ <b>Adım 3:</b> HAZIR ({filled}/{needed}) — çekiliştesin!",
    },
    "step3_winner": {
        "en": "🏆 <b>Step 3:</b> Winner! Paste a new link to join again.",
        "ar": "🏆 <b>الخطوة 3:</b> فائز! أرسل رابطاً جديداً للمشاركة مجدداً.",
        "fr": "🏆 <b>Étape 3 :</b> Gagnant ! Envoyez un nouveau lien pour rejouer.",
        "es": "🏆 <b>Paso 3:</b> ¡Ganador! Envía un nuevo enlace para volver.",
        "zh": "🏆 <b>第3步：</b> 已中奖！发送新链接可再次参与。",
        "pt": "🏆 <b>Passo 3:</b> Vencedor! Envie um novo link para jogar.",
        "ru": "🏆 <b>Шаг 3:</b> Победитель! Отправьте новую ссылку.",
        "tr": "🏆 <b>Adım 3:</b> Kazanan! Tekrar katılmak için yeni link gönder.",
    },
    "hint_1": {
        "en": "Tap <b>🔗 1. Send My Link</b> below (or paste your link directly here).",
        "ar": "اضغط <b>🔗 1. أرسل رابطي</b> بالأسفل (أو الصق رابطك هنا مباشرة).",
        "fr": "Appuyez sur <b>🔗 1. Envoyer mon lien</b> (ou collez-le ici).",
        "es": "Toca <b>🔗 1. Enviar mi enlace</b> (o pégalo aquí).",
        "zh": "点击下方 <b>🔗 1. 发送我的链接</b>（或直接粘贴链接发送）。",
        "pt": "Toque em <b>🔗 1. Enviar meu link</b> (ou cole aqui).",
        "ru": "Нажмите <b>🔗 1. Отправить ссылку</b> (или просто вставьте её).",
        "tr": "<b>🔗 1. Linkimi Gönder</b> düğmesine dokunun (veya linki yapıştırın).",
    },
    "hint_2": {
        "en": "Tap <b>🤝 2. Help Someone</b> to help another member.",
        "ar": "اضغط <b>🤝 2. ساعد عضواً</b> لمساعدة أحد الأعضاء.",
        "fr": "Appuyez sur <b>🤝 2. Aider un membre</b> pour aider.",
        "es": "Toca <b>🤝 2. Ayudar a alguien</b> para ayudar.",
        "zh": "点击 <b>🤝 2. 帮助他人</b> 领取任务。",
        "pt": "Toque em <b>🤝 2. Ajudar alguém</b> para ajudar.",
        "ru": "Нажмите <b>🤝 2. Помочь другу</b>, чтобы получить задание.",
        "tr": "Bir üyeye yardım etmek için <b>🤝 2. Birine Yardım Et</b>'e dokunun.",
    },
    "hint_3": {
        "en": "Keep helping daily while your link fills to <b>{needed}/{needed}</b>!",
        "ar": "استمر في المساعدة يومياً حتى يكتمل رابطك <b>{needed}/{needed}</b>!",
        "fr": "Continuez d'aider chaque jour jusqu'à <b>{needed}/{needed}</b> !",
        "es": "¡Sigue ayudando cada día hasta llegar a <b>{needed}/{needed}</b>!",
        "zh": "每天坚持助力他人，直到你的链接集满 <b>{needed}/{needed}</b>！",
        "pt": "Continue ajudando todo dia até completar <b>{needed}/{needed}</b>!",
        "ru": "Помогайте другим каждый день, пока не наберётся <b>{needed}/{needed}</b>!",
        "tr": "Linkin <b>{needed}/{needed}</b> dolana kadar her gün yardım etmeye devam et!",
    },

    "choose_lang": {
        "en": "🌐 <b>Choose your language:</b>",
        "ar": "🌐 <b>اختر لغتك:</b>",
        "fr": "🌐 <b>Choisissez votre langue :</b>",
        "es": "🌐 <b>Elige tu idioma:</b>",
        "zh": "🌐 <b>选择语言：</b>",
        "pt": "🌐 <b>Escolha seu idioma:</b>",
        "ru": "🌐 <b>Выберите язык:</b>",
        "tr": "🌐 <b>Dilinizi seçin:</b>",
    },
    "lang_saved": {
        "en": "🎉 ✅ <b>You're accepted! Language: English</b>\n<i>🔥 Real community, real clicks — let's fill your {slots}/{slots} today!</i>",
        "ar": "🎉 ✅ <b>تم قبولك بنجاح! اللغة: العربية</b>\n<i>🔥 مجتمع حقيقي وضغطات موثقة — لنكمل {slots}/{slots} اليوم!</i>",
        "fr": "🎉 ✅ <b>Bienvenue dans l'équipe ! Langue : Français</b>\n<i>🔥 Vrais membres, vrais clics — remplissons vos {slots}/{slots} !</i>",
        "es": "🎉 ✅ <b>¡Aceptado! Idioma: Español</b>\n<i>🔥 Comunidad real, clics verificados — ¡vamos por tu {slots}/{slots} hoy!</i>",
        "zh": "🎉 ✅ <b>欢迎加入！语言：中文</b>\n<i>🔥 真实互助队列已激活，今天一起冲刺 {slots}/{slots}！</i>",
        "pt": "🎉 ✅ <b>Você está dentro! Idioma: Português</b>\n<i>🔥 Comunidade real, cliques verificados — vamos bater {slots}/{slots}!</i>",
        "ru": "🎉 ✅ <b>Вы в команде! Язык: Русский</b>\n<i>🔥 Честные участники и реальные клики — вперёд к {slots}/{slots}!</i>",
        "tr": "🎉 ✅ <b>Aramıza hoş geldin! Dil: Türkçe</b>\n<i>🔥 Gerçek topluluk, gerçek tıklar — bugün {slots}/{slots} yapalım!</i>",
    },
    "ask_link": {
        "en": (
            "<b>🔗 EASY 1-2-3: HOW TO COPY &amp; PASTE YOUR LINK</b>\n"
            "1️⃣ Open <b>TikTok</b> (or <b>TikTok Pro</b>) on your phone\n"
            "2️⃣ Open your game (Slash, Spin, Tree, Ticket or Pro Gifts) → tap <b>Share / Invite</b>\n"
            "3️⃣ Tap <b>Copy Link</b> → come back here &amp; <b>PASTE</b> it!\n\n"
            "<i>Example:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>\n"
            "💡 <i>You can paste your link directly in chat anytime — no button needed!</i>"
        ),
        "ar": (
            "<b>🔗 طريقة سهلة 1-2-3: كيف تنسخ وترسل رابطك</b>\n"
            "1️⃣ افتح <b>تيك توك</b> (أو <b>TikTok Pro</b>) على هاتفك\n"
            "2️⃣ ادخل إلى لعبتك (سلاش، العجلة، الشجرة، البطاقة أو هدايا برو) ← اضغط <b>مشاركة / دعوة</b>\n"
            "3️⃣ اضغط <b>نسخ الرابط</b> ← ارجع إلى هنا و<b>الصقه</b>!\n\n"
            "<i>مثال:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>\n"
            "💡 <i>يمكنك لصق رابطك مباشرة في المحادثة في أي وقت بدون الحاجة لأي زر!</i>"
        ),
        "fr": (
            "<b>🔗 FACILE 1-2-3 : COMMENT COPIER &amp; COLLER VOTRE LIEN</b>\n"
            "1️⃣ Ouvrez <b>TikTok</b> (ou <b>TikTok Pro</b>) sur votre téléphone\n"
            "2️⃣ Allez dans votre jeu (Slash, Roue, Arbre, Ticket ou Pro) → touchez <b>Partager / Inviter</b>\n"
            "3️⃣ Touchez <b>Copier le lien</b> → revenez ici &amp; <b>COLLEZ-LE</b> !\n\n"
            "<i>Exemple :</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
        "es": (
            "<b>🔗 FÁCIL 1-2-3: CÓMO COPIAR Y PEGAR TU ENLACE</b>\n"
            "1️⃣ Abre <b>TikTok</b> (o <b>TikTok Pro</b>) en tu móvil\n"
            "2️⃣ Entra a tu juego (Slash, Ruleta, Árbol, Ticket o Pro) → toca <b>Compartir / Invitar</b>\n"
            "3️⃣ Toca <b>Copiar enlace</b> → ¡vuelve aquí y <b>PÉGALO</b>!\n\n"
            "<i>Ejemplo:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
        "zh": (
            "<b>🔗 超简单 1-2-3：如何复制并发送你的链接</b>\n"
            "1️⃣ 在手机打开 <b>TikTok</b>（或 <b>TikTok Pro</b>）\n"
            "2️⃣ 进入你的活动（砍价、转盘、果树、门票或 Pro 好礼）→ 点 <b>分享 / 邀请好友</b>\n"
            "3️⃣ 点 <b>复制链接</b> → 回到这里直接 <b>粘贴发送</b>！\n\n"
            "<i>示例：</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
        "pt": (
            "<b>🔗 FÁCIL 1-2-3: COMO COPIAR E COLAR SEU LINK</b>\n"
            "1️⃣ Abra o <b>TikTok</b> (ou <b>TikTok Pro</b>) no celular\n"
            "2️⃣ Entre no jogo (Slash, Roleta, Árvore, Ticket ou Pro) → toque em <b>Compartilhar / Convidar</b>\n"
            "3️⃣ Toque em <b>Copiar link</b> → volte aqui e <b>COLE</b>!\n\n"
            "<i>Exemplo:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
        "ru": (
            "<b>🔗 ПРОСТО 1-2-3: КАК СКОПИРОВАТЬ И ВСТАВИТЬ ССЫЛКУ</b>\n"
            "1️⃣ Откройте <b>TikTok</b> (или <b>TikTok Pro</b>) на телефоне\n"
            "2️⃣ Откройте игру (Slash, Колесо, Дерево, Ticket или Pro) → нажмите <b>Поделиться / Пригласить</b>\n"
            "3️⃣ Нажмите <b>Копировать ссылку</b> → вернитесь и <b>ВСТАВЬТЕ</b> её сюда!\n\n"
            "<i>Пример:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
        "tr": (
            "<b>🔗 KOLAY 1-2-3: LİNKİNİ NASIL KOPYALAYIP YAPIŞTIRIRSIN?</b>\n"
            "1️⃣ Telefonunda <b>TikTok</b> (veya <b>TikTok Pro</b>) uygulamasını aç\n"
            "2️⃣ Oyununa gir (Slash, Çark, Ağaç, Ticket veya Pro) → <b>Paylaş / Davet Et</b>'e dokun\n"
            "3️⃣ <b>Bağlantıyı Kopyala</b>'ya dokun → buraya dönüp <b>YAPIŞTIR</b>!\n\n"
            "<i>Örnek:</i> <code>https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/</code>"
        ),
    },
    "banned": {
        "en": "⛔ You are banned from this bot.",
        "ar": "⛔ تم حظرك من هذا البوت.",
        "fr": "⛔ Vous êtes banni de ce bot.",
        "es": "⛔ Estás bloqueado en este bot.",
        "zh": "⛔ 你已被本机器人封禁。",
        "pt": "⛔ Você foi banido deste bot.",
        "ru": "⛔ Вы заблокированы в этом боте.",
        "tr": "⛔ Bu bottan engellendiniz.",
    },
    "cancelled": {
        "en": "Cancelled.",
        "ar": "تم الإلغاء.",
        "fr": "Annulé.",
        "es": "Cancelado.",
        "zh": "已取消。",
        "pt": "Cancelado.",
        "ru": "Отменено.",
        "tr": "İptal edildi.",
    },
    "link_saved": {
        "en": "<b>✅ Link saved!</b>\nCode: <code>{code}</code>{who}\nHelpers: <b>{filled}/{needed}</b> · Window: <b>{left}</b>\n\nNow help someone in Step 2!",
        "ar": "<b>✅ تم حفظ الرابط!</b>\nالكود: <code>{code}</code>{who}\nالمساعدون: <b>{filled}/{needed}</b> · المدة: <b>{left}</b>\n\nالآن ساعد عضواً في الخطوة 2!",
        "fr": "<b>✅ Lien enregistré !</b>\nCode : <code>{code}</code>{who}\nAides : <b>{filled}/{needed}</b> · Fenêtre : <b>{left}</b>\n\nPassez à l'étape 2 !",
        "es": "<b>✅ ¡Enlace guardado!</b>\nCódigo: <code>{code}</code>{who}\nAyudas: <b>{filled}/{needed}</b> · Tiempo: <b>{left}</b>\n\n¡Ahora ayuda en el Paso 2!",
        "zh": "<b>✅ 链接已保存！</b>\n邀请码：<code>{code}</code>{who}\n助力：<b>{filled}/{needed}</b> · 队列有效期：<b>{left}</b>\n\n现在去第2步帮别人助力吧！",
        "pt": "<b>✅ Link salvo!</b>\nCódigo: <code>{code}</code>{who}\nAjudas: <b>{filled}/{needed}</b> · Prazo: <b>{left}</b>\n\nAgora ajude no Passo 2!",
        "ru": "<b>✅ Ссылка сохранена!</b>\nКод: <code>{code}</code>{who}\nПомощь: <b>{filled}/{needed}</b> · Срок: <b>{left}</b>\n\nПереходите к Шагу 2!",
        "tr": "<b>✅ Link kaydedildi!</b>\nKod: <code>{code}</code>{who}\nYardım: <b>{filled}/{needed}</b> · Süre: <b>{left}</b>\n\nŞimdi Adım 2'de birine yardım et!",
    },
    "dup_link": {
        "en": "⚠️ That link already belongs to another user. Send your own link.",
        "ar": "⚠️ هذا الرابط مسجل لمستخدم آخر. أرسل رابطك الخاص.",
        "fr": "⚠️ Ce lien appartient déjà à un autre membre.",
        "es": "⚠️ Ese enlace ya pertenece a otro usuario.",
        "zh": "⚠️ 该链接已被其他用户使用，请发送你自己的链接。",
        "pt": "⚠️ Esse link já pertence a outro usuário.",
        "ru": "⚠️ Эта ссылка уже используется другим участником.",
        "tr": "⚠️ Bu link başka bir kullanıcıya ait.",
    },
    "task_dm": {
        "en": (
            "<b>🤝 TASK — HELP A MEMBER</b>\n\n"
            "1️⃣ Open this link:\n{url}\n"
            "2️⃣ Tap the help/slash button inside TikTok\n"
            "3️⃣ Come back and tap <b>✅ I helped</b>\n\n"
            "<i>If TikTok blocks it, tap 🚫 (no penalty). Fake clicks = strike.</i>"
        ),
        "ar": (
            "<b>🤝 مهمة — ساعد عضواً</b>\n\n"
            "1️⃣ افتح الرابط:\n{url}\n"
            "2️⃣ اضغط زر المساعدة داخل تيك توك\n"
            "3️⃣ ارجع واضغط <b>✅ قمت بالمساعدة</b>\n\n"
            "<i>إذا رفض تيك توك اضغط 🚫 (بدون مخالفة). الغش = مخالفة.</i>"
        ),
        "fr": (
            "<b>🤝 TÂCHE — AIDEZ UN MEMBRE</b>\n\n"
            "1️⃣ Ouvrez ce lien :\n{url}\n"
            "2️⃣ Cliquez pour aider dans TikTok\n"
            "3️⃣ Revenez et appuyez sur <b>✅ J'ai aidé</b>\n\n"
            "<i>Si TikTok bloque, appuyez sur 🚫 (sans pénalité).</i>"
        ),
        "es": (
            "<b>🤝 TAREA — AYUDA A UN MIEMBRO</b>\n\n"
            "1️⃣ Abre este enlace:\n{url}\n"
            "2️⃣ Toca ayudar dentro de TikTok\n"
            "3️⃣ Vuelve y toca <b>✅ Ya ayudé</b>\n\n"
            "<i>Si TikTok bloquea, toca 🚫 (sin penalización).</i>"
        ),
        "zh": (
            "<b>🤝 任务 — 帮助一位成员</b>\n\n"
            "1️⃣ 打开此链接：\n{url}\n"
            "2️⃣ 在 TikTok 内点击助力按钮\n"
            "3️⃣ 返回点击 <b>✅ 我已助力</b>\n\n"
            "<i>若 TikTok 提示失败或达上限，请点 🚫（不扣分）。虚假点击将被处罚。</i>"
        ),
        "pt": (
            "<b>🤝 TAREFA — AJUDE UM MEMBRO</b>\n\n"
            "1️⃣ Abra este link:\n{url}\n"
            "2️⃣ Toque para ajudar no TikTok\n"
            "3️⃣ Volte e toque em <b>✅ Já ajudei</b>\n\n"
            "<i>Se o TikTok bloquear, toque em 🚫 (sem punição).</i>"
        ),
        "ru": (
            "<b>🤝 ЗАДАНИЕ — ПОМОГИТЕ УЧАСТНИКУ</b>\n\n"
            "1️⃣ Откройте ссылку:\n{url}\n"
            "2️⃣ Нажмите кнопку помощи в TikTok\n"
            "3️⃣ Вернитесь и нажмите <b>✅ Я помог(ла)</b>\n\n"
            "<i>Если TikTok не дал помочь — нажмите 🚫 (без штрафа).</i>"
        ),
        "tr": (
            "<b>🤝 GÖREV — BİR ÜYEYE YARDIM ET</b>\n\n"
            "1️⃣ Bu linki aç:\n{url}\n"
            "2️⃣ TikTok içinde yardım butonuna dokun\n"
            "3️⃣ Geri dön ve <b>✅ Yardım Ettim</b>'e dokun\n\n"
            "<i>TikTok engellerse 🚫 dokun (cezasız). Sahte tıklama = uyarı.</i>"
        ),
    },
    "no_tasks": {
        "en": "⏳ No new links available right now (1 help per link / 24h). I'll notify you as soon as one opens!",
        "ar": "⏳ لا توجد روابط جديدة الآن (مساعدة واحدة لكل رابط كل 24 ساعة). سأراسلك فور توفر مهمة!",
        "fr": "⏳ Aucun nouveau lien disponible (1 aide / lien / 24h). Je vous écris dès qu'une tâche arrive !",
        "es": "⏳ No hay enlaces nuevos ahora (1 ayuda por enlace / 24h). ¡Te avisaré pronto!",
        "zh": "⏳ 暂无新任务（每个链接每 24 小时限助力一次）。有新任务会立刻通知你！",
        "pt": "⏳ Sem novos links agora (1 ajuda por link / 24h). Avisarei assim que surgir!",
        "ru": "⏳ Сейчас нет новых ссылок (1 помощь в 24ч). Я напишу, как только появятся!",
        "tr": "⏳ Şu an yeni görev yok (link başına 24 saatte 1 yardım). Açılınca haber vereceğim!",
    },
    "too_fast": {
        "en": "Too fast! Wait at least {sec}s and open the link in TikTok.",
        "ar": "سريع جداً! انتظر {sec} ثوانٍ على الأقل وافتح الرابط في تيك توك.",
        "fr": "Trop rapide ! Attendez {sec}s et ouvrez le lien dans TikTok.",
        "es": "¡Muy rápido! Espera {sec}s y abre el enlace en TikTok.",
        "zh": "太快了！请至少等待 {sec} 秒并在 TikTok 中打开链接。",
        "pt": "Muito rápido! Espere {sec}s e abra o link no TikTok.",
        "ru": "Слишком быстро! Подождите {sec} сек. и откройте ссылку.",
        "tr": "Çok hızlı! En az {sec} sn bekleyin ve TikTok'ta açın.",
    },
    "ask_screenshot": {
        "en": "📸 Send a screenshot of TikTok's confirmation screen, or tap Cancel.",
        "ar": "📸 أرسل لقطة شاشة لتأكيد تيك توك، أو اضغط إلغاء.",
        "fr": "📸 Envoyez une capture d'écran TikTok, ou Annuler.",
        "es": "📸 Envía captura de confirmación de TikTok, o Cancelar.",
        "zh": "📸 请发送 TikTok 助力成功的截图，或点击取消。",
        "pt": "📸 Envie um print da confirmação do TikTok, ou Cancelar.",
        "ru": "📸 Отправьте скриншот подтверждения из TikTok или Отмена.",
        "tr": "📸 TikTok onay ekran görüntüsünü gönderin veya İptal'e basın.",
    },
    "recorded": {
        "en": "✅ <b>Recorded!</b> Helped <code>{code}</code>. Checking next task…",
        "ar": "✅ <b>تم التسجيل!</b> ساعدت <code>{code}</code>. جاري البحث عن المهمة التالية…",
        "fr": "✅ <b>Enregistré !</b> Aide pour <code>{code}</code>. Tâche suivante…",
        "es": "✅ <b>¡Registrado!</b> Ayuda a <code>{code}</code>. Siguiente tarea…",
        "zh": "✅ <b>已记录！</b> 已助力 <code>{code}</code>，正在检查下一个任务…",
        "pt": "✅ <b>Registrado!</b> Ajudou <code>{code}</code>. Próxima tarefa…",
        "ru": "✅ <b>Засчитано!</b> Помощь для <code>{code}</code>. Ищу следующее задание…",
        "tr": "✅ <b>Kaydedildi!</b> <code>{code}</code> için yardım edildi. Sıradaki görev…",
    },
    "cant_help_recorded": {
        "en": (
            "🚫 Noted — no penalty. Loading next link…\n"
            "💡 <i>Quick fix if TikTok showed an error:</i>\n"
            "• Open inside the <b>TikTok phone app</b> (not browser/PC)\n"
            "• Turn <b>OFF VPN</b> & check TikTok update\n"
            "• Wait 5s for the page, or try after <b>12:00 AM</b> reset"
        ),
        "ar": (
            "🚫 تم التسجيل بدون أي مخالفة. جاري فتح الرابط التالي…\n"
            "💡 <i>حل سريع إذا ظهر خطأ في تيك توك:</i>\n"
            "• افتح داخل <b>تطبيق تيك توك على الهاتف</b> (وليس المتصفح)\n"
            "• أغلق أي <b>VPN</b> وتأكد من تحديث التطبيق\n"
            "• انتظر 5 ثوانٍ أو جرّب بعد تجديد <b>12:00 منتصف الليل</b>"
        ),
        "fr": (
            "🚫 Noté — aucune pénalité. Lien suivant…\n"
            "💡 <i>Astuce rapide si TikTok affiche une erreur :</i>\n"
            "• Ouvrez dans l'<b>appli TikTok mobile</b> (pas le navigateur)\n"
            "• Désactivez le <b>VPN</b> et mettez TikTok à jour\n"
            "• Attendez 5s ou réessayez après <b>minuit</b>"
        ),
        "es": (
            "🚫 Anotado — sin penalización. Cargando siguiente…\n"
            "💡 <i>Solución rápida si TikTok dio error:</i>\n"
            "• Abre en la <b>app móvil de TikTok</b> (no navegador)\n"
            "• Apaga el <b>VPN</b> y actualiza TikTok\n"
            "• Espera 5s o prueba tras el reinicio de <b>12:00 AM</b>"
        ),
        "zh": (
            "🚫 已记录，不扣分。正在加载下一个链接…\n"
            "💡 <i>TikTok 报错快速解决方法：</i>\n"
            "• 请用 <b>手机 TikTok App</b> 打开（勿用网页/电脑）\n"
            "• 关闭 <b>VPN</b> 并检查 App 是否为最新版本\n"
            "• 等 5 秒加载，或等 <b>00:00</b> 额度重置后再试"
        ),
        "pt": (
            "🚫 Anotado — sem punição. Carregando próximo…\n"
            "💡 <i>Solução rápida se o TikTok deu erro:</i>\n"
            "• Abra no <b>app TikTok do celular</b> (não no navegador)\n"
            "• Desative a <b>VPN</b> e atualize o app\n"
            "• Espere 5s ou tente após a virada das <b>00:00</b>"
        ),
        "ru": (
            "🚫 Учтено — без штрафа. Загружаю следующую ссылку…\n"
            "💡 <i>Быстрое решение, если TikTok выдал ошибку:</i>\n"
            "• Откройте в <b>приложении TikTok на телефоне</b> (не в браузере)\n"
            "• Выключите <b>VPN</b> и обновите приложение\n"
            "• Подождите 5с или попробуйте после сброса в <b>00:00</b>"
        ),
        "tr": (
            "🚫 Kaydedildi — ceza yok. Sıradaki link yükleniyor…\n"
            "💡 <i>TikTok hata verdiyse hızlı çözüm:</i>\n"
            "• Tarayıcı/PC değil, <b>telefonda TikTok uygulaması</b> ile açın\n"
            "• <b>VPN</b>'i kapatın ve uygulamayı güncelleyin\n"
            "• 5 sn bekleyin veya <b>00:00</b> sıfırlamasından sonra deneyin"
        ),
    },
    "owner_ping_helped": {
        "en": "🎉 <b>Someone just helped your link!</b>\n• Helper: <b>{helper}</b>\n• Progress: <b>{filled}/{needed}</b>  {bar} ({left} left)\n\n<i>Check TikTok — tap 🎉 if it counted (gives them a bonus!), or ❌ if they didn't help.</i>",
        "ar": "🎉 <b>قام عضو الآن بمساعدة رابطك!</b>\n• المساعد: <b>{helper}</b>\n• التقدم: <b>{filled}/{needed}</b>  {bar} (متبقي {left})\n\n<i>تأكد في تيك توك — اضغط 🎉 إذا احتسبت لمنحه مكافأة، أو ❌ إذا لم يساعد.</i>",
        "fr": "🎉 <b>Un membre vient d'aider votre lien !</b>\n• Membre : <b>{helper}</b>\n• Progrès : <b>{filled}/{needed}</b>  {bar} ({left} restant)\n\n<i>Vérifiez dans TikTok — touchez 🎉 si compté, ou ❌ sinon.</i>",
        "es": "🎉 <b>¡Alguien acaba de ayudar tu enlace!</b>\n• Miembro: <b>{helper}</b>\n• Progreso: <b>{filled}/{needed}</b>  {bar} (faltan {left})\n\n<i>Revisa TikTok — toca 🎉 si contó, o ❌ si no contó.</i>",
        "zh": "🎉 <b>刚刚有成员助力了你的链接！</b>\n• 助力者：<b>{helper}</b>\n• 进度：<b>{filled}/{needed}</b>  {bar}（还差 {left} 次）\n\n<i>请在 TikTok 确认 — 有效请点 🎉 感谢对方，无效请点 ❌ 举报。</i>",
        "pt": "🎉 <b>Alguém acabou de ajudar seu link!</b>\n• Membro: <b>{helper}</b>\n• Progresso: <b>{filled}/{needed}</b>  {bar} (faltam {left})\n\n<i>Confira no TikTok — toque 🎉 se contou, ou ❌ se não contou.</i>",
        "ru": "🎉 <b>Участник только что помог вашей ссылке!</b>\n• Помог(ла): <b>{helper}</b>\n• Прогресс: <b>{filled}/{needed}</b>  {bar} (осталось {left})\n\n<i>Проверьте TikTok — нажмите 🎉, если засчиталось, или ❌ если нет.</i>",
        "tr": "🎉 <b>Bir üye az önce linkine yardım etti!</b>\n• Yardımcı: <b>{helper}</b>\n• İlerleme: <b>{filled}/{needed}</b>  {bar} ({left} kaldı)\n\n<i>TikTok'ta kontrol et — sayıldıysa 🎉 dokun, sayılmadıysa ❌ bildir.</i>",
    },
    "fake_reported_owner": {
        "en": "✅ Reported. Slot removed and helper received a strike.",
        "ar": "✅ تم الإبلاغ وأُلغيت النقطة وسُجلت مخالفة.",
        "fr": "✅ Signalé. Aide retirée et avertissement envoyé.",
        "es": "✅ Reportado. Ayuda retirada y advertencia enviada.",
        "zh": "✅ 已举报，已撤销该次计数并对对方记一次警告。",
        "pt": "✅ Denunciado. Ajuda removida e alerta aplicado.",
        "ru": "✅ Жалоба принята. Помощь снята, выдан штраф.",
        "tr": "✅ Bildirildi. Yardım silindi ve uyarı verildi.",
    },
    "fake_reported_helper": {
        "en": "⚠️ Your help on <code>{code}</code> was reported fake. Strike {n}/3.",
        "ar": "⚠️ تم الإبلاغ عن مساعدتك لـ <code>{code}</code> كغش. مخالفة {n}/3.",
        "fr": "⚠️ Votre aide sur <code>{code}</code> a été signalée fausse. {n}/3.",
        "es": "⚠️ Tu ayuda en <code>{code}</code> fue reportada falsa. {n}/3.",
        "zh": "⚠️ 你对 <code>{code}</code> 的助力被举报为虚假。警告 {n}/3。",
        "pt": "⚠️ Sua ajuda em <code>{code}</code> foi denunciada. Aviso {n}/3.",
        "ru": "⚠️ Ваша помощь для <code>{code}</code> оспорена. Штраф {n}/3.",
        "tr": "⚠️ <code>{code}</code> yardımın sahte bildirildi. Uyarı {n}/3.",
    },
    "connect_menu": {
        "en": (
            "<b>📱 CONNECT TIKTOK (OPTIONAL)</b>\n\n"
            "You do <b>not</b> need to connect an account to use the queue!\n"
            "If you want your profile badge shown, pick the easiest method:\n\n"
            "• <b>👤 By @username</b> — just type <code>@yourname</code> (5 sec)\n"
            "• <b>📷 By QR Code</b> — save image → TikTok Scan → Album\n"
            "• <b>🍪 By Cookie</b> — paste <code>sessionid=...</code>"
        ),
        "ar": (
            "<b>📱 ربط حساب تيك توك (اختياري)</b>\n\n"
            "لا تحتاج لربط حسابك لتلعب أو ترسل رابطك!\n"
            "إذا أردت توثيق ملفك اختر أسهل طريقة:\n\n"
            "• <b>👤 عبر اسم المستخدم @</b> — فقط اكتب <code>@yourname</code> (الأسهل)\n"
            "• <b>📷 عبر رمز QR</b> — احفظ الصورة ← تيك توك ← مسح ← الألبوم\n"
            "• <b>🍪 عبر الكوكيز</b> — أرسل <code>sessionid=...</code>"
        ),
        "fr": (
            "<b>📱 LIER TIKTOK (OPTIONNEL)</b>\n\n"
            "Connexion non obligatoire pour utiliser la file !\n"
            "Choisissez la méthode la plus simple :\n\n"
            "• <b>👤 Par @pseudo</b> — tapez <code>@votre_pseudo</code> (5 sec)\n"
            "• <b>📷 Par QR Code</b> — Enregistrer → TikTok Scanner → Album\n"
            "• <b>🍪 Par Cookie</b> — coller <code>sessionid=...</code>"
        ),
        "es": (
            "<b>📱 CONECTAR TIKTOK (OPCIONAL)</b>\n\n"
            "¡No necesitas conectar cuenta para usar la cola!\n"
            "Elige el método más fácil:\n\n"
            "• <b>👤 Por @usuario</b> — escribe <code>@tuusuario</code> (5 seg)\n"
            "• <b>📷 Por QR</b> — guardar imagen → TikTok Escanear → Álbum\n"
            "• <b>🍪 Por Cookie</b> — pegar <code>sessionid=...</code>"
        ),
        "zh": (
            "<b>📱 绑定 TikTok（可选）</b>\n\n"
            "无需绑定账号即可正常参与互助！\n"
            "如需认证个人资料，请选择最简单的方式：\n\n"
            "• <b>👤 输入 @用户名</b> — 发送 <code>@你的用户名</code>（5秒完成）\n"
            "• <b>📷 二维码扫码</b> — 保存图片 → TikTok 扫一扫 → 相册\n"
            "• <b>🍪 粘贴 Cookie</b> — 发送 <code>sessionid=...</code>"
        ),
        "pt": (
            "<b>📱 CONECTAR TIKTOK (OPCIONAL)</b>\n\n"
            "Não precisa conectar conta para usar a fila!\n"
            "Escolha o método mais fácil:\n\n"
            "• <b>👤 Por @usuario</b> — digite <code>@seuusuario</code> (5 seg)\n"
            "• <b>📷 Por QR Code</b> — salvar imagem → TikTok Escanear → Álbum\n"
            "• <b>🍪 Por Cookie</b> — colar <code>sessionid=...</code>"
        ),
        "ru": (
            "<b>📱 ПРИВЯЗАТЬ TIKTOK (НЕОБЯЗАТЕЛЬНО)</b>\n\n"
            "Для очереди привязка не нужна! Но если хотите значок профиля:\n\n"
            "• <b>👤 По @username</b> — введите <code>@ваш_ник</code> (5 сек)\n"
            "• <b>📷 По QR-коду</b> — сохранить фото → TikTok Скан → Альбом\n"
            "• <b>🍪 Через Cookie</b> — <code>sessionid=...</code>"
        ),
        "tr": (
            "<b>📱 TIKTOK BAĞLA (İSTEĞE BAĞLI)</b>\n\n"
            "Kuyruğu kullanmak için hesap bağlamak gerekmez!\n"
            "En kolay yöntemi seçin:\n\n"
            "• <b>👤 @kullanıcıadı ile</b> — <code>@adın</code> yaz (5 sn)\n"
            "• <b>📷 QR Kod ile</b> — resmi kaydet → TikTok Tara → Albüm\n"
            "• <b>🍪 Cookie ile</b> — <code>sessionid=...</code> yapıştır"
        ),
    },
    "qr_same_phone": {
        "en": "1️⃣ Save QR to Photos\n2️⃣ TikTok → Profile → ☰ → My QR code → Scan\n3️⃣ Tap Album/Photos (top right) → pick image → Confirm!",
        "ar": "1️⃣ احفظ الصورة\n2️⃣ تيك توك ← الملف الشخصي ← ☰ ← رمز QR ← مسح\n3️⃣ اضغط الألبوم واختر الصورة ← تأكيد!",
        "fr": "1️⃣ Enregistrer le QR\n2️⃣ TikTok → Profil → ☰ → Mon QR → Scanner\n3️⃣ Photos/Album (en haut à droite) → Confirmer !",
        "es": "1️⃣ Guarda el QR\n2️⃣ TikTok → Perfil → ☰ → Mi código QR → Escanear\n3️⃣ Toca Álbum/Fotos → elige la imagen → ¡Confirmar!",
        "zh": "1️⃣ 保存二维码到相册\n2️⃣ 打开 TikTok → 个人主页 → ☰ → 我的二维码 → 扫一扫\n3️⃣ 点击右上角相册选择图片 → 确认！",
        "pt": "1️⃣ Salve o QR\n2️⃣ TikTok → Perfil → ☰ → Meu QR → Escanear\n3️⃣ Toque em Álbum/Fotos → escolha a imagem → Confirmar!",
        "ru": "1️⃣ Сохраните QR\n2️⃣ TikTok → Профиль → ☰ → Мой QR → Сканировать\n3️⃣ Выберите из Альбома → Подтвердить!",
        "tr": "1️⃣ QR'ı kaydet\n2️⃣ TikTok → Profil → ☰ → QR Kodum → Tara\n3️⃣ Albüm/Fotoğraflar'dan seç → Onayla!",
    },
    "howto": {
        "en": (
            "<b>❓ FULL GUIDE &amp; REAL TIKTOK RULES</b>\n\n"
            "1️⃣ Tap <b>🔗 1. Send My Link</b> and paste your link.\n"
            "2️⃣ Tap <b>🤝 2. Help Someone</b>, open their link in TikTok, help, then tap <b>✅ I helped</b>.\n"
            "3️⃣ Hit your clicks goal (default <b>{slots}</b> for old/existing accounts — adjustable in <b>📊 My Status → 🎯 Clicks Goal</b>!) &amp; enter the <b>{hours}h</b> draw.\n\n"
            "<b>💡 Old vs New TikTok accounts:</b>\n"
            "• <b>Old/existing accounts</b> give smaller cuts (~5–10+ clicks for smaller carts, 15–20+ for larger carts)\n"
            "• Near ~98–99%, switch <b>Link mode</b> in Status to <b>🆕 Needs New User</b>\n\n"
            "<b>🛡 Fairness rules:</b>\n"
            "• 1 help per link every 24h · ~2 slashes/day per account\n"
            "• <b>❌ Report fake</b> removes fake clicks · 3 strikes = auto-ban"
        ),
        "ar": (
            "<b>❓ الدليل الكامل وقوانين تيك توك الحقيقية</b>\n\n"
            "1️⃣ اضغط <b>🔗 1. أرسل رابطي</b> والصق رابطك.\n"
            "2️⃣ اضغط <b>🤝 2. ساعد عضواً</b>، افتح الرابط في تيك توك، ساعد، ثم اضغط <b>✅ قمت بالمساعدة</b>.\n"
            "3️⃣ أكمل هدفك (الافتراضي <b>{slots}</b> للحسابات القديمة — قابل للتعديل من <b>📊 حالتي</b>) وادخل سحب <b>{hours} ساعة</b>!\n\n"
            "<b>💡 الحسابات القديمة مقابل الجديدة:</b>\n"
            "• الحسابات القديمة تعطي خصماً أصغر (~5–10+ ضغطات أو 15–20+ للسلات الكبيرة)\n"
            "• عند ~98–99% غيّر الوضع في حالتي إلى <b>🆕 مستخدم جديد</b>\n\n"
            "<b>🛡 قوانين النزاهة:</b>\n"
            "• مساعدة واحدة لكل رابط كل 24 ساعة · 3 مخالفات = حظر تلقائي"
        ),
        "fr": (
            "<b>❓ GUIDE COMPLET &amp; RÈGLES TIKTOK RÉELLES</b>\n\n"
            "1️⃣ Touchez <b>🔗 1. Envoyer mon lien</b> et collez votre lien.\n"
            "2️⃣ Touchez <b>🤝 2. Aider un membre</b>, ouvrez dans TikTok, aidez, puis touchez <b>✅ J'ai aidé</b>.\n"
            "3️⃣ Atteignez votre objectif (défaut <b>{slots}</b> pour comptes existants — modifiable dans <b>📊 Mon statut</b>) pour le tirage (<b>{hours}h</b>) !\n\n"
            "<b>💡 Anciens vs Nouveaux comptes :</b>\n"
            "• Les comptes existants donnent de petits retraits (~5–10+ clics, ou 15–20+ gros paniers)\n"
            "• À ~98–99%, activez <b>🆕 Nouvel utilisateur</b> dans Mon statut\n\n"
            "<b>🛡 Règles :</b> 1 aide/lien/24h · 3 avertissements = bannissement auto"
        ),
        "es": (
            "<b>❓ GUÍA COMPLETA Y REGLAS REALES DE TIKTOK</b>\n\n"
            "1️⃣ Toca <b>🔗 1. Enviar mi enlace</b> y pega tu enlace.\n"
            "2️⃣ Toca <b>🤝 2. Ayudar a alguien</b>, abre en TikTok, ayuda y toca <b>✅ Ya ayudé</b>.\n"
            "3️⃣ Alcanza tu meta (por defecto <b>{slots}</b> clics de cuentas existentes, editable en <b>📊 Mi estado</b>) para entrar al sorteo de <b>{hours}h</b>.\n\n"
            "<b>💡 Cuentas antiguas vs nuevas:</b>\n"
            "• Cuentas existentes dan cortes pequeños (~5–10+ clics; 15–20+ si el valor es alto)\n"
            "• Al llegar a ~98–99%, cambia a <b>🆕 Usuario Nuevo</b> en Mi estado"
        ),
        "zh": (
            "<b>❓ 完整指南与 TikTok 真实规则</b>\n\n"
            "1️⃣ 点击 <b>🔗 1. 发送我的链接</b> 并粘贴链接。\n"
            "2️⃣ 点击 <b>🤝 2. 帮助他人</b>，打开助力后点 <b>✅ 我已助力</b>。\n"
            "3️⃣ 达到目标次数（老号默认 <b>{slots}</b> 次，可在 <b>📊 我的状态</b> 调整）即可进入 <b>{hours}小时</b>抽奖！\n\n"
            "<b>💡 老号与新号说明：</b>\n"
            "• 已注册老号单次砍价较少（小额约需 5–10+ 次，高额约 15–20+ 次）\n"
            "• 接近 98–99% 时可在状态页切换为 <b>🆕 仅限新用户</b>"
        ),
        "pt": (
            "<b>❓ GUIA COMPLETO E REGRAS REAIS DO TIKTOK</b>\n\n"
            "1️⃣ Toque em <b>🔗 1. Enviar meu link</b> e cole seu link.\n"
            "2️⃣ Toque em <b>🤝 2. Ajudar alguém</b>, ajude no TikTok e toque em <b>✅ Já ajudei</b>.\n"
            "3️⃣ Atinja sua meta (padrão <b>{slots}</b> cliques de contas antigas, ajustável em <b>📊 Meu status</b>) para entrar no sorteio de <b>{hours}h</b>!\n\n"
            "<b>💡 Contas antigas vs novas:</b>\n"
            "• Contas antigas dão cortes menores (~5–10+ cliques; 15–20+ em valores altos)\n"
            "• Em ~98–99%, mude para <b>🆕 Usuário Novo</b> em Meu status"
        ),
        "ru": (
            "<b>❓ ПОЛНОЕ РУКОВОДСТВО И ПРАВИЛА TIKTOK</b>\n\n"
            "1️⃣ Нажмите <b>🔗 1. Отправить ссылку</b> и вставьте её.\n"
            "2️⃣ Нажмите <b>🤝 2. Помочь другу</b>, помогите в TikTok и нажмите <b>✅ Я помог(ла)</b>.\n"
            "3️⃣ Наберите цель (по умолч. <b>{slots}</b> для старых аккаунтов — настраивается в <b>📊 Мой статус</b>) для розыгрыша (<b>{hours}ч</b>)!\n\n"
            "<b>💡 Старые и новые аккаунты:</b>\n"
            "• Старые аккаунты снимают меньше (~5–10+ кликов, до 15–20+ при крупной корзине)\n"
            "• На ~98–99% переключите режим в Статусе на <b>🆕 Нужен новичок</b>"
        ),
        "tr": (
            "<b>❓ TAM REHBER VE GERÇEK TIKTOK KURALLARI</b>\n\n"
            "1️⃣ <b>🔗 1. Linkimi Gönder</b>'e dokun ve linkini yapıştır.\n"
            "2️⃣ <b>🤝 2. Birine Yardım Et</b>'e dokun, TikTok'ta yardım et ve <b>✅ Yardım Ettim</b>'e bas.\n"
            "3️⃣ Hedefine ulaş (eski hesaplar için varsayılan <b>{slots}</b> — <b>📊 Durumum</b>'dan değiştirilebilir!) ve <b>{hours}s</b> çekilişe katıl.\n\n"
            "<b>💡 Eski vs Yeni Hesaplar:</b>\n"
            "• Eski hesaplar küçük indirim verir (~5–10+ tık, yüksek tutarda 15–20+)\n"
            "• %98–99'da Durumum'dan <b>🆕 Yeni Kullanıcı</b> moduna geç"
        ),
    },
    "no_target_yet": {
        "en": "You haven't added a link yet! Tap <b>🔗 1. Send My Link</b> below (or paste your link directly here).",
        "ar": "لم تضف رابطك بعد! اضغط <b>🔗 1. أرسل رابطي</b> بالأسفل (أو الصقه هنا).",
        "fr": "Aucun lien ajouté ! Touchez <b>🔗 1. Envoyer mon lien</b> ci-dessous (ou collez-le ici).",
        "es": "¡Aún no agregaste enlace! Toca <b>🔗 1. Enviar mi enlace</b> abajo (o pégalo aquí).",
        "zh": "你还没有添加链接！请点击下方 <b>🔗 1. 发送我的链接</b>（或直接粘贴）。",
        "pt": "Você ainda não adicionou link! Toque em <b>🔗 1. Enviar meu link</b> abaixo (ou cole aqui).",
        "ru": "Вы ещё не добавили ссылку! Нажмите <b>🔗 1. Отправить ссылку</b> ниже (или вставьте её).",
        "tr": "Henüz link eklemedin! Aşağıdan <b>🔗 1. Linkimi Gönder</b>'e dokun (veya yapıştır).",
    },
    "lb_empty": {
        "en": "<b>🏆 Leaderboard</b>\n\nEmpty for now.",
        "ar": "<b>🏆 المتصدرون</b>\n\nفارغة حالياً.",
        "fr": "<b>🏆 Classement</b>\n\nVide pour l'instant.",
        "es": "<b>🏆 Clasificación</b>\n\nVacío por ahora.",
        "zh": "<b>🏆 排行榜</b>\n\n暂无数据。",
        "pt": "<b>🏆 Ranking</b>\n\nVazio por enquanto.",
        "ru": "<b>🏆 Топ помощников</b>\n\nПока пусто.",
        "tr": "<b>🏆 Lider Tablosu</b>\n\nŞimdilik boş.",
    },
    "lb_title": {
        "en": "<b>🏆 Top Helpers</b>\n",
        "ar": "<b>🏆 أفضل المساعدين</b>\n",
        "fr": "<b>🏆 Meilleurs Contributeurs</b>\n",
        "es": "<b>🏆 Mejores Ayudantes</b>\n",
        "zh": "<b>🏆 助力排行榜</b>\n",
        "pt": "<b>🏆 Maiores Ajudantes</b>\n",
        "ru": "<b>🏆 Топ помощников</b>\n",
        "tr": "<b>🏆 En İyi Yardımcılar</b>\n",
    },
    "hero_welcome": {
        "en": (
            "🎉 <b>WELCOME TO TIKTOK SLASH &amp; FREE • SLASH 4 SLASH!</b> ⚔️🔥\n\n"
            "👋 Glad you're here, <b>{name}</b>! You're officially welcomed into a real 1-to-1 community where everyday members finish their Slash &amp; Free cards together.\n\n"
            "✨ <b>WHY YOU CAN TRUST THIS QUEUE FROM DAY ONE:</b>\n"
            "• Every link is verified live &amp; every tap goes through our click-gate shield\n"
            "• Real members build steady daily progress — zero bots, transparent proofs\n\n"
            "🚀 <b>HOW YOUR WIN STARTS IN 3 SIMPLE STEPS:</b>\n"
            "1️⃣ Paste your TikTok link (takes 10 seconds)\n"
            "2️⃣ Help ~2 members/day &amp; grow your rank points\n"
            "3️⃣ Reach your goal ({slots}/{slots} or custom) → enter the daily draw 🏆\n\n"
            "📊 <b>LIVE RIGHT NOW:</b> 👥 <b>{users}</b> members · 🤝 <b>{helps}</b> helps · 🏆 <b>{winners}</b> wins\n\n"
            "🌐 <b>Tap your language below to begin (اختَر لغتك · Langue · Idioma):</b>"
        ),
        "ar": (
            "🎉 <b>مرحباً بك في TikTok Slash &amp; Free • تبادل السلاش الحقيقي!</b> ⚔️🔥\n\n"
            "👋 أهلاً بك يا <b>{name}</b>! تم الترحيب بك الآن في مجتمع 1-إلى-1 الحقيقي حيث يكمل الأعضاء بطاقاتهم معاً خطوة بخطوة.\n\n"
            "✨ <b>لماذا تطمئن وتثق بهذه القائمة من اللحظة الأولى:</b>\n"
            "• فحص مباشر لصلاحية كل رابط وحماية كاملة ضد الضغطات الوهمية\n"
            "• تقدم حقيقي ومستمر وإثباتات فوز واضحة للجميع\n\n"
            "🚀 <b>ابدأ طريق الفوز في 3 خطوات سهلة:</b>\n"
            "1️⃣ الصق رابط تيك توك الخاص بك (10 ثوانٍ)\n"
            "2️⃣ ساعد ~2 أعضاء يومياً وارفع نقاطك ومستواك\n"
            "3️⃣ أكمل هدفك (<b>{slots}/{slots}</b>) ← ادخل السحب اليومي 🏆\n\n"
            "📊 <b>مباشر الآن:</b> 👥 <b>{users}</b> عضو · 🤝 <b>{helps}</b> مساعدة · 🏆 <b>{winners}</b> فوز\n\n"
            "🌐 <b>اضغط على لغتك بالأسفل للبدء فوراً:</b>"
        ),
        "fr": (
            "🎉 <b>BIENVENUE SUR TIKTOK SLASH &amp; FREE • SLASH 4 SLASH !</b> ⚔️🔥\n\n"
            "👋 Ravi de vous accueillir, <b>{name}</b> ! Vous rejoignez une vraie communauté 1-à-1 où chacun s'entraide pour terminer sa carte.\n\n"
            "✨ <b>POURQUOI AVOIR TOTALEMENT CONFIANCE :</b>\n"
            "• Vérification en direct de chaque lien &amp; contrôle anti-triche\n"
            "• Progrès réel jour après jour &amp; preuves vérifiées publiques\n\n"
            "🚀 <b>3 ÉTAPES SIMPLES POUR GAGNER :</b>\n"
            "1️⃣ Collez votre lien TikTok (10 secondes)\n"
            "2️⃣ Aidez ~2 membres/jour et gagnez des points de rang\n"
            "3️⃣ Atteignez votre objectif (<b>{slots}/{slots}</b>) → tirage quotidien 🏆\n\n"
            "📊 <b>EN DIRECT :</b> 👥 <b>{users}</b> membres · 🤝 <b>{helps}</b> aides · 🏆 <b>{winners}</b> victoires\n\n"
            "🌐 <b>Touchez votre langue ci-dessous pour commencer :</b>"
        ),
        "es": (
            "🎉 <b>¡BIENVENIDO A TIKTOK SLASH &amp; FREE • SLASH 4 SLASH!</b> ⚔️🔥\n\n"
            "👋 ¡Nos alegra tenerte, <b>{name}</b>! Ya eres parte de la comunidad real 1 a 1 donde todos avanzan juntos.\n\n"
            "✨ <b>CONFIANZA TOTAL DESDE EL PRIMER DÍA:</b>\n"
            "• Verificación en vivo de enlaces y control contra clics falsos\n"
            "• Progreso real cada día y muro público de ganadores verificados\n\n"
            "🚀 <b>EMPIEZA EN 3 PASOS FÁCILES:</b>\n"
            "1️⃣ Pega tu enlace TikTok (en 10 segundos)\n"
            "2️⃣ Ayuda a ~2 miembros/día y sube tu nivel\n"
            "3️⃣ Llega a tu meta (<b>{slots}/{slots}</b>) → sorteo diario 🏆\n\n"
            "📊 <b>EN VIVO:</b> 👥 <b>{users}</b> miembros · 🤝 <b>{helps}</b> ayudas · 🏆 <b>{winners}</b> premios\n\n"
            "🌐 <b>Toca tu idioma abajo para comenzar:</b>"
        ),
        "zh": (
            "🎉 <b>欢迎来到 TIKTOK SLASH &amp; FREE 免费砍价互助！</b> ⚔️🔥\n\n"
            "👋 欢迎你，<b>{name}</b>！你已加入真实 1v1 互助社区，每天一步步稳步完成砍价目标。\n\n"
            "✨ <b>为什么你可以完全放心：</b>\n"
            "• 所有链接实时有效性校验，严格过滤虚假点击\n"
            "• 真实成员每日互助，公开可查的真实获奖凭证\n\n"
            "🚀 <b>3 步开启你的互助之旅：</b>\n"
            "1️⃣ 粘贴你的 TikTok 链接（只需10秒）\n"
            "2️⃣ 每天助力 ~2 位成员并提升个人等级\n"
            "3️⃣ 集满目标（<b>{slots}/{slots}</b>）→ 进入每日抽奖 🏆\n\n"
            "📊 <b>实时数据：</b> 👥 <b>{users}</b> 成员 · 🤝 <b>{helps}</b> 助力 · 🏆 <b>{winners}</b> 获奖\n\n"
            "🌐 <b>请直接点击下方语言开始使用：</b>"
        ),
        "pt": (
            "🎉 <b>BEM-VINDO AO TIKTOK SLASH &amp; FREE • SLASH 4 SLASH!</b> ⚔️🔥\n\n"
            "👋 Olá, <b>{name}</b>! Você entrou em uma comunidade real 1 para 1 onde todos se ajudam a completar o card.\n\n"
            "✨ <b>CONFIANÇA TOTAL DESDE O INÍCIO:</b>\n"
            "• Verificação ao vivo de links e bloqueio contra cliques falsos\n"
            "• Progresso diário transparente e mural de provas reais\n\n"
            "🚀 <b>COMECE EM 3 PASSOS SIMPLES:</b>\n"
            "1️⃣ Cole seu link TikTok (10 segundos)\n"
            "2️⃣ Ajude ~2 membros/dia e suba no ranking\n"
            "3️⃣ Chegue à meta (<b>{slots}/{slots}</b>) → sorteio diário 🏆\n\n"
            "📊 <b>AO VIVO:</b> 👥 <b>{users}</b> membros · 🤝 <b>{helps}</b> ajudas · 🏆 <b>{winners}</b> vitórias\n\n"
            "🌐 <b>Toque no seu idioma abaixo para começar:</b>"
        ),
        "ru": (
            "🎉 <b>ДОБРО ПОЖАЛОВАТЬ В TIKTOK SLASH &amp; FREE!</b> ⚔️🔥\n\n"
            "👋 Рады видеть вас, <b>{name}</b>! Вы в честном сообществе 1-на-1, где участники реально помогают друг другу дойти до цели.\n\n"
            "✨ <b>ПОЧЕМУ ЗДЕСЬ МОЖНО ДОВЕРЯТЬ:</b>\n"
            "• Живая проверка ссылок и защита от фейковых кликов\n"
            "• Реальный ежедневный прогресс и открытая стена побед\n\n"
            "🚀 <b>СТАРТ ЗА 3 ПРОСТЫХ ШАГА:</b>\n"
            "1️⃣ Вставьте ссылку TikTok (10 секунд)\n"
            "2️⃣ Помогите ~2 участникам/день и копите очки ранга\n"
            "3️⃣ Наберите цель (<b>{slots}/{slots}</b>) → ежедневный розыгрыш 🏆\n\n"
            "📊 <b>СЕЙЧАС:</b> 👥 <b>{users}</b> чел. · 🤝 <b>{helps}</b> помощей · 🏆 <b>{winners}</b> побед\n\n"
            "🌐 <b>Нажмите на ваш язык ниже, чтобы начать:</b>"
        ),
        "tr": (
            "🎉 <b>TIKTOK SLASH &amp; FREE'YE HOŞ GELDİN!</b> ⚔️🔥\n\n"
            "👋 Aramıza katıldığına sevindik, <b>{name}</b>! Herkesin birbirine gerçek tıklama ile destek olduğu 1'e 1 topluluğumuza hoş geldin.\n\n"
            "✨ <b>İLK GÜNDEN TAM GÜVEN:</b>\n"
            "• Her link canlı doğrulanır, sahte tıklamalar engellenir\n"
            "• Şeffaf günlük ilerleme ve gerçek kazanan kanıtları\n\n"
            "🚀 <b>3 KOLAY ADIMDA BAŞLA:</b>\n"
            "1️⃣ TikTok linkini yapıştır (10 saniye)\n"
            "2️⃣ Günde ~2 üyeye yardım et &amp; sıralamada yüksel\n"
            "3️⃣ Hedefe ulaş (<b>{slots}/{slots}</b>) → günlük çekiliş 🏆\n\n"
            "📊 <b>CANLI VERİ:</b> 👥 <b>{users}</b> üye · 🤝 <b>{helps}</b> yardım · 🏆 <b>{winners}</b> kazanan\n\n"
            "🌐 <b>Başlamak için aşağıdan dilini seç:</b>"
        ),
    },
    "proofs_empty": {
        "en": (
            "<b>📸 VERIFIED WINNER PROOFS WALL</b>\n\n"
            "📊 Live totals: 👥 <b>{users}</b> members · 🤝 <b>{helps}</b> real helps · 🏆 <b>{winners}</b> wins\n\n"
            "Every confirmed daily winner gets an automatic <b>Verified Draw Receipt</b> here, plus real TikTok reward screenshots uploaded by winners!\n\n"
            "🚀 <i>Submit your link &amp; help 1 member today to claim one of the very first verified spots!</i>"
        ),
        "ar": (
            "<b>📸 حائط إثباتات الفائزين الموثقة</b>\n\n"
            "📊 الإجمالي المباشر: 👥 <b>{users}</b> عضو · 🤝 <b>{helps}</b> مساعدة · 🏆 <b>{winners}</b> فائز\n\n"
            "يحصل كل فائز مؤكد على <b>إيصال سحب موثق</b> هنا تلقائياً بالإضافة إلى لقطات شاشة الجوائز الحقيقية!\n\n"
            "🚀 <i>أرسل رابطك وساعد عضواً اليوم لتكون من أوائل الفائزين الموثقين!</i>"
        ),
        "fr": (
            "<b>📸 MUR DES PREUVES GAGNANTES</b>\n\n"
            "📊 En direct : 👥 <b>{users}</b> membres · 🤝 <b>{helps}</b> aides · 🏆 <b>{winners}</b> gagnants\n\n"
            "Chaque gagnant confirmé reçoit ici un <b>Reçu de Tirage Vérifié</b> automatique ainsi que ses vraies captures TikTok !\n\n"
            "🚀 <i>Ajoutez votre lien aujourd'hui pour décrocher les premières victoires vérifiées !</i>"
        ),
        "es": (
            "<b>📸 MURO DE PRUEBAS VERIFICADAS</b>\n\n"
            "📊 En vivo: 👥 <b>{users}</b> miembros · 🤝 <b>{helps}</b> ayudas · 🏆 <b>{winners}</b> ganadores\n\n"
            "Cada ganador verificado recibe aquí su <b>Recibo Verificado</b> automático junto a capturas reales de TikTok.\n\n"
            "🚀 <i>¡Envía tu enlace hoy y sé de los primeros ganadores verificados!</i>"
        ),
        "zh": (
            "<b>📸 真实中奖实拍墙</b>\n\n"
            "📊 实时数据：👥 <b>{users}</b> 成员 · 🤝 <b>{helps}</b> 助力 · 🏆 <b>{winners}</b> 获奖\n\n"
            "每位确认获奖的成员都会在这里生成<b>真实抽奖凭证</b>并可上传 TikTok 领奖截图！\n\n"
            "🚀 <i>立即提交你的链接，抢先成为首批真实中奖成员！</i>"
        ),
        "pt": (
            "<b>📸 MURAL DE PROVAS VERIFICADAS</b>\n\n"
            "📊 Ao vivo: 👥 <b>{users}</b> membros · 🤝 <b>{helps}</b> ajudas · 🏆 <b>{winners}</b> vencedores\n\n"
            "Cada vencedor confirmado ganha um <b>Recibo Verificado</b> automático aqui além de prints reais!\n\n"
            "🚀 <i>Envie seu link hoje para conquistar as primeiras vitórias!</i>"
        ),
        "ru": (
            "<b>📸 СТЕНА ПРОВЕРЕННЫХ ПОБЕД</b>\n\n"
            "📊 Сейчас: 👥 <b>{users}</b> чел. · 🤝 <b>{helps}</b> помощей · 🏆 <b>{winners}</b> побед\n\n"
            "Каждый подтверждённый победитель автоматически получает здесь <b>Квитанцию розыгрыша</b> и может прикрепить скриншот приза!\n\n"
            "🚀 <i>Отправьте ссылку сегодня и станьте одним из первых победителей!</i>"
        ),
        "tr": (
            "<b>📸 DOĞRULANMIŞ KAZANAN KANITLARI</b>\n\n"
            "📊 Canlı: 👥 <b>{users}</b> üye · 🤝 <b>{helps}</b> yardım · 🏆 <b>{winners}</b> kazanan\n\n"
            "Onaylanan her kazanan burada otomatik <b>Doğrulanmış Çekiliş Makbuzu</b> ve gerçek ödül ekran görüntüsü yayınlar!\n\n"
            "🚀 <i>İlk kazananlardan biri olmak için bugün linkini gönder!</i>"
        ),
    },
    "btn_replace_link": {
        "en": "⏰ Link Expired? Put New Link",
        "ar": "⏰ انتهى الرابط؟ أضف رابطاً جديداً",
        "fr": "⏰ Lien expiré ? Nouveau lien",
        "es": "⏰ ¿Expiró? Poner nuevo enlace",
        "zh": "⏰ 链接过期？换新链接",
        "pt": "⏰ Expirou? Colocar novo link",
        "ru": "⏰ Истекла? Новая ссылка",
        "tr": "⏰ Süresi Bitti mi? Yeni Link Koy",
    },
    "btn_still_active": {
        "en": "✅ Yes, Still Active",
        "ar": "✅ نعم، ما زال نشطاً",
        "fr": "✅ Oui, toujours actif",
        "es": "✅ Sí, sigue activo",
        "zh": "✅ 仍有效，继续排队",
        "pt": "✅ Sim, ainda ativo",
        "ru": "✅ Да, ещё активна",
        "tr": "✅ Evet, Hâlâ Aktif",
    },
    "alive_check_msg": {
        "en": "⏰ <b>Quick Check:</b> Is your TikTok link (<code>{code}</code>) still active?\n\n• If it's still running in TikTok → tap <b>✅ Yes, Still Active</b>.\n• If TikTok ended/expired it → tap below to paste your new link!",
        "ar": "⏰ <b>فحص سريع:</b> هل ما زال رابط تيك توك (<code>{code}</code>) شغالاً؟\n\n• إذا كان لا يزال نشطاً → اضغط <b>✅ نعم، ما زال نشطاً</b>.\n• إذا انتهى في تيك توك → اضغط بالأسفل لإرسال رابط جديد!",
        "fr": "⏰ <b>Vérification rapide :</b> Votre lien TikTok (<code>{code}</code>) est-il toujours actif ?\n\n• Toujours actif → touchez <b>✅ Oui, toujours actif</b>.\n• Expiré dans TikTok → touchez ci-dessous pour mettre le nouveau !",
        "es": "⏰ <b>Revisión rápida:</b> ¿Tu enlace TikTok (<code>{code}</code>) sigue activo?\n\n• Si sigue activo → toca <b>✅ Sí, sigue activo</b>.\n• Si ya expiró en TikTok → toca abajo para pegar el nuevo.",
        "zh": "⏰ <b>快速确认：</b> 你的 TikTok 链接 (<code>{code}</code>) 目前还有效吗？\n\n• 如果仍有效 → 点击 <b>✅ 仍有效，继续排队</b>。\n• 如果已在 TikTok 过期 → 点击下方直接更换新链接！",
        "pt": "⏰ <b>Checagem rápida:</b> Seu link TikTok (<code>{code}</code>) ainda está ativo?\n\n• Se ainda estiver ativo → toque em <b>✅ Sim, ainda ativo</b>.\n• Se expirou no TikTok → toque abaixo para colar o novo!",
        "ru": "⏰ <b>Быстрая проверка:</b> Ваша ссылка TikTok (<code>{code}</code>) ещё активна?\n\n• Если работает → нажмите <b>✅ Да, ещё активна</b>.\n• Если уже истекла → нажмите ниже, чтобы вставить новую!",
        "tr": "⏰ <b>Hızlı Kontrol:</b> TikTok linkin (<code>{code}</code>) hâlâ aktif mi?\n\n• Aktifse → <b>✅ Evet, Hâlâ Aktif</b>'e dokun.\n• Süresi bittiyse → yeni linkini yapıştırmak için aşağıya dokun!",
    },
    "fallback_hint": {
        "en": "Tap a button below or paste your TikTok link directly:",
        "ar": "اختر زراً من الأسفل أو الصق رابط تيك توك مباشرة:",
        "fr": "Touchez un bouton ci-dessous ou collez votre lien TikTok :",
        "es": "Toca un botón abajo o pega tu enlace de TikTok:",
        "zh": "请点击下方按钮，或直接粘贴你的 TikTok 链接：",
        "pt": "Toque em um botão abaixo ou cole seu link do TikTok:",
        "ru": "Нажмите кнопку ниже или вставьте ссылку TikTok:",
        "tr": "Aşağıdaki düğmeye dokunun veya TikTok linkinizi yapıştırın:",
    },
    "nudge_pending": {
        "en": "⏰ <b>Friendly Reminder — Your turn to slash!</b>\n\nTarget <code>{code}</code> is waiting for your tap. One quick click moves the queue forward &amp; boosts your priority points (+5 pts)!\n\n👇 Tap below to open it right on your phone:",
        "ar": "⏰ <b>تذكير لطيف — حان دورك للمساعدة!</b>\n\nالرابط <code>{code}</code> بانتظار ضغطتك. مساعدة واحدة سريعة تحرك الدور وتزيد نقاط أولويتك (+5 نقاط)!\n\n👇 اضغط بالأسفل لفتحه مباشرة على هاتفك:",
        "fr": "⏰ <b>Petit rappel — À vous d'aider !</b>\n\nLe lien <code>{code}</code> attend votre clic. Un geste rapide fait avancer la file et vous donne +5 pts de priorité !\n\n👇 Touchez ci-dessous pour l'ouvrir sur votre téléphone :",
        "es": "⏰ <b>Recordatorio — ¡Es tu turno de ayudar!</b>\n\nEl enlace <code>{code}</code> espera tu toque. ¡Un clic rápido mueve la fila y te suma +5 pts de prioridad!\n\n👇 Toca abajo para abrirlo en tu teléfono:",
        "zh": "⏰ <b>温馨提醒 — 轮到你助力啦！</b>\n\n目标 <code>{code}</code> 正在等待你的点击。只需点一下即可推进队列并获得 +5 优先积分！\n\n👇 点击下方直接在手机打开：",
        "pt": "⏰ <b>Lembrete rápido — Sua vez de ajudar!</b>\n\nO link <code>{code}</code> está aguardando seu toque. Um clique rápido faz a fila andar e soma +5 pts de prioridade!\n\n👇 Toque abaixo para abrir no celular:",
        "ru": "⏰ <b>Напоминание — ваша очередь помочь!</b>\n\nСсылка <code>{code}</code> ждёт вашего перехода. Один быстрый клик двигает очередь и даёт +5 баллов приоритета!\n\n👇 Нажмите ниже, чтобы открыть на телефоне:",
        "tr": "⏰ <b>Küçük Hatırlatma — Yardım sırası sende!</b>\n\n<code>{code}</code> linki dokunuşunu bekliyor. Tek hızlı tık sırayı ilerletir ve +5 öncelik puanı kazandırır!\n\n👇 Telefonunda açmak için aşağıya dokun:",
    },
    "nudge_new_link": {
        "en": "🔥 <b>Verified New TikTok Link Ready in the Queue!</b>\n\n✅ A real member just submitted a live link &amp; needs slashes right now.\n🤝 <b>Real 1-to-1 Trust:</b> Every tap is logged to the link owner and earns you <b>+5 priority points</b> so your own link moves up and gets slashed next!\n\n👇 Tap below to help right now (or view real Winner Proofs):",
        "ar": "🔥 <b>رابط تيك توك جديد وموثّق جاهز الآن في الدور!</b>\n\n✅ عضو حقيقي أرسل رابطاً نشطاً وينتظر مساعدتك الآن.\n🤝 <b>ثقة متبادلة 100%:</b> كل مساعدة تُسجَّل لصاحب الرابط وتمنحك <b>+5 نقاط أولوية</b> ليصعد رابطك ويحصل على المساعدات تالياً!\n\n👇 اضغط بالأسفل للمساعدة الآن (أو شاهد إثباتات الفائزين):",
        "fr": "🔥 <b>Nouveau lien TikTok vérifié prêt dans la file !</b>\n\n✅ Un vrai membre vient d'ajouter un lien actif maintenant.\n🤝 <b>Entraide 1-à-1 fiable :</b> Chaque clic confirmé rapporte <b>+5 pts de priorité</b> pour que votre lien soit aidé juste après !\n\n👇 Touchez ci-dessous pour aider (ou voir les preuves gagnantes) :",
        "es": "🔥 <b>¡Nuevo enlace TikTok verificado listo en la fila!</b>\n\n✅ Un miembro real acaba de enviar un enlace activo.\n🤝 <b>Ayuda mutua 100% real:</b> Cada toque queda registrado al dueño y te da <b>+5 pts de prioridad</b> para que ayuden tu enlace después.\n\n👇 Toca abajo para ayudar ahora (o ver pruebas de ganadores):",
        "zh": "🔥 <b>队列中刚刚上线一条已验证的新 TikTok 链接！</b>\n\n✅ 真实成员刚提交了有效链接，正在等待助力。\n🤝 <b>真实互助机制：</b> 每次助力都会记录给对方，并为你增加 <b>+5 优先积分</b>，让你的链接更快获得回助！\n\n👇 点击下方立即帮忙（或查看真实中奖凭证）：",
        "pt": "🔥 <b>Novo link TikTok verificado disponível na fila!</b>\n\n✅ Um membro real acabou de enviar um link ativo agora.\n🤝 <b>Ajuda mútua 100% real:</b> Cada ajuda é registrada ao dono e soma <b>+5 pts de prioridade</b> para o seu link receber cliques em seguida!\n\n👇 Toque abaixo para ajudar (ou ver provas de ganhadores):",
        "ru": "🔥 <b>Новая проверенная ссылка TikTok уже в очереди!</b>\n\n✅ Реальный участник только что добавил активную ссылку.\n🤝 <b>Честная взаимопомощь 1-на-1:</b> Каждый переход фиксируется и даёт вам <b>+5 баллов приоритета</b>, чтобы вашу ссылку прокликали следующей!\n\n👇 Нажмите ниже, чтобы помочь (или посмотреть доказательства побед):",
        "tr": "🔥 <b>Sırada Doğrulanmış Yeni Bir TikTok Linki Hazır!</b>\n\n✅ Gerçek bir üye az önce aktif bir link ekledi.\n🤝 <b>Gerçek Karşılıklı Güven:</b> Her yardım link sahibine bildirilir ve sıradaki kendi linkin için <b>+5 öncelik puanı</b> kazandırır!\n\n👇 Hemen yardım etmek için dokun (veya Kazanan Kanıtlarını gör):",
    },
    "nudge_submit_link": {
        "en": "🔗 <b>Drop Your TikTok Link to Get Slashes!</b>\n\nYou don't have an active link in the queue yet. Paste your TikTok Slash link now so members can help yours while you help theirs!",
        "ar": "🔗 <b>أضف رابط تيك توك الخاص بك لتحصل على المساعدات!</b>\n\nليس لديك رابط نشط في الدور بعد. الصق رابطك الآن ليبدأ الأعضاء بمساعدتك فوراً!",
        "fr": "🔗 <b>Ajoutez votre lien TikTok pour recevoir des clics !</b>\n\nVous n'avez pas encore de lien actif. Collez votre lien maintenant pour entrer dans la file !",
        "es": "🔗 <b>¡Agrega tu enlace de TikTok para recibir ayuda!</b>\n\nAún no tienes un enlace activo. ¡Pega tu enlace ahora para entrar a la fila!",
        "zh": "🔗 <b>提交你的 TikTok 链接即可获得助力！</b>\n\n你目前还没有排队中的链接。现在粘贴链接，大家即可互相助力！",
        "pt": "🔗 <b>Envie seu link do TikTok para receber ajuda!</b>\n\nVocê ainda não tem um link ativo. Cole seu link agora para entrar na fila!",
        "ru": "🔗 <b>Добавьте ссылку TikTok, чтобы получать клики!</b>\n\nУ вас ещё нет активной ссылки в очереди. Вставьте ссылку сейчас, чтобы участники помогли вам!",
        "tr": "🔗 <b>Yardım Almak İçin TikTok Linkini Gönder!</b>\n\nSırada henüz aktif bir linkin yok. Linkini şimdi yapıştır, üyeler sana da destek olsun!",
    },
    "welcome_back": {
        "en": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • OFFICIAL COMMUNITY QUEUE</b>\n"
            "👋 Welcome back, <b>{name}</b>! You're in the right place to finish your card faster.\n\n"
            "📊 <b>Live Community:</b> 👥 {users} members · 🤝 {helps} verified helps · 🏆 {winners} winners\n\n"
            "🔥 <b>HOW TO WIN IN 3 SIMPLE STEPS:</b>\n"
            "1️⃣ Tap <b>🔗 1. Send My Link</b> &amp; paste your TikTok link (tap your remaining time)\n"
            "2️⃣ Tap <b>🤝 2. Help Someone</b>, open on your phone &amp; tap <b>✅ I Helped</b>\n"
            "3️⃣ Reach <b>{slots}/{slots}</b> &amp; collect priority points — <i>help others now and the community pushes yours next!</i>"
        ),
        "ar": (
            "⚔️ <b>تيك توك سلاش أند فري • طابور المساعدة الرسمي</b>\n"
            "👋 أهلاً بعودتك، <b>{name}</b>! أنت في المكان الصحيح لإكمال بطاقتك بسرعة.\n\n"
            "📊 <b>إحصائيات المجتمع المباشرة:</b> 👥 {users} عضو · 🤝 {helps} مساعدة موثقة · 🏆 {winners} فائز\n\n"
            "🔥 <b>كيف تفوز في 3 خطوات سهلة:</b>\n"
            "1️⃣ اضغط <b>🔗 1. أرسل رابطي</b> والصق رابط تيك توك (واختر الوقت المتبقي)\n"
            "2️⃣ اضغط <b>🤝 2. ساعد شخصاً</b>، افتح الرابط من هاتفك ثم اضغط <b>✅ ساعدت</b>\n"
            "3️⃣ أكمل <b>{slots}/{slots}</b> واجمع نقاط الأولوية — <i>ساعد عضواً الآن وسيدفع الجميع رابطك تالياً!</i>"
        ),
        "fr": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • FILE OFFICIELLE D'ENTRAIDE</b>\n"
            "👋 Bon retour, <b>{name}</b> ! Vous êtes au bon endroit pour finir votre carte plus vite.\n\n"
            "📊 <b>En direct :</b> 👥 {users} membres · 🤝 {helps} aides vérifiées · 🏆 {winners} gagnants\n\n"
            "🔥 <b>COMMENT GAGNER EN 3 ÉTAPES :</b>\n"
            "1️⃣ Touchez <b>🔗 1. Envoyer mon lien</b> et collez votre lien TikTok\n"
            "2️⃣ Touchez <b>🤝 2. Aider un membre</b>, ouvrez sur téléphone et validez <b>✅ J'ai aidé</b>\n"
            "3️⃣ Atteignez <b>{slots}/{slots}</b> et cumulez des points — <i>aidez un membre maintenant, la file pousse le vôtre ensuite !</i>"
        ),
        "es": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • FILA OFICIAL DE AYUDA</b>\n"
            "👋 ¡Bienvenido de nuevo, <b>{name}</b>! Estás en el lugar indicado para completar tu tarjeta rápido.\n\n"
            "📊 <b>Comunidad en vivo:</b> 👥 {users} miembros · 🤝 {helps} ayudas reales · 🏆 {winners} ganadores\n\n"
            "🔥 <b>CÓMO GANAR EN 3 PASOS:</b>\n"
            "1️⃣ Toca <b>🔗 1. Enviar mi enlace</b> y pega tu enlace de TikTok\n"
            "2️⃣ Toca <b>🤝 2. Ayudar a alguien</b>, ábrelo en tu teléfono y pulsa <b>✅ Ya ayudé</b>\n"
            "3️⃣ Llega a <b>{slots}/{slots}</b> y suma puntos — <i>¡ayuda hoy y toda la comunidad empuja tu enlace después!</i>"
        ),
        "zh": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • 官方互助队列</b>\n"
            "👋 欢迎回来，<b>{name}</b>！大家一起真实互助，更快完成你的免单卡。\n\n"
            "📊 <b>实时数据：</b> 👥 {users} 成员 · 🤝 {helps} 次真实助力 · 🏆 {winners} 位赢家\n\n"
            "🔥 <b>3 步轻松赢取奖励：</b>\n"
            "1️⃣ 点击 <b>🔗 1. 发送我的链接</b> 并粘贴你的 TikTok 链接\n"
            "2️⃣ 点击 <b>🤝 2. 帮别人助力</b>，在手机打开后点击 <b>✅ 我已助力</b>\n"
            "3️⃣ 集满 <b>{slots}/{slots}</b> 并赚取优先积分 — <i>现在帮别人点一下，下一个就轮到大家推你的链接！</i>"
        ),
        "pt": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • FILA OFICIAL DA COMUNIDADE</b>\n"
            "👋 Bem-vindo de volta, <b>{name}</b>! Você está no lugar certo para completar mais rápido.\n\n"
            "📊 <b>Ao vivo:</b> 👥 {users} membros · 🤝 {helps} ajudas reais · 🏆 {winners} ganhadores\n\n"
            "🔥 <b>COMO VENCER EM 3 PASSOS:</b>\n"
            "1️⃣ Toque em <b>🔗 1. Enviar meu link</b> e cole seu link do TikTok\n"
            "2️⃣ Toque em <b>🤝 2. Ajudar alguém</b>, abra no celular e toque em <b>✅ Já ajudei</b>\n"
            "3️⃣ Alcance <b>{slots}/{slots}</b> e ganhe pontos — <i>ajude um membro agora e a comunidade empurra o seu link em seguida!</i>"
        ),
        "ru": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • ОФИЦИАЛЬНАЯ ОЧЕРЕДЬ</b>\n"
            "👋 С возвращением, <b>{name}</b>! Здесь реальные участники помогают друг другу быстрее забрать приз.\n\n"
            "📊 <b>Статистика:</b> 👥 {users} участников · 🤝 {helps} кликов · 🏆 {winners} победителей\n\n"
            "🔥 <b>КАК ПОБЕДИТЬ ЗА 3 ШАГА:</b>\n"
            "1️⃣ Нажмите <b>🔗 1. Отправить ссылку</b> и вставьте вашу ссылку TikTok\n"
            "2️⃣ Нажмите <b>🤝 2. Помочь участнику</b>, откройте на телефоне и нажмите <b>✅ Я помог</b>\n"
            "3️⃣ Наберите <b>{slots}/{slots}</b> и копите баллы — <i>помогите сейчас, и очередь продвинет вашу ссылку следующей!</i>"
        ),
        "tr": (
            "⚔️ <b>TIKTOK SLASH &amp; FREE • RESMİ YARDIM SIRASI</b>\n"
            "👋 Tekrar hoş geldin, <b>{name}</b>! Kartını çok daha hızlı tamamlamak için doğru yerdesin.\n\n"
            "📊 <b>Canlı Topluluk:</b> 👥 {users} üye · 🤝 {helps} gerçek yardım · 🏆 {winners} kazanan\n\n"
            "🔥 <b>3 ADIMDA NASIL KAZANILIR:</b>\n"
            "1️⃣ <b>🔗 1. Linkimi Gönder</b>'e dokun ve TikTok linkini yapıştır\n"
            "2️⃣ <b>🤝 2. Birine Yardım Et</b>'e dokun, telefonda aç ve <b>✅ Yardım Ettim</b>'e bas\n"
            "3️⃣ <b>{slots}/{slots}</b> hedefine ulaş ve öncelik puanı kazan — <i>şimdi birine destek ol, sırada senin linkin öne çıksın!</i>"
        ),
    },
    "nudge_target_expired": {
        "en": "⏰ <b>Your 20h Queue Timer Ended</b> (<code>{code}</code>)\n\nMembers are online ready to slash right now — tap below to paste your fresh TikTok link and jump back in!",
        "ar": "⏰ <b>انتهت مدة الدور (20 ساعة)</b> لرابطك (<code>{code}</code>)\n\nالأعضاء متصلون وجاهزون للمساعدة الآن — اضغط بالأسفل لإرسال رابطك الجديد فوراً!",
        "fr": "⏰ <b>Votre délai de 20h est terminé</b> (<code>{code}</code>)\n\nDes membres sont prêts à aider maintenant — touchez ci-dessous pour mettre votre nouveau lien !",
        "es": "⏰ <b>Tu turno de 20h terminó</b> (<code>{code}</code>)\n\nHay miembros listos para ayudar ahora — ¡toca abajo para pegar tu nuevo enlace!",
        "zh": "⏰ <b>你的 20 小时排队已结束</b> (<code>{code}</code>)\n\n现在有成员在线可以助力 — 点击下方更换新 TikTok 链接继续排队！",
        "pt": "⏰ <b>Seu prazo de 20h terminou</b> (<code>{code}</code>)\n\nHá membros prontos para ajudar agora — toque abaixo para enviar seu novo link!",
        "ru": "⏰ <b>Ваши 20 часов в очереди истекли</b> (<code>{code}</code>)\n\nУчастники готовы помочь прямо сейчас — нажмите ниже, чтобы вставить новую ссылку!",
        "tr": "⏰ <b>20 Saatlik Sıra Süren Doldu</b> (<code>{code}</code>)\n\nÜyeler şu an yardım etmeye hazır — yeni TikTok linkini koymak için aşağıya dokun!",
    },
    "btn_open_step1": {
        "en": "📲 1. Open TikTok Link",
        "ar": "📲 1. افتح رابط تيك توك",
        "fr": "📲 1. Ouvrir le lien TikTok",
        "es": "📲 1. Abrir enlace TikTok",
        "zh": "📲 1. 打开 TikTok 链接",
        "pt": "📲 1. Abrir link do TikTok",
        "ru": "📲 1. Открыть ссылку TikTok",
        "tr": "📲 1. TikTok Linkini Aç",
    },
    "task_open_intro": {
        "en": "<b>🤝 EASY HELP — 3 QUICK TAPS</b>\n\n1️⃣ Tap <b>📲 1. Open TikTok Link</b> below\n2️⃣ Help/Slash inside TikTok on your phone\n3️⃣ Come back here &amp; tap <b>✅ I Helped</b>\n\n✨ <i>Easy! Takes 10 seconds and boosts your own link!</i>",
        "ar": "<b>🤝 مساعدة سهلة جداً — 3 خطوات فقط</b>\n\n1️⃣ اضغط <b>📲 1. افتح رابط تيك توك</b> بالأسفل\n2️⃣ اضغط مساعدة داخل تطبيق تيك توك على هاتفك\n3️⃣ ارجع هنا واضغط <b>✅ ساعدت</b>\n\n✨ <i>بسيطة! تأخذ 10 ثوانٍ وترفع رابطك للأمام!</i>",
        "fr": "<b>🤝 AIDE FACILE — 3 GESTES SIMPLES</b>\n\n1️⃣ Touchez <b>📲 1. Ouvrir le lien TikTok</b> ci-dessous\n2️⃣ Aidez dans l'appli TikTok sur votre téléphone\n3️⃣ Revenez ici et touchez <b>✅ J'ai aidé</b>\n\n✨ <i>Très simple ! 10 secondes pour faire avancer votre lien !</i>",
        "es": "<b>🤝 AYUDA FÁCIL — 3 PASOS</b>\n\n1️⃣ Toca <b>📲 1. Abrir enlace TikTok</b> abajo\n2️⃣ Ayuda dentro de la app TikTok en tu celular\n3️⃣ Vuelve aquí y toca <b>✅ Ya ayudé</b>\n\n✨ <i>¡Súper fácil! Solo 10 segundos y sube tu enlace.</i>",
        "zh": "<b>🤝 简单 3 步帮人助力</b>\n\n1️⃣ 点击下方 <b>📲 1. 打开 TikTok 链接</b>\n2️⃣ 在手机 TikTok 里点一下助力\n3️⃣ 回到这里点击 <b>✅ 我已助力</b>\n\n✨ <i>超简单！10 秒就能提高你的链接优先级！</i>",
        "pt": "<b>🤝 AJUDA FÁCIL — 3 TOQUES</b>\n\n1️⃣ Toque em <b>📲 1. Abrir link do TikTok</b> abaixo\n2️⃣ Ajude no app TikTok no seu celular\n3️⃣ Volte aqui e toque em <b>✅ Já ajudei</b>\n\n✨ <i>Muito fácil! Leva 10 segundos e sobe o seu link!</i>",
        "ru": "<b>🤝 ЛЁГКАЯ ПОМОЩЬ — 3 ПРОСТЫХ ШАГА</b>\n\n1️⃣ Нажмите <b>📲 1. Открыть ссылку TikTok</b> ниже\n2️⃣ Подтвердите помощь в TikTok на телефоне\n3️⃣ Вернитесь сюда и нажмите <b>✅ Я помог</b>\n\n✨ <i>Всего 10 секунд — и ваша ссылка идёт выше!</i>",
        "tr": "<b>🤝 ÇOK KOLAY YARDIM — 3 ADIM</b>\n\n1️⃣ Aşağıdaki <b>📲 1. TikTok Linkini Aç</b>'a dokun\n2️⃣ Telefonundaki TikTok uygulamasında yardım et\n3️⃣ Buraya dön ve <b>✅ Yardım Ettim</b>'e bas\n\n✨ <i>Çok basit! 10 saniyede kendi linkini öne çıkar!</i>",
    },
    "btn_share_bot": {
        "en": "📣 Invite & Earn +15 pts",
        "ar": "📣 ادعُ أصدقاءك (+15 نقطة)",
        "fr": "📣 Inviter (+15 pts)",
        "es": "📣 Invitar (+15 pts)",
        "zh": "📣 邀请好友 (+15分)",
        "pt": "📣 Convidar (+15 pts)",
        "ru": "📣 Позвать друзей (+15 б.)",
        "tr": "📣 Davet Et (+15 Puan)",
    },
    "btn_send_to_friends": {
        "en": "📤 Forward to Friends / Groups",
        "ar": "📤 شارك في المجموعات والأصدقاء",
        "fr": "📤 Partager aux amis / groupes",
        "es": "📤 Compartir en grupos",
        "zh": "📤 一键转发给好友 / 群组",
        "pt": "📤 Enviar para amigos / grupos",
        "ru": "📤 Поделиться в группах",
        "tr": "📤 Gruplara / Arkadaşlara Gönder",
    },
    "share_hub": {
        "en": (
            "🚀 <b>FINISH YOUR 8/8 FASTER — INVITE &amp; EARN +15 PTS!</b>\n\n"
            "💡 More active members = faster clicks for YOUR link.\n"
            "For every friend who joins via your link and helps 1 member, you instantly earn <b>+15 priority points</b>!\n\n"
            "📊 <b>Your Invites:</b> ✅ <b>{refs}</b> active friends · 💎 <b>{pts}</b> bonus pts\n"
            "🔗 <b>Your Personal Link:</b>\n<code>{url}</code>\n\n"
            "👇 <i>Copy &amp; paste this ready message into Facebook, WhatsApp, Telegram, or TikTok groups — or tap <b>📤 Forward</b> below:</i>\n\n"
            "<code>{ad}</code>"
        ),
        "ar": (
            "🚀 <b>أكمل 8/8 أسرع — ادعُ أصدقاءك واربح +15 نقطة!</b>\n\n"
            "💡 كلما زاد عدد الأعضاء النشطين، زادت سرعة المساعدات على رابطك!\n"
            "عن كل صديق ينضم عبر رابطك ويساعد عضواً واحداً، تحصل فوراً على <b>+15 نقطة أولوية</b>!\n\n"
            "📊 <b>دعواتك:</b> ✅ <b>{refs}</b> أصدقاء نشطون · 💎 <b>{pts}</b> نقطة\n"
            "🔗 <b>رابط دعوتك الخاص:</b>\n<code>{url}</code>\n\n"
            "👇 <i>انسخ هذه الرسالة الجاهزة وانشرها في مجموعات فيسبوك وواتساب وتيليجرام — أو اضغط <b>📤 شارك</b> بالأسفل:</i>\n\n"
            "<code>{ad}</code>"
        ),
        "fr": (
            "🚀 <b>FINISSEZ 8/8 PLUS VITE — INVITEZ &amp; GAGNEZ +15 PTS !</b>\n\n"
            "💡 Plus de membres actifs = des clics plus rapides sur VOTRE lien.\n"
            "Pour chaque ami qui rejoint via votre lien et aide 1 membre, vous gagnez <b>+15 pts de priorité</b> !\n\n"
            "📊 <b>Vos invitations :</b> ✅ <b>{refs}</b> amis actifs · 💎 <b>{pts}</b> pts bonus\n"
            "🔗 <b>Votre lien personnel :</b>\n<code>{url}</code>\n\n"
            "👇 <i>Copiez ce message prêt à l'emploi dans vos groupes ou touchez <b>📤 Partager</b> ci-dessous :</i>\n\n"
            "<code>{ad}</code>"
        ),
        "es": (
            "🚀 <b>COMPLETA 8/8 MÁS RÁPIDO — ¡INVITA Y GANA +15 PTS!</b>\n\n"
            "💡 Más miembros activos = toques más rápidos en TU enlace.\n"
            "Por cada amigo que entre con tu enlace y ayude a 1 miembro, recibes <b>+15 pts de prioridad</b> al instante.\n\n"
            "📊 <b>Tus invitados:</b> ✅ <b>{refs}</b> activos · 💎 <b>{pts}</b> pts\n"
            "🔗 <b>Tu enlace personal:</b>\n<code>{url}</code>\n\n"
            "👇 <i>Copia este mensaje listo para Facebook, WhatsApp o Telegram — o pulsa <b>📤 Compartir</b> abajo:</i>\n\n"
            "<code>{ad}</code>"
        ),
        "zh": (
            "🚀 <b>更快集满 8/8 — 邀请好友赚 +15 积分！</b>\n\n"
            "💡 活跃成员越多，你的链接就能越快被点满！\n"
            "每邀请 1 位好友通过你的链接加入并完成 1 次真实助力，你立刻获得 <b>+15 优先积分</b>！\n\n"
            "📊 <b>你的邀请：</b> ✅ <b>{refs}</b> 位有效好友 · 💎 <b>{pts}</b> 积分\n"
            "🔗 <b>专属邀请链接：</b>\n<code>{url}</code>\n\n"
            "👇 <i>复制下方现成文案发到微信群/TG群/FB群，或直接点击 <b>📤 一键转发</b>：</i>\n\n"
            "<code>{ad}</code>"
        ),
        "pt": (
            "🚀 <b>BATA 8/8 MAIS RÁPIDO — CONVIDE E GANHE +15 PTS!</b>\n\n"
            "💡 Mais membros ativos = cliques mais rápidos no SEU link.\n"
            "Cada amigo que entrar pelo seu link e ajudar 1 membro dá <b>+15 pts de prioridade</b> na hora!\n\n"
            "📊 <b>Seus convites:</b> ✅ <b>{refs}</b> amigos ativos · 💎 <b>{pts}</b> pts\n"
            "🔗 <b>Seu link pessoal:</b>\n<code>{url}</code>\n\n"
            "👇 <i>Copie a mensagem pronta para grupos de WhatsApp, Facebook ou Telegram — ou toque em <b>📤 Enviar</b> abaixo:</i>\n\n"
            "<code>{ad}</code>"
        ),
        "ru": (
            "🚀 <b>ЗАКРОЙТЕ 8/8 БЫСТРЕЕ — +15 БАЛЛОВ ЗА ДРУГА!</b>\n\n"
            "💡 Больше активных участников = быстрее клики по ВАШЕЙ ссылке.\n"
            "За каждого друга, который перейдёт по вашей ссылке и поможет 1 человеку, вы получаете <b>+15 баллов приоритета</b>!\n\n"
            "📊 <b>Приглашено:</b> ✅ <b>{refs}</b> активных · 💎 <b>{pts}</b> баллов\n"
            "🔗 <b>Ваша ссылка:</b>\n<code>{url}</code>\n\n"
            "👇 <i>Скопируйте готовый пост в группы или нажмите <b>📤 Поделиться</b> ниже:</i>\n\n"
            "<code>{ad}</code>"
        ),
        "tr": (
            "🚀 <b>8/8 DAHA HIZLI BİTİR — DAVET ET +15 PUAN KAZAN!</b>\n\n"
            "💡 Daha fazla aktif üye = SENİN linkine daha hızlı tık!\n"
            "Linkinle katılıp 1 kişiye yardım eden her arkadaşın için anında <b>+15 öncelik puanı</b> kazan!\n\n"
            "📊 <b>Davetlerin:</b> ✅ <b>{refs}</b> aktif · 💎 <b>{pts}</b> puan\n"
            "🔗 <b>Kişisel Linkin:</b>\n<code>{url}</code>\n\n"
            "👇 <i>Hazır mesajı gruplara yapıştır veya aşağıdan <b>📤 Gönder</b>'e dokun:</i>\n\n"
            "<code>{ad}</code>"
        ),
    },
    "share_ad_text": {
        "en": "Guys anyone playing TikTok Slash & Free? Found this active S4S Telegram queue where real members click each other's links daily to hit 8/8 faster (with real winner proofs!). Drop yours here 👉 {url}",
        "ar": "شباب اللي يلعب تحدي تيك توك (Slash & Free) هذا طابور تيليجرام شغال 24 ساعة الكل يساعد بعض عشان نخلص 8/8 أسرع وفيه إثباتات فائزين حقيقية 👇 {url}",
        "fr": "Salut ! Pour ceux qui font TikTok Slash & Free, j'utilise cette file d'entraide Telegram où de vrais membres cliquent à tour de rôle pour atteindre 8/8 plus vite 👉 {url}",
        "es": "Hola! Para los que juegan TikTok Slash & Free, en esta cola de Telegram nos ayudamos 1 a 1 todos los días para llegar a 8/8 más rápido (con pruebas reales) 👉 {url}",
        "zh": "大家玩 TikTok Slash 互助的可以来这个 24 小时真实排队机器人，大家轮流互点冲击 8/8，还有真实中奖截图 👉 {url}",
        "pt": "Pessoal do TikTok Slash & Free! Estou usando essa fila no Telegram onde o pessoal se ajuda de verdade todo dia pra bater 8/8 mais rápido 👉 {url}",
        "ru": "Ребята, кто играет в TikTok Slash & Free — вот живая очередь в Telegram, где все реально кликают друг другу и быстрее добивают 8/8 👉 {url}",
        "tr": "TikTok Slash & Free oynayanlar! Herkesin sırayla birbirine gerçek destek attığı aktif Telegram sırası buldum, 8/8 çok hızlı doluyor 👉 {url}",
    },
    "share_nudge": {
        "en": (
            "🔥 <b>JUMP TO THE FRONT OF THE QUEUE IN 10 SECONDS!</b>\n"
            "Members waiting silently finish slower — members who share 1–2 friends unlock <b>+30 Priority Points</b> AND <b>Priority Queue Tier</b> automatically!\n\n"
            "📲 Tap <b>💬 WhatsApp</b>, <b>📘 Facebook</b>, or <b>📋 3 Ready Posts</b> below to bring fresh clickers now 👇"
        ),
        "ar": (
            "🔥 <b>تقدّم إلى مقدمة الطابور خلال 10 ثوانٍ!</b>\n"
            "من ينتظر بصمت يتأخر — أما من يدعو 1–2 من أصدقائه فيحصل فوراً على <b>+30 نقطة أولوية</b> + <b>ترتيب أولوية متقدم</b> في السحب والدور!\n\n"
            "📲 اضغط <b>💬 WhatsApp</b> أو <b>📘 Facebook</b> أو <b>📋 3 منشورات جاهزة</b> بالأسفل الآن 👇"
        ),
        "fr": (
            "🔥 <b>PASSEZ EN TÊTE DE FILE EN 10 SECONDES !</b>\n"
            "Invitez 1–2 amis actifs pour débloquer <b>+30 Points de Priorité</b> et monter devant les autres dans la file !\n\n"
            "📲 Touchez <b>💬 WhatsApp</b>, <b>📘 Facebook</b> ou <b>📋 3 Messages prêts</b> ci-dessous 👇"
        ),
        "es": (
            "🔥 <b>¡SUBE AL INICIO DE LA FILA EN 10 SEGUNDOS!</b>\n"
            "Invita 1–2 amigos reales para ganar <b>+30 Puntos de Prioridad</b> y pasar adelante en la cola automáticamente.\n\n"
            "📲 ¡Toca <b>💬 WhatsApp</b>, <b>📘 Facebook</b> o <b>📋 3 Textos listos</b> abajo! 👇"
        ),
        "zh": (
            "🔥 <b>10 秒冲上队列最前排！</b>\n"
            "只要邀请 1–2 位好友加入并完成助力，立即解锁 <b>+30 优先积分</b> 与 <b>优先排队特权</b>！\n\n"
            "📲 点击下方 <b>💬 WhatsApp</b>、<b>📘 Facebook</b> 或 <b>📋 3 条现成推广文案</b> 立即分享 👇"
        ),
        "pt": (
            "🔥 <b>SUBA PARA A FRENTE DA FILA EM 10 SEGUNDOS!</b>\n"
            "Convide 1–2 amigos reais para liberar <b>+30 Pontos de Prioridade</b> e furar a fila mais rápido!\n\n"
            "📲 Toque em <b>💬 WhatsApp</b>, <b>📘 Facebook</b> ou <b>📋 3 Textos prontos</b> abaixo 👇"
        ),
        "ru": (
            "🔥 <b>ПОДНИМИТЕСЬ В НАЧАЛО ОЧЕРЕДИ ЗА 10 СЕКУНД!</b>\n"
            "Пригласите 1–2 друзей и получите <b>+30 Баллов Приоритета</b> + автоматический приоритет в очереди!\n\n"
            "📲 Нажмите <b>💬 WhatsApp</b>, <b>📘 Facebook</b> или <b>📋 3 Готовых поста</b> ниже 👇"
        ),
        "tr": (
            "🔥 <b>10 SANİYEDE SIRANIN EN ÖNÜNE GEÇ!</b>\n"
            "1–2 arkadaş davet ederek otomatik <b>+30 Öncelik Puanı</b> ve <b>Öncelikli Sıra</b> kazan!\n\n"
            "📲 Hemen aşağıdan <b>💬 WhatsApp</b>, <b>📘 Facebook</b> veya <b>📋 3 Hazır Paylaşım</b>'a dokun 👇"
        ),
    },
    "ref_credited": {
        "en": "🎉 <b>+15 Priority Points Earned!</b>\n\nA friend you invited just completed their first real help! Keep sharing to fill your <b>8/8</b> even faster 🚀",
        "ar": "🎉 <b>ربحت +15 نقطة أولوية!</b>\n\nصديق دعوته أتمّ أول مساعدة حقيقية الآن! استمر في الدعوة ليصل رابطك إلى <b>8/8</b> أسرع 🚀",
        "fr": "🎉 <b>+15 points de priorité gagnés !</b>\n\nUn ami invité vient de faire sa première vraie aide ! Continuez à partager 🚀",
        "es": "🎉 <b>¡Ganaste +15 puntos de prioridad!</b>\n\n¡Un amigo que invitaste acaba de completar su primera ayuda real! Sigue compartiendo 🚀",
        "zh": "🎉 <b>恭喜获得 +15 优先积分！</b>\n\n你邀请的好友刚刚完成首次真实助力！继续分享让 <b>8/8</b> 更快达成 🚀",
        "pt": "🎉 <b>+15 pontos de prioridade ganhos!</b>\n\nUm amigo que você convidou acabou de concluir a primeira ajuda real! Continue compartilhando 🚀",
        "ru": "🎉 <b>+15 баллов приоритета начислено!</b>\n\nПриглашённый вами друг только что сделал первый реальный клик! Делитесь дальше 🚀",
        "tr": "🎉 <b>+15 Öncelik Puanı Kazandın!</b>\n\nDavet ettiğin bir arkadaşın ilk gerçek yardımını az önce tamamladı! Paylaşmaya devam et 🚀",
    },
    "btn_open_in_tt": {
        "en": "📲 Open in TikTok App",
        "ar": "📲 افتح في تطبيق تيك توك",
        "fr": "📲 Ouvrir dans TikTok",
        "es": "📲 Abrir en TikTok",
        "zh": "📲 在 TikTok 中打开",
        "pt": "📲 Abrir no app TikTok",
        "ru": "📲 Открыть в TikTok",
        "tr": "📲 TikTok'ta Aç",
    },
    "already_helped_msg": {
        "en": "🔁 <b>Got it!</b> Marked as already helped before (0 strikes, daily limit untouched). Checking the next member…",
        "ar": "🔁 <b>تم الفهم!</b> تم تسجيل أنك ساعدت هذا الصديق من قبل (بدون أي مخالفة أو خصم يومي). جاري إحضار العضو التالي…",
        "fr": "🔁 <b>Compris !</b> Marqué comme déjà aidé (0 pénalité). Recherche du prochain membre…",
        "es": "🔁 <b>¡Entendido!</b> Marcado como ya ayudado antes (0 faltas). Buscando el siguiente enlace…",
        "zh": "🔁 <b>明白！</b> 已标记为之前帮过该好友（无违规、不扣今日次数），正在切换下一位…",
        "pt": "🔁 <b>Entendido!</b> Marcado como já ajudado antes (0 penalidades). Buscando o próximo membro…",
        "ru": "🔁 <b>Понятно!</b> Отмечено, что вы уже помогали этому другу (0 штрафов). Ищу следующую ссылку…",
        "tr": "🔁 <b>Anlaşıldı!</b> Daha önce yardım edildi olarak işaretlendi (ceza yok). Sıradaki üyeye geçiliyor…",
    },
    "midnight_reset_notice": {
        "en": "🕛 <b>12:00 AM Reset — Fresh Daily Slashes Are Ready!</b>\n\nTikTok's daily counter reset at midnight (EST). Tap below to help members right now and move your own link to the top! 🔥",
        "ar": "🕛 <b>تصفير منتصف الليل 12:00 AM — محاولات اليوم تجددت!</b>\n\nتم تصفير عداد المساعدات اليومي الآن! اضغط بالأسفل لمساعدة الأعضاء وصعود رابطك للأمام 🔥",
        "fr": "🕛 <b>Réinitialisation à minuit (00h00 EST) !</b>\n\nVotre compteur TikTok quotidien est remis à zéro. Touchez ci-dessous pour aider dès maintenant ! 🔥",
        "es": "🕛 <b>¡Reinicio de medianoche 12:00 AM!</b>\n\nLos contadores diarios de TikTok acaban de reiniciarse. ¡Toca abajo para ayudar ahora y subir tu enlace! 🔥",
        "zh": "🕛 <b>美东午夜 12:00 次数已刷新！</b>\n\nTikTok 今日助力次数已重新清零，点击下方立即开始互助，让你的链接排在最前面！🔥",
        "pt": "🕛 <b>Reset da Meia-Noite (12:00 AM)!</b>\n\nSeu limite diário do TikTok zerou agora! Toque abaixo para ajudar e subir seu link na fila! 🔥",
        "ru": "🕛 <b>Обнуление в 12:00 AM — дневные клики обновлены!</b>\n\nСчётчик TikTok сбросился на новый день. Нажмите ниже, чтобы помогать и поднять свою ссылку! 🔥",
        "tr": "🕛 <b>Gece Yarısı 12:00 Sıfırlaması — Yeni Gün Hakkın Açıldı!</b>\n\nTikTok günlük sayacı sıfırlandı! Hemen destek atıp kendi linkini öne taşımak için dokun 🔥",
    },
    "limit_recorded": {
        "en": "🛑 <b>Noted! Daily limit reached.</b> Tasks paused automatically until TikTok resets at <b>12:00 AM Midnight (EST)</b>.",
        "ar": "🛑 <b>تم الحفظ! وصلت للحد اليومي.</b> ستتوقف المهام تلقائياً حتى يتجدد العداد عند <b>12:00 منتصف الليل (EST)</b>.",
        "fr": "🛑 <b>Noté ! Limite du jour atteinte.</b> Les tâches reprendront automatiquement à <b>00h00 (EST)</b>.",
        "es": "🛑 <b>¡Anotado! Límite diario alcanzado.</b> Las tareas volverán automáticamente a las <b>12:00 AM (EST)</b>.",
        "zh": "🛑 <b>已记录！今日次数已满。</b> 任务已暂停，美东时间 <b>00:00</b> 自动刷新恢复！",
        "pt": "🛑 <b>Anotado! Limite diário atingido.</b> As tarefas voltam automaticamente à <b>meia-noite (EST)</b>.",
        "ru": "🛑 <b>Принято! Дневной лимит исчерпан.</b> Задания автоматически возобновятся в <b>00:00 (EST)</b>.",
        "tr": "🛑 <b>Kaydedildi! Günlük limit doldu.</b> Görevler gece <b>12:00 (EST)</b> sıfırlamasında otomatik açılacak.",
    },
    "maxed_recorded": {
        "en": "✋ <b>Got it!</b> Paused that link for 6h so others aren't stuck (0 strikes, your daily count untouched). Loading next member…",
        "ar": "✋ <b>تم!</b> تم إيقاف هذا الرابط مؤقتاً لمدة 6 ساعات حتى لا يتعطل الأعضاء (بدون أي مخالفة أو خصم). جاري تحميل التالي…",
        "fr": "✋ <b>Compris !</b> Ce lien est mis en pause 6h (0 pénalité). Chargement du membre suivant…",
        "es": "✋ <b>¡Entendido!</b> Pausamos ese enlace 6h (0 faltas, tu límite intacto). Buscando el siguiente…",
        "zh": "✋ <b>收到！</b> 已暂停该链接 6 小时以免卡住队列（无违规、不扣次数），正在加载下一位…",
        "pt": "✋ <b>Entendido!</b> Link pausado por 6h (0 penalidades). Carregando o próximo membro…",
        "ru": "✋ <b>Понятно!</b> Ссылка поставлена на паузу на 6ч (0 штрафов). Загружаю следующую…",
        "tr": "✋ <b>Anlaşıldı!</b> Bu link 6 saat duraklatıldı (ceza yok). Sıradaki üye yükleniyor…",
    },
    "owner_maxed_alert": {
        "en": (
            "🛑 <b>TikTok said your link \"Reached invite limit\"!</b>\n\n"
            "Your link (<code>{code}</code>) is full for existing users — helpers see a popup saying <i>\"They've reached their invite limit\"</i>.\n\n"
            "<b>How to fix in 10 seconds:</b>\n"
            "1️⃣ Start a fresh round in TikTok (tip: pick <b>&lt;$100 items</b> so it finishes faster!) &amp; copy your <b>NEW link</b>\n"
            "2️⃣ OR use a <b>family/friend's TikTok account</b> to create a new link\n"
            "3️⃣ Paste the new link right here — your queue unlocks automatically! 👇"
        ),
        "ar": (
            "🛑 <b>تيك توك أوقف رابطك: \"وصل للحد الأقصى للدعوات\"!</b>\n\n"
            "رابطك (<code>{code}</code>) امتلأ للحسابات الحالية — تظهر للأعضاء رسالة أن الرابط وصل للحد الأقصى.\n\n"
            "<b>الحل في 10 ثوانٍ:</b>\n"
            "1️⃣ ابدأ جولة جديدة في تيك توك (نصيحة: اختر هدايا <b>أقل من $100</b> لتكتمل أسرع!) وانسخ <b>الرابط الجديد</b>\n"
            "2️⃣ أو استخدم <b>حساب تيك توك لعائلتك أو صديقك</b> لعمل رابط جديد\n"
            "3️⃣ الصق الرابط الجديد هنا فوراً وسيتابع الطابور تلقائياً! 👇"
        ),
        "fr": (
            "🛑 <b>TikTok affiche « Limite d'invitations atteinte » sur votre lien !</b>\n\n"
            "Votre lien (<code>{code}</code>) est plein pour les comptes existants.\n\n"
            "<b>Comment régler en 10s :</b>\n"
            "1️⃣ Lancez une nouvelle manche sur TikTok (choisissez des articles <b>&lt;100 $</b>) &amp; copiez le <b>NOUVEAU lien</b>\n"
            "2️⃣ OU utilisez le compte TikTok d'un <b>proche / ami</b>\n"
            "3️⃣ Collez le nouveau lien ici — ça repart automatiquement ! 👇"
        ),
        "es": (
            "🛑 <b>TikTok dice que tu enlace \"Alcanzó el límite de invitaciones\"!</b>\n\n"
            "Tu enlace (<code>{code}</code>) se llenó para cuentas existentes.\n\n"
            "<b>Cómo solucionarlo en 10s:</b>\n"
            "1️⃣ Inicia una nueva ronda en TikTok (elige productos <b>&lt;$100</b>) y copia tu <b>NUEVO enlace</b>\n"
            "2️⃣ O usa la cuenta de un <b>familiar o amigo</b> para sacar un enlace nuevo\n"
            "3️⃣ ¡Pégalo aquí y tu fila se desbloquea al instante! 👇"
        ),
        "zh": (
            "🛑 <b>TikTok 提示你的链接“已达邀请上限”！</b>\n\n"
            "你的链接（<code>{code}</code>）老用户助力次数已满，其他成员点开时会看到 <i>Reached their invite limit</i>。\n\n"
            "<b>10 秒解决：</b>\n"
            "1️⃣ 在 TikTok 重新开一轮（建议选 <b>$100 以内</b>商品更易完成）并复制<b>新链接</b>\n"
            "2️⃣ 或用<b>家人/朋友的 TikTok 账号</b>开新链接\n"
            "3️⃣ 直接粘贴到这里即可自动恢复排队！👇"
        ),
        "pt": (
            "🛑 <b>O TikTok avisou: \"Limite de convites atingido\"!</b>\n\n"
            "Seu link (<code>{code}</code>) lotou para contas antigas.\n\n"
            "<b>Como resolver em 10s:</b>\n"
            "1️⃣ Comece uma nova rodada no TikTok (itens <b>&lt;$100</b>) e copie o <b>NOVO link</b>\n"
            "2️⃣ OU use o TikTok de um <b>familiar ou amigo</b>\n"
            "3️⃣ Cole o novo link aqui para continuar automaticamente! 👇"
        ),
        "ru": (
            "🛑 <b>TikTok сообщил: «Достигнут лимит приглашений»!</b>\n\n"
            "Ваша ссылка (<code>{code}</code>) заполнена для обычных аккаунтов.\n\n"
            "<b>Как исправить за 10 секунд:</b>\n"
            "1️⃣ Запустите новый раунд в TikTok (выбирайте товары <b>до $100</b>) и скопируйте <b>НОВУЮ ссылку</b>\n"
            "2️⃣ ИЛИ создайте ссылку с аккаунта <b>семьи или друга</b>\n"
            "3️⃣ Вставьте новую ссылку сюда — очередь сразу возобновится! 👇"
        ),
        "tr": (
            "🛑 <b>TikTok uyarısı: \"Davet limitine ulaştı\"!</b>\n\n"
            "Linkin (<code>{code}</code>) mevcut hesaplar için doldu.\n\n"
            "<b>10 saniyede nasıl çözülür:</b>\n"
            "1️⃣ TikTok'ta yeni tur başlat (<b>$100 altı</b> ürün seç) ve <b>YENİ linkini</b> kopyala\n"
            "2️⃣ VEYA bir <b>aile / arkadaş hesabından</b> yeni link oluştur\n"
            "3️⃣ Yeni linki buraya yapıştır — sıran otomatik açılsın! 👇"
        ),
    },
    "btn_switch_newuser": {
        "en": "🆕 Switch to New-User Mode",
        "ar": "🆕 تحويل إلى وضع المستخدم الجديد",
        "fr": "🆕 Passer en mode Nouvel utilisateur",
        "es": "🆕 Cambiar a Modo Usuario Nuevo",
        "zh": "🆕 切换为新用户模式",
        "pt": "🆕 Mudar para Modo Novo Usuário",
        "ru": "🆕 Режим новых пользователей",
        "tr": "🆕 Yeni Kullanıcı Moduna Geç",
    },
    "btn_resume_now": {
        "en": "▶️ Resume My Link Now",
        "ar": "▶️ استئناف رابطي الآن",
        "fr": "▶️ Reprendre mon lien",
        "es": "▶️ Reanudar mi enlace",
        "zh": "▶️ 立即恢复我的链接",
        "pt": "▶️ Retomar meu link agora",
        "ru": "▶️ Возобновить ссылку",
        "tr": "▶️ Linkimi Şimdi Devam Ettir",
    },
    "btn_goal_label": {
        "en": "🎯 Clicks Goal: {goal} (Tap to change)",
        "ar": "🎯 هدف المساعدات: {goal} (اضغط للتغيير)",
        "fr": "🎯 Objectif : {goal} clics (Modifier)",
        "es": "🎯 Meta: {goal} clics (Cambiar)",
        "zh": "🎯 目标人数：{goal}（点击修改）",
        "pt": "🎯 Meta: {goal} cliques (Alterar)",
        "ru": "🎯 Цель: {goal} кликов (Изменить)",
        "tr": "🎯 Hedef: {goal} tık (Değiştir)",
    },
    "btn_need_new": {
        "en": "🆕 Needs New User: YES (Tap to toggle)",
        "ar": "🆕 يتطلب مستخدماً جديداً: نعم (اضغط للتبديل)",
        "fr": "🆕 Nouvel utilisateur requis : OUI",
        "es": "🆕 Solo Usuario Nuevo: SÍ",
        "zh": "🆕 仅限新用户：是（点击切换）",
        "pt": "🆕 Precisa Novo Usuário: SIM",
        "ru": "🆕 Нужен новый аккаунт: ДА",
        "tr": "🆕 Yeni Kullanıcı Gerekli: EVET",
    },
    "btn_need_old": {
        "en": "✅ Old/Existing Users OK (Tap if ~99%)",
        "ar": "✅ الحسابات القديمة مقبولة (اضغط عند 99%)",
        "fr": "✅ Anciens comptes OK (Appuyer à 99%)",
        "es": "✅ Cuentas existentes OK (Toca al 99%)",
        "zh": "✅ 老用户可助力（约 99% 时可切换）",
        "pt": "✅ Contas antigas OK (Toque em 99%)",
        "ru": "✅ Подходят старые аккаунты",
        "tr": "✅ Eski Hesaplar Uygun (%99'da değiştir)",
    },
    "badge_new_user": {
        "en": "\n⚠️ <b>Needs NEW or 30d-inactive TikTok account</b>",
        "ar": "\n⚠️ <b>يحتاج حساب تيك توك جديد أو غير نشط 30 يوماً</b>",
        "fr": "\n⚠️ <b>Nécessite un compte TikTok NOUVEAU ou inactif 30j</b>",
        "es": "\n⚠️ <b>Requiere cuenta TikTok NUEVA o inactiva +30d</b>",
        "zh": "\n⚠️ <b>需要 TikTok 新用户或 30 天未登录账号</b>",
        "pt": "\n⚠️ <b>Precisa conta TikTok NOVA ou inativa 30d</b>",
        "ru": "\n⚠️ <b>Нужен НОВЫЙ или неактивный 30д аккаунт TikTok</b>",
        "tr": "\n⚠️ <b>YENİ veya 30 gün aktif olmayan TikTok hesabı gerekir</b>",
    },
    "badge_old_user": {
        "en": "\n✅ <b>Existing TikTok accounts can slash this</b>",
        "ar": "\n✅ <b>حسابات تيك توك الحالية يمكنها مساعدة هذا الرابط</b>",
        "fr": "\n✅ <b>Les comptes TikTok existants peuvent aider</b>",
        "es": "\n✅ <b>Cuentas TikTok actuales pueden ayudar este enlace</b>",
        "zh": "\n✅ <b>现有 TikTok 老账号即可助力</b>",
        "pt": "\n✅ <b>Contas TikTok existentes podem ajudar</b>",
        "ru": "\n✅ <b>Обычные аккаунты TikTok подходят</b>",
        "tr": "\n✅ <b>Mevcut TikTok hesapları bu linke yardım edebilir</b>",
    },
    "daily_cap_reached": {
        "en": "🛑 You already used <b>{used}/{cap}</b> daily TikTok slashes today! Limits reset automatically at <b>12:00 AM Midnight (EST)</b>.",
        "ar": "🛑 لقد استخدمت <b>{used}/{cap}</b> مساعدات اليوم بالفعل! يتجدد العداد تلقائياً عند <b>12:00 منتصف الليل (EST)</b>.",
        "fr": "🛑 Vous avez déjà utilisé vos <b>{used}/{cap}</b> aides du jour ! Réinitialisation automatique à <b>00h00 (EST)</b>.",
        "es": "🛑 ¡Ya usaste <b>{used}/{cap}</b> ayudas hoy! Se reinicia automáticamente a las <b>12:00 AM (EST)</b>.",
        "zh": "🛑 你今天已完成 <b>{used}/{cap}</b> 次助力！次数将在美东 <b>00:00</b> 自动刷新。",
        "pt": "🛑 Você já usou <b>{used}/{cap}</b> ajudas hoje! Tudo reseta automaticamente à <b>meia-noite (EST)</b>.",
        "ru": "🛑 Вы уже использовали <b>{used}/{cap}</b> кликов за сегодня! Сброс в <b>00:00 (EST)</b>.",
        "tr": "🛑 Bugün <b>{used}/{cap}</b> günlük yardım hakkını kullandın! Gece <b>12:00 (EST)</b>'de sıfırlanır.",
    },
    "empty_queue_user": {
        "en": "📭 <b>No other open links in the queue right now!</b>\n\nPaste your TikTok link below to go live, and we'll notify you as soon as a new link opens!",
        "ar": "📭 <b>لا توجد روابط نشطة أخرى في الدور حالياً!</b>\n\nأرسل رابط تيك توك الخاص بك بالأسفل، وسننبهك فور دخول أي رابط جديد!",
        "fr": "📭 <b>Aucun autre lien actif dans la file pour le moment !</b>\n\nCollez votre lien TikTok ci-dessous et nous vous préviendrons dès qu'un lien s'ouvre !",
        "es": "📭 <b>¡No hay otros enlaces activos en la fila ahora!</b>\n\nPega tu enlace de TikTok abajo y te avisaremos apenas entre uno nuevo.",
        "zh": "📭 <b>队列中暂时没有其他链接！</b>\n\n请先粘贴你的 TikTok 链接上线，一有新链接我们会立刻通知你！",
        "pt": "📭 <b>Nenhum outro link ativo na fila agora!</b>\n\nCole seu link TikTok abaixo e avisaremos assim que surgir um novo!",
        "ru": "📭 <b>Сейчас нет других активных ссылок в очереди!</b>\n\nВставьте свою ссылку ниже, и мы сразу оповестим о новой!",
        "tr": "📭 <b>Şu an sırada başka aktif link yok!</b>\n\nTikTok linkini aşağıdan ekle, yeni bir link geldiğinde hemen haber verelim!",
    },
    "empty_paused": {
        "en": "⏸️ <b>{paused} open link(s) are currently on a 6h cooldown</b> after reaching TikTok's limit. We'll notify you as soon as a fresh link opens!",
        "ar": "⏸️ <b>يوجد {paused} رابطاً متوقفاً مؤقتاً لمدة 6 ساعات</b> بعد وصوله للحد الأقصى في تيك توك. سنبلغك فور توفر رابط جديد!",
        "fr": "⏸️ <b>{paused} lien(s) en pause 6h</b> après limite TikTok. Vous serez prévenu dès qu'un nouveau lien arrive !",
        "es": "⏸️ <b>{paused} enlace(s) en pausa 6h</b> por límite de TikTok. ¡Te avisaremos apenas abra uno nuevo!",
        "zh": "⏸️ <b>有 {paused} 条链接因达上限暂停 6 小时</b>，有新链接时我们会立即通知你！",
        "pt": "⏸️ <b>{paused} link(s) em pausa de 6h</b> após limite do TikTok. Avisaremos assim que abrir um novo!",
        "ru": "⏸️ <b>{paused} ссылок на паузе 6ч</b> из-за лимита TikTok. Мы сообщим о новых!",
        "tr": "⏸️ <b>{paused} link TikTok limiti nedeniyle 6 saat duraklatıldı.</b> Yeni link gelince hemen haber vereceğiz!",
    },
    "empty_skipped": {
        "en": "⏭️ <b>{skipped} skipped / {paused} paused open link(s) available.</b>\n\nTap <b>🔄 Try Latest Link Now</b> below to open the latest link right away!",
        "ar": "⏭️ <b>يوجد {skipped} رابط متخطّى / {paused} متوقف حالياً.</b>\n\nاضغط <b>🔄 جرّب أحدث رابط الآن</b> بالأسفل لفتحه فوراً!",
        "fr": "⏭️ <b>{skipped} lien(s) passé(s) / {paused} en pause disponible(s).</b>\n\nTouchez <b>🔄 Essayer le dernier lien</b> ci-dessous !",
        "es": "⏭️ <b>Hay {skipped} omitido(s) / {paused} pausado(s).</b>\n\nToca <b>🔄 Probar último enlace</b> abajo ahora.",
        "zh": "⏭️ <b>有 {skipped} 个已跳过 / {paused} 个暂停中的链接。</b>\n\n点击下方 <b>🔄 立即尝试最新链接</b> 即可打开！",
        "pt": "⏭️ <b>{skipped} pulado(s) / {paused} pausado(s) disponível(is).</b>\n\nToque em <b>🔄 Tentar Último Link</b> abaixo!",
        "ru": "⏭️ <b>Есть {skipped} пропущенных / {paused} на паузе.</b>\n\nНажмите <b>🔄 Открыть последнюю ссылку</b> ниже!",
        "tr": "⏭️ <b>{skipped} atlanmış / {paused} duraklatılmış link mevcut.</b>\n\nEn yeni linki açmak için <b>🔄 En Yeni Linki Dene</b>'ye dokun!",
    },
    "btn_try_latest": {
        "en": "🔄 Try Latest Link Now",
        "ar": "🔄 جرّب أحدث رابط الآن",
        "fr": "🔄 Essayer le dernier lien",
        "es": "🔄 Probar último enlace",
        "zh": "🔄 立即尝试最新链接",
        "pt": "🔄 Tentar Último Link",
        "ru": "🔄 Открыть последнюю ссылку",
        "tr": "🔄 En Yeni Linki Dene",
    },
    "timer_q_prompt": {
        "en": "\n\n⏱ <b>How much time is left on TikTok?</b> (Max 8/8 in 24h — tap below so urgent links go first!)",
        "ar": "\n\n⏱ <b>كم الوقت المتبقي في تيك توك؟</b> (الحد 8/8 خلال 24 ساعة — اختر بالأسفل لتُعطى الأولوية للروابط العاجلة!)",
        "fr": "\n\n⏱ <b>Combien de temps reste-t-il sur TikTok ?</b> (Max 8/8 en 24h — touchez ci-dessous pour prioriser !)",
        "es": "\n\n⏱ <b>¿Cuánto tiempo queda en TikTok?</b> (Máx 8/8 en 24h — toca abajo para priorizar enlaces urgentes!)",
        "zh": "\n\n⏱ <b>TikTok 倒计时还剩多少？</b>（24小时最多 8/8 次 — 点击下方让紧急链接优先！）",
        "pt": "\n\n⏱ <b>Quanto tempo resta no TikTok?</b> (Máx 8/8 em 24h — toque abaixo para priorizar links urgentes!)",
        "ru": "\n\n⏱ <b>Сколько времени осталось в TikTok?</b> (Макс. 8/8 за 24ч — нажмите ниже для приоритета!)",
        "tr": "\n\n⏱ <b>TikTok'ta ne kadar süre kaldı?</b> (24 saatte maks. 8/8 — acil linklere öncelik için aşağıya dokun!)",
    },
    "btn_exact_time": {
        "en": "✍️ Exact Time",
        "ar": "✍️ وقت محدد",
        "fr": "✍️ Heure exacte",
        "es": "✍️ Tiempo exacto",
        "zh": "✍️ 手动输入",
        "pt": "✍️ Tempo exato",
        "ru": "✍️ Ввести время",
        "tr": "✍️ Tam Süre",
    },
    "status_card": {
        "en": (
            "<b>📊 MY STATUS</b>\n"
            "• Helpers received: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Total helps: <b>{helps}</b> · Winners helped: <b>{wins_helped}</b> · Bonus: <b>{bonus_pts} pts</b>\n"
            "• Link mode: <b>{need_str}</b>\n"
            "• Status: <b>{status}</b> · Queue timer: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Code: <code>{code}</code>\n"
            "• Link: <code>{link}</code>\n"
            "• TikTok profile: {profile}\n\n"
            "<i>Link expired or maxed in TikTok? Tap Replace or paste a new link anytime!</i>"
        ),
        "ar": (
            "<b>📊 حالتي وتقدمي</b>\n"
            "• المساعدات المستلمة: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• إجمالي مساعداتك: <b>{helps}</b> · فائزون ساعدتهم: <b>{wins_helped}</b> · نقاطك: <b>{bonus_pts}</b>\n"
            "• نوع الرابط: <b>{need_str}</b>\n"
            "• الحالة: <b>{status}</b> · الوقت المتبقي: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• الكود: <code>{code}</code>\n"
            "• الرابط: <code>{link}</code>\n"
            "• حساب تيك توك: {profile}\n\n"
            "<i>انتهى الرابط أو وصل للحد الأقصى؟ اضغط استبدال أو أرسل رابطاً جديداً في أي وقت!</i>"
        ),
        "fr": (
            "<b>📊 MON STATUT</b>\n"
            "• Aides reçues : <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Total d'aides : <b>{helps}</b> · Gagnants aidés : <b>{wins_helped}</b> · Bonus : <b>{bonus_pts} pts</b>\n"
            "• Mode du lien : <b>{need_str}</b>\n"
            "• Statut : <b>{status}</b> · Délai : <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Code : <code>{code}</code>\n"
            "• Lien : <code>{link}</code>\n"
            "• Profil TikTok : {profile}\n\n"
            "<i>Lien expiré ou max atteint ? Remplacez ou collez un nouveau lien à tout moment !</i>"
        ),
        "es": (
            "<b>📊 MI ESTADO</b>\n"
            "• Ayudas recibidas: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Ayudas totales: <b>{helps}</b> · Ganadores ayudados: <b>{wins_helped}</b> · Bonus: <b>{bonus_pts} pts</b>\n"
            "• Modo: <b>{need_str}</b>\n"
            "• Estado: <b>{status}</b> · Tiempo: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Código: <code>{code}</code>\n"
            "• Enlace: <code>{link}</code>\n"
            "• Perfil TikTok: {profile}\n\n"
            "<i>¿Expiró o llegó al máximo? ¡Toca Reemplazar o pega un enlace nuevo cuando quieras!</i>"
        ),
        "zh": (
            "<b>📊 我的状态</b>\n"
            "• 已获助力：<b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• 累计助力：<b>{helps}</b> · 帮赢人数：<b>{wins_helped}</b> · 积分：<b>{bonus_pts}</b>\n"
            "• 链接模式：<b>{need_str}</b>\n"
            "• 状态：<b>{status}</b> · 剩余时间：<b>{q_left}</b>\n"
            "{extra_lines}"
            "• 邀请码：<code>{code}</code>\n"
            "• 链接：<code>{link}</code>\n"
            "• TikTok 账号：{profile}\n\n"
            "<i>链接过期或达上限？随时点击更换或直接发送新链接！</i>"
        ),
        "pt": (
            "<b>📊 MEU STATUS</b>\n"
            "• Ajudas recebidas: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Total de ajudas: <b>{helps}</b> · Ganhadores: <b>{wins_helped}</b> · Bônus: <b>{bonus_pts} pts</b>\n"
            "• Modo: <b>{need_str}</b>\n"
            "• Status: <b>{status}</b> · Tempo na fila: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Código: <code>{code}</code>\n"
            "• Link: <code>{link}</code>\n"
            "• Perfil TikTok: {profile}\n\n"
            "<i>Link expirou ou bateu o máximo? Troque ou cole um novo link quando quiser!</i>"
        ),
        "ru": (
            "<b>📊 МОЙ СТАТУС</b>\n"
            "• Получено кликов: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Всего помощей: <b>{helps}</b> · Побед: <b>{wins_helped}</b> · Бонус: <b>{bonus_pts} б.</b>\n"
            "• Режим: <b>{need_str}</b>\n"
            "• Статус: <b>{status}</b> · Таймер: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Код: <code>{code}</code>\n"
            "• Ссылка: <code>{link}</code>\n"
            "• Профиль TikTok: {profile}\n\n"
            "<i>Ссылка истекла или достигла лимита? Замените её в любой момент!</i>"
        ),
        "tr": (
            "<b>📊 DURUMUM</b>\n"
            "• Alınan yardım: <b>{filled}/{needed}</b>  {bar}\n"
            "{daily_line}\n"
            "• Toplam yardım: <b>{helps}</b> · Kazanan desteği: <b>{wins_helped}</b> · Puan: <b>{bonus_pts}</b>\n"
            "• Mod: <b>{need_str}</b>\n"
            "• Durum: <b>{status}</b> · Süre: <b>{q_left}</b>\n"
            "{extra_lines}"
            "• Kod: <code>{code}</code>\n"
            "• Link: <code>{link}</code>\n"
            "• TikTok profili: {profile}\n\n"
            "<i>Linkin süresi doldu veya limite ulaştıysa istediğin zaman yenisini gönderebilirsin!</i>"
        ),
    },
    "daily_left_line": {
        "en": "• Daily slashes left: <b>{left}/{cap}</b> (resets 12:00 AM EST)",
        "ar": "• المساعدات المتبقية اليوم: <b>{left}/{cap}</b> (تتجدد 12:00 AM EST)",
        "fr": "• Aides restantes aujourd'hui : <b>{left}/{cap}</b> (reset 00h00 EST)",
        "es": "• Ayudas disponibles hoy: <b>{left}/{cap}</b> (reinicia 12:00 AM EST)",
        "zh": "• 今日剩余助力次数：<b>{left}/{cap}</b>（美东 00:00 重置）",
        "pt": "• Ajudas restantes hoje: <b>{left}/{cap}</b> (reseta 12:00 AM EST)",
        "ru": "• Кликов на сегодня: <b>{left}/{cap}</b> (сброс в 00:00 EST)",
        "tr": "• Bugün kalan yardım: <b>{left}/{cap}</b> (gece 12:00 EST sıfırlanır)",
    },
    "status_pending_hint": {
        "en": "\n📩 You have a pending task — tap <b>🤝 2. Help Someone</b>.",
        "ar": "\n📩 لديك مهمة بانتظارك — اضغط <b>🤝 2. ساعد عضواً</b>.",
        "fr": "\n📩 Vous avez une tâche en attente — touchez <b>🤝 2. Aider un membre</b>.",
        "es": "\n📩 Tienes una tarea pendiente — toca <b>🤝 2. Ayudar a alguien</b>.",
        "zh": "\n📩 你有待完成任务 — 点击 <b>🤝 2. 帮助他人</b>。",
        "pt": "\n📩 Você tem uma tarefa pendente — toque em <b>🤝 2. Ajudar alguém</b>.",
        "ru": "\n📩 У вас есть активное задание — нажмите <b>🤝 2. Помочь другу</b>.",
        "tr": "\n📩 Bekleyen görevin var — <b>🤝 2. Birine Yardım Et</b>'e dokun.",
    },
    "task_closed_toast": {
        "en": "Task expired or already closed.",
        "ar": "انتهت المهمة أو أُغلقت بالفعل.",
        "fr": "Tâche déjà expirée ou fermée.",
        "es": "Tarea expirada o ya cerrada.",
        "zh": "该任务已过期或已关闭。",
        "pt": "Tarefa expirada ou já fechada.",
        "ru": "Задание уже истекло или закрыто.",
        "tr": "Görev süresi doldu veya kapandı.",
    },
    "skipped_msg": {
        "en": "⏭ Skipped.",
        "ar": "⏭ تم التخطي.",
        "fr": "⏭ Passé.",
        "es": "⏭ Saltado.",
        "zh": "⏭ 已跳过。",
        "pt": "⏭ Pulado.",
        "ru": "⏭ Пропущено.",
        "tr": "⏭ Geçildi.",
    },
    "strike_warn_skip": {
        "en": "⚠️ Warning: skipping again will auto-ban your account.",
        "ar": "⚠️ تحذير: تكرار التخطي مرة أخرى سيؤدي لحظرك تلقائياً.",
        "fr": "⚠️ Attention : un autre passage entraînera un bannissement.",
        "es": "⚠️ Aviso: saltar otra vez bloqueará tu cuenta automáticamente.",
        "zh": "⚠️ 警告：再次跳过将自动封禁账号。",
        "pt": "⚠️ Aviso: pular novamente vai banir sua conta automaticamente.",
        "ru": "⚠️ Предупреждение: следующий пропуск приведёт к бану.",
        "tr": "⚠️ Uyarı: tekrar atlarsan hesabın otomatik engellenir.",
    },
    "strike_warn_fast": {
        "en": "⚠️ Warning: 1 more fast-click strike and you will be auto-banned.",
        "ar": "⚠️ تحذير: مخالفة سرعة أخرى وستُحظر تلقائياً.",
        "fr": "⚠️ Attention : encore 1 avertissement de clic rapide = bannissement.",
        "es": "⚠️ Aviso: 1 falta más por clic rápido y serás bloqueado.",
        "zh": "⚠️ 警告：再有 1 次过快点击将被自动封禁。",
        "pt": "⚠️ Aviso: mais 1 aviso de clique rápido e você será banido.",
        "ru": "⚠️ Предупреждение: ещё 1 быстрый клик и будет авто-бан.",
        "tr": "⚠️ Uyarı: 1 hızlı tık uyarısı daha alırsan engellenirsin.",
    },
    "open_link_first_toast": {
        "en": "Open the TikTok link first before tapping ✅ I helped!",
        "ar": "افتح رابط تيك توك أولاً ثم اضغط ✅ قمت بالمساعدة!",
        "fr": "Ouvrez d'abord le lien TikTok avant de confirmer !",
        "es": "¡Abre el enlace de TikTok primero antes de confirmar!",
        "zh": "请先打开 TikTok 链接再点击 ✅ 我已助力！",
        "pt": "Abra o link do TikTok primeiro antes de confirmar!",
        "ru": "Сначала откройте ссылку TikTok, затем подтверждайте!",
        "tr": "Önce TikTok linkini açıp sonra ✅ Yardım Ettim'e bas!",
    },
    "wait_gap_toast": {
        "en": "Please wait {sec}s and finish slashing in TikTok first.",
        "ar": "انتظر {sec} ثانية وأكمل المساعدة داخل تيك توك أولاً.",
        "fr": "Patientez {sec}s et terminez dans TikTok d'abord.",
        "es": "Espera {sec}s y termina primero dentro de TikTok.",
        "zh": "请等待 {sec} 秒并在 TikTok 中完成助力。",
        "pt": "Aguarde {sec}s e conclua no TikTok primeiro.",
        "ru": "Подождите {sec}с и завершите переход в TikTok.",
        "tr": "Lütfen {sec} sn bekleyip TikTok'ta işlemi tamamla.",
    },
    "btn_error_guide": {
        "en": "💡 TikTok Error? Tap for Easy Fix",
        "ar": "💡 مشكلة في تيك توك؟ اضغط للحل السريع",
        "fr": "💡 Erreur TikTok ? Solution rapide",
        "es": "💡 ¿Error en TikTok? Solución fácil",
        "zh": "💡 TikTok 报错？点此看解决方法",
        "pt": "💡 Erro no TikTok? Veja a solução",
        "ru": "💡 Ошибка TikTok? Быстрое решение",
        "tr": "💡 TikTok Hatası mı? Kolay Çözüm",
    },
    "error_guide_msg": {
        "en": (
            "💡 <b>TIKTOK HELP — WHAT TO DO ON EACH SCREEN</b>\n"
            "──────────────────\n"
            "1️⃣ <b>\"Unsuccessful\" / Couldn't help:</b>\n"
            "   • Use your <b>phone's TikTok app</b> (not PC), turn <b>OFF VPN</b>,\n"
            "     update TikTok, clear app cache, and tap <b>❌ Unsuccessful</b> here.\n\n"
            "2️⃣ <b>\"You helped this friend before\":</b>\n"
            "   • Tap <b>🔁 Helped this friend before</b> — we'll move you to the\n"
            "     next user automatically (0 penalty).\n\n"
            "3️⃣ <b>\"Friend reached maximum / activity ended\":</b>\n"
            "   • Tap <b>✋ Reached Max</b> — that link is paused and the owner\n"
            "     is asked to paste a fresh link.\n\n"
            "4️⃣ <b>\"You reached your daily limit\":</b>\n"
            "   • Tap <b>🛑 Daily Limit Reached</b> — you're paused safely until\n"
            "     <b>12:00 AM</b> reset, or you can post a new link anytime!"
        ),
        "ar": (
            "💡 <b>حل سريع لمشاكل تيك توك — ماذا تفعل في كل حالة؟</b>\n"
            "──────────────────\n"
            "1️⃣ <b>\"غير ناجح\" / لم تنجح المساعدة:</b>\n"
            "   • افتح داخل <b>تطبيق تيك توك على الهاتف</b> (وليس الكمبيوتر)،\n"
            "     أغلق <b>VPN</b>، حدّث التطبيق أو امسح الكاش، واضغط <b>❌ لم تنجح</b> هنا.\n\n"
            "2️⃣ <b>\"ساعدت هذا الصديق من قبل\":</b>\n"
            "   • اضغط <b>🔁 ساعدته من قبل</b> — ينقلك البوت فوراً لعضو آخر بدون أي مخالفة.\n\n"
            "3️⃣ <b>\"وصل للحد الأقصى / انتهت الفعالية\":</b>\n"
            "   • اضغط <b>✋ وصل للحد الأقصى</b> — يُطلب من صاحبه إرسال رابط جديد.\n\n"
            "4️⃣ <b>\"بلغت الحد اليومي للمساعدة\":</b>\n"
            "   • اضغط <b>🛑 وصلت للحد اليومي</b> — يتجدد تلقائياً <b>12:00 منتصف الليل</b>،\n"
            "     وإذا أرسلت رابطاً جديداً تستمر فوراً!"
        ),
        "fr": (
            "💡 <b>AIDE TIKTOK — QUE FAIRE SELON LE MESSAGE ?</b>\n"
            "──────────────────\n"
            "1️⃣ <b>« Échec » / Impossible d'aider :</b>\n"
            "   • Ouvrez dans l'<b>appli TikTok sur téléphone</b>, coupez le <b>VPN</b>,\n"
            "     mettez à jour / videz le cache, puis touchez <b>❌ Échec</b>.\n\n"
            "2️⃣ <b>« Vous avez déjà aidé cet ami » :</b>\n"
            "   • Touchez <b>🔁 Déjà aidé avant</b> — on passe à un autre membre (0 pénalité).\n\n"
            "3️⃣ <b>« Maximum atteint / terminé » :</b>\n"
            "   • Touchez <b>✋ Max atteint</b> — le propriétaire recevra une alerte.\n\n"
            "4️⃣ <b>« Limite quotidienne atteinte » :</b>\n"
            "   • Touchez <b>🛑 Limite atteinte</b> — réinitialisation auto à <b>minuit</b>,\n"
            "     ou postez un nouveau lien pour continuer !"
        ),
        "es": (
            "💡 <b>GUÍA RÁPIDA — ¿QUÉ HACER CON CADA MENSAJE?</b>\n"
            "──────────────────\n"
            "1️⃣ <b>\"No se pudo ayudar\" / Error:</b>\n"
            "   • Usa la <b>app de TikTok en el móvil</b> (no PC), apaga el <b>VPN</b>,\n"
            "     actualiza o limpia caché y toca <b>❌ No funcionó</b> aquí.\n\n"
            "2️⃣ <b>\"Ya ayudaste a este amigo antes\":</b>\n"
            "   • Toca <b>🔁 Ya ayudé antes</b> — pasamos al siguiente usuario (0 falta).\n\n"
            "3️⃣ <b>\"Alcanzó el máximo / expiró\":</b>\n"
            "   • Toca <b>✋ Límite alcanzado</b> — se le pedirá un enlace nuevo.\n\n"
            "4️⃣ <b>\"Límite diario alcanzado\":</b>\n"
            "   • Toca <b>🛑 Límite diario</b> — se reinicia a las <b>12:00 AM</b>,\n"
            "     ¡o envía un enlace nuevo cuando quieras!"
        ),
        "zh": (
            "💡 <b>TikTok 常见问题快速处理指南</b>\n"
            "──────────────────\n"
            "1️⃣ <b>提示“助力失败”/ 打不开：</b>\n"
            "   • 请用<b>手机 TikTok App</b> 打开（非电脑），关闭 <b>VPN</b>，\n"
            "     更新 App 或清理缓存后点这里的 <b>❌ 助力失败</b>。\n\n"
            "2️⃣ <b>提示“之前已助力过该好友”：</b>\n"
            "   • 点 <b>🔁 之前已助力过</b> — 自动为你换下一位成员（不扣分）。\n\n"
            "3️⃣ <b>提示“对方已达上限 / 活动结束”：</b>\n"
            "   • 点 <b>✋ 对方已达上限</b> — 系统会通知对方换新链接。\n\n"
            "4️⃣ <b>提示“今日助力次数已用完”：</b>\n"
            "   • 点 <b>🛑 今日已达上限</b> — <b>00:00</b> 自动重置，发送新链接可继续！"
        ),
        "pt": (
            "💡 <b>AJUDA RÁPIDA — O QUE FAZER EM CADA ERRO</b>\n"
            "──────────────────\n"
            "1️⃣ <b>\"Não foi possível ajudar\" / Erro:</b>\n"
            "   • Abra no <b>app TikTok do celular</b> (não PC), desligue a <b>VPN</b>,\n"
            "     atualize ou limpe o cache e toque em <b>❌ Sem sucesso</b>.\n\n"
            "2️⃣ <b>\"Você já ajudou este amigo antes\":</b>\n"
            "   • Toque em <b>🔁 Já ajudei antes</b> — pulamos para o próximo (0 falta).\n\n"
            "3️⃣ <b>\"Limite máximo / encerrado\":</b>\n"
            "   • Toque em <b>✋ Limite máximo</b> — avisaremos o dono para trocar o link.\n\n"
            "4️⃣ <b>\"Limite diário atingido\":</b>\n"
            "   • Toque em <b>🛑 Limite diário</b> — zera às <b>00:00</b>,\n"
            "     ou envie um novo link para continuar!"
        ),
        "ru": (
            "💡 <b>БЫСТРАЯ ПОМОЩЬ — ЧТО НАЖИМАТЬ ПРИ ОШИБКАХ</b>\n"
            "──────────────────\n"
            "1️⃣ <b>«Не удалось помочь» / Ошибка:</b>\n"
            "   • Откройте в <b>приложении TikTok на телефоне</b> (не на ПК), выключите <b>VPN</b>,\n"
            "     обновите TikTok/очистите кэш и нажмите <b>❌ Не удалось</b>.\n\n"
            "2️⃣ <b>«Вы уже помогали этому другу»:</b>\n"
            "   • Нажмите <b>🔁 Уже помогал раньше</b> — переключим на другого участника.\n\n"
            "3️⃣ <b>«У друга лимит / акция завершена»:</b>\n"
            "   • Нажмите <b>✋ Лимит у друга</b> — попросим владельца прислать новую ссылку.\n\n"
            "4️⃣ <b>«Дневной лимит исчерпан»:</b>\n"
            "   • Нажмите <b>🛑 Дневной лимит</b> — сброс в <b>00:00</b>, либо отправьте новую ссылку!"
        ),
        "tr": (
            "💡 <b>HIZLI ÇÖZÜM — HER TIKTOK MESAJINDA NE YAPMALI?</b>\n"
            "──────────────────\n"
            "1️⃣ <b>\"Yardım başarısız\" / Açılmadı:</b>\n"
            "   • PC değil <b>telefondaki TikTok uygulaması</b> ile açın, <b>VPN</b> kapatın,\n"
            "     güncelleyip önbelleği temizleyin ve <b>❌ Başarısız</b>'a basın.\n\n"
            "2️⃣ <b>\"Bu arkadaşa daha önce yardım ettin\":</b>\n"
            "   • <b>🔁 Daha önce yardım ettim</b>'e basın — cezasız sıradakine geçilir.\n\n"
            "3️⃣ <b>\"Maksimuma ulaştı / süresi bitti\":</b>\n"
            "   • <b>✋ Maksimuma ulaştı</b>'ya basın — sahibinden yeni link istenir.\n\n"
            "4️⃣ <b>\"Günlük limit doldu\":</b>\n"
            "   • <b>🛑 Günlük limit doldu</b>'ya basın — <b>00:00</b>'da sıfırlanır ya da yeni link atın!"
        ),
    },
    "btn_paste_game_link": {
        "en": "🔗 Paste My Game Link",
        "ar": "🔗 الصق رابط لعبتي",
        "fr": "🔗 Coller mon lien de jeu",
        "es": "🔗 Pegar enlace de juego",
        "zh": "🔗 粘贴我的活动链接",
        "pt": "🔗 Colar link do jogo",
        "ru": "🔗 Вставить ссылку игры",
        "tr": "🔗 Oyun Linkimi Yapıştır",
    },
    "btn_games_hub": {
        "en": "🎮 All TikTok Reward Games",
        "ar": "🎮 جميع ألعاب مكافآت تيك توك",
        "fr": "🎮 Tous les jeux TikTok",
        "es": "🎮 Todos los juegos TikTok",
        "zh": "🎮 全部 TikTok 奖励活动",
        "pt": "🎮 Todos os jogos TikTok",
        "ru": "🎮 Все игры наград TikTok",
        "tr": "🎮 Tüm TikTok Ödül Oyunları",
    },
    "ad_cap_pro_gifts": {
        "en": (
            "🎁 <b>CLAIM REAL TIKTOK PRO GIFTS WITH OUR QUEUE!</b>\n"
            "Members on <b>TikTok Pro</b> (<code>pro.tiktok.com</code>) are redeeming <b>Gift Cards, Amazon Alexa / Echo Dot, AirPods / DotPods, Medicube Skincare &amp; Beauty items</b> every week!\n\n"
            "👥 <b>{users}</b> active members are trading real clicks 24/7 — paste your TikTok Pro link below &amp; help 1 person to unlock gifts way faster! 👇"
        ),
        "ar": (
            "🎁 <b>احصل على هدايا TikTok Pro الحقيقية مع مجتمعنا!</b>\n"
            "اللاعبون في <b>تيك توك برو</b> (<code>pro.tiktok.com</code>) يربحون الآن <b>بطاقات هدايا، أليكسا Echo Dot، سماعات AirPods، ومستحضرات التجميل والعناية بالبشرة Medicube</b>!\n\n"
            "👥 <b>{users}</b> عضو يتبادلون الضغطات الحقيقية الآن — الصق رابط تيك توك برو أدناه وساعد عضواً لتجمع النقاط وتطلب هديتك أسرع! 👇"
        ),
        "fr": (
            "🎁 <b>RÉCLAMEZ DE VRAIS CADEAUX SUR TIKTOK PRO !</b>\n"
            "Les joueurs sur <b>TikTok Pro</b> (<code>pro.tiktok.com</code>) débloquent <b>Cartes Cadeaux, Alexa Echo Dot, AirPods / écouteurs, et soins beauté Medicube</b> grâce aux clics d'amis !\n\n"
            "👥 <b>{users}</b> membres cliquent en direct — collez votre lien TikTok Pro ci-dessous et passez à la récompense ! 👇"
        ),
        "es": (
            "🎁 <b>¡RECLAMA REGALOS REALES EN TIKTOK PRO!</b>\n"
            "Usuarios en <b>TikTok Pro</b> (<code>pro.tiktok.com</code>) están canjeando <b>Tarjetas de Regalo, Alexa Echo Dot, AirPods / auriculares y cosméticos Medicube</b> cada semana.\n\n"
            "👥 <b>{users}</b> miembros ayudan 24/7 — ¡pega tu enlace TikTok Pro abajo y ayuda a 1 persona para acelerar tu premio! 👇"
        ),
        "zh": (
            "🎁 <b>用 TikTok Pro 真实互助兑换热门实物大礼！</b>\n"
            "<b>TikTok Pro</b>（<code>pro.tiktok.com</code>）玩家都在兑换：<b>礼品卡、Alexa / Echo Dot 音箱、AirPods / 耳机、Medicube 护肤美妆</b>等真实奖品！\n\n"
            "👥 <b>{users}</b> 位活跃成员全天互点 — 在下方粘贴你的 TikTok Pro 链接，更快集齐积分免费兑奖！👇"
        ),
        "pt": (
            "🎁 <b>RESGATE PRÊMIOS REAIS NO TIKTOK PRO COM A COMUNIDADE!</b>\n"
            "Quem joga no <b>TikTok Pro</b> (<code>pro.tiktok.com</code>) já está resgatando <b>Gift Cards, Alexa Echo Dot, AirPods e cosméticos Medicube</b>!\n\n"
            "👥 <b>{users}</b> membros clicam 24h — cole seu link do TikTok Pro abaixo e ajude 1 membro para acelerar seu resgate! 👇"
        ),
        "ru": (
            "🎁 <b>ЗАБИРАЙТЕ РЕАЛЬНЫЕ ПОДАРКИ В TIKTOK PRO!</b>\n"
            "Участники <b>TikTok Pro</b> (<code>pro.tiktok.com</code>) забирают <b>подарочные карты, Alexa Echo Dot, AirPods и косметику Medicube</b> с помощью взаимных кликов!\n\n"
            "👥 <b>{users}</b> активных участников в сети — вставьте ссылку TikTok Pro ниже и помогите 1 человеку! 👇"
        ),
        "tr": (
            "🎁 <b>TIKTOK PRO İLE GERÇEK HEDİYELERİ TOPLA!</b>\n"
            "<b>TikTok Pro</b> (<code>pro.tiktok.com</code>) üyeleri her hafta <b>Hediye Kartları, Alexa Echo Dot, AirPods / kulaklık ve Medicube kozmetik ürünleri</b> kazanıyor!\n\n"
            "👥 <b>{users}</b> aktif üye 7/24 tıklıyor — TikTok Pro linkini aşağıya yapıştır ve hediyeni çok daha hızlı al! 👇"
        ),
    },
    "ad_cap_spinner": {
        "en": (
            "🎡 <b>DON'T LEAVE FREE SPINS UNUSED TONIGHT!</b>\n"
            "Did you open TikTok's <b>Lucky Wheel / Spinner</b> today? Every invite click stacks extra spins toward real Shop credits &amp; gift prizes.\n\n"
            "👥 <b>{users}</b> members are exchanging clicks right now — paste your Spinner or Slash link once and let real phones push it faster before midnight reset! 👇"
        ),
        "ar": (
            "🎡 <b>لا تترك لفّات عجلة الحظ تضيع الليلة!</b>\n"
            "هل جرّبت لعبة <b>العجلة / السبينر</b> في تيك توك؟ كل نقرة عبر رابطك تمنحك لفّات إضافية وجوائز متجر حقيقية.\n\n"
            "👥 <b>{users}</b> عضو يتبادلون الضغطات الآن — الصق رابط السبينر أو السلاش مرة واحدة ودع الأعضاء يرفعونه قبل منتصف الليل! 👇"
        ),
        "fr": (
            "🎡 <b>NE LAISSEZ PAS VOS TOURS GRATUITS EXPIRER !</b>\n"
            "Vous jouez à la <b>Roue / Spinner TikTok</b> ? Chaque clic reçu ajoute des lancers bonus pour débloquer des récompenses.\n\n"
            "👥 <b>{users}</b> membres s'entraident en direct — collez votre lien Spinner ou Slash et profitez avant minuit ! 👇"
        ),
        "es": (
            "🎡 <b>¡NO DEJES PERDER TUS GIROS GRATIS HOY!</b>\n"
            "¿Tienes activa la <b>Ruleta / Spinner de TikTok</b>? Cada clic en tu enlace suma giros extra para reclamar recompensas reales.\n\n"
            "👥 <b>{users}</b> miembros ayudan ahora — ¡pega tu enlace Spinner o Slash antes del reinicio de medianoche! 👇"
        ),
        "zh": (
            "🎡 <b>别让今天的免费转盘次数白白过期！</b>\n"
            "你在玩 TikTok <b>幸运转盘 / Spinner</b> 吗？每次好友助力都能增加抽奖次数与奖励进度。\n\n"
            "👥 当前已有 <b>{users}</b> 位成员在线互助 — 立即粘贴你的转盘或砍价链接，趁零点重置前加速冲榜！👇"
        ),
        "pt": (
            "🎡 <b>NÃO DEIXE SEUS GIROS GRÁTIS EXPIRAREM HOJE!</b>\n"
            "Jogando a <b>Roleta / Spinner do TikTok</b>? Cada clique no seu link garante giros extras para resgatar prêmios.\n\n"
            "👥 <b>{users}</b> membros estão clicando agora — cole seu link Spinner ou Slash antes da meia-noite! 👇"
        ),
        "ru": (
            "🎡 <b>НЕ ТЕРЯЙТЕ БЕСПЛАТНЫЕ ВРАЩЕНИЯ СЕГОДНЯ!</b>\n"
            "Открыли <b>Колесо удачи / Spinner</b> в TikTok? Каждый клик по ссылке даёт дополнительные вращения и бонусы.\n\n"
            "👥 <b>{users}</b> участников уже в очереди — вставьте ссылку Spinner или Slash до сброса в полночь! 👇"
        ),
        "tr": (
            "🎡 <b>BUGÜNKÜ ÜCRETSİZ ÇEVİRMELERİN BOŞA GİTMESİN!</b>\n"
            "TikTok <b>Şans Çarkı / Spinner</b> oynuyor musun? Linkine gelen her tıklama ekstra çevirme ve ödül kazandırır.\n\n"
            "👥 <b>{users}</b> üye şu an aktif yardım ediyor — gece yarısı sıfırlanmadan Spinner veya Slash linkini hemen yapıştır! 👇"
        ),
    },
    "ad_cap_tree": {
        "en": (
            "🌳 <b>CLAIM YOUR TREE POINTS BEFORE RESET!</b>\n"
            "Playing TikTok's <b>Fruit / Point Tree</b>? Most players miss easy daily water &amp; point drops simply because they play alone.\n\n"
            "👥 <b>{users}</b> active members are ready to tap for you — drop your Tree invite link below so your points grow faster today! 👇"
        ),
        "ar": (
            "🌳 <b>اجمع نقاط شجرة تيك توك قبل انتهاء اليوم!</b>\n"
            "هل تلعب <b>شجرة النقاط / السقي</b> في تيك توك؟ الكثير يضيعون النقاط المجانية لأنهم يلعبون وحدهم.\n\n"
            "👥 <b>{users}</b> عضو نشط جاهزون لدعم رابطك الآن — أرسل رابط الشجرة أو السلاش لتنمو نقاطك أسرع اليوم! 👇"
        ),
        "fr": (
            "🌳 <b>RÉCUPÉREZ VOS POINTS D'ARBRE AUJOURD'HUI !</b>\n"
            "Vous jouez à l'<b>Arbre à points TikTok</b> ? Ne perdez plus vos gouttes et points quotidiens en jouant seul.\n\n"
            "👥 <b>{users}</b> membres actifs cliquent chaque jour — déposez votre lien ci-dessous pour accélérer vos gains ! 👇"
        ),
        "es": (
            "🌳 <b>¡RECLAMA LOS PUNTOS DE TU ÁRBOL HOY!</b>\n"
            "¿Juegas al <b>Árbol de Puntos de TikTok</b>? Muchos pierden gotas y puntos diarios por no tener quién clique su enlace.\n\n"
            "👥 <b>{users}</b> miembros activos están listos — ¡pega tu enlace aquí y haz crecer tus puntos más rápido! 👇"
        ),
        "zh": (
            "🌳 <b>别错过今天的 TikTok 果树积分与水滴奖励！</b>\n"
            "单打独斗太慢了？把你的<b>果树 / 浇水助力链接</b>发进互助队列，让真实成员帮你一起集分。\n\n"
            "👥 <b>{users}</b> 位活跃成员正在互助中 — 马上发送你的活动链接更快兑奖！👇"
        ),
        "pt": (
            "🌳 <b>RESGATE SEUS PONTOS DA ÁRVORE HOJE!</b>\n"
            "Está jogando a <b>Árvore de Pontos do TikTok</b>? Não perca gotas e bônus diários jogando sozinho.\n\n"
            "👥 <b>{users}</b> membros ativos clicam juntos — cole seu link abaixo para acumular pontos muito mais rápido! 👇"
        ),
        "ru": (
            "🌳 <b>ЗАБЕРИТЕ БАЛЛЫ ДЕРЕВА В TIKTOK СЕГОДНЯ!</b>\n"
            "Собираете очки в <b>Денежном / Фруктовом дереве</b>? В одиночку капли и бонусы набираются вдвое медленнее.\n\n"
            "👥 <b>{users}</b> активных участников готовы нажать вашу ссылку — добавьте её в очередь сейчас! 👇"
        ),
        "tr": (
            "🌳 <b>BUGÜNKÜ AĞAÇ PUANLARINI KAÇIRMA!</b>\n"
            "TikTok <b>Puan Ağacı / Sulama</b> oyununu mu oynuyorsun? Tek başına günlük damlaları toplamak zor.\n\n"
            "👥 <b>{users}</b> aktif üye tıklamaya hazır — ağaç veya slash linkini aşağıdan paylaş, puanların hızla dolsun! 👇"
        ),
    },
    "ad_cap_ticket": {
        "en": (
            "🎟️ <b>STACK PURPLE TICKET + SHOP CREDITS FASTER!</b>\n"
            "Smart players don't rely on one link — combine your <b>Purple Ticket / Daily Check-In</b> link with our <b>Slash &amp; Free</b> queue to cash out coupons faster.\n\n"
            "👥 <b>{users}</b> members online now — share your active reward link &amp; help 1 person to get pushed next! 👇"
        ),
        "ar": (
            "🎟️ <b>اجمع بطاقة Purple Ticket ورصيد التسوق أسرع!</b>\n"
            "اللاعبون الأذكياء لا يكتفون برابط واحد — شارك رابط <b>Purple Ticket / المكافآت اليومية</b> مع طابور السلاش لتحصل على القسائم أسرع.\n\n"
            "👥 <b>{users}</b> عضو متصل الآن — أرسل رابطك وساعد عضواً ليُدفع رابطك فوراً! 👇"
        ),
        "fr": (
            "🎟️ <b>CUMULEZ VOS CRÉDITS PURPLE TICKET PLUS VITE !</b>\n"
            "Ne jouez pas à un seul jeu : partagez aussi votre lien <b>Purple Ticket / Récompenses</b> dans notre file vérifiée.\n\n"
            "👥 <b>{users}</b> membres en ligne — envoyez votre lien et aidez un membre pour passer en priorité ! 👇"
        ),
        "es": (
            "🎟️ <b>¡ACUMULA CRÉDITOS PURPLE TICKET MÁS RÁPIDO!</b>\n"
            "Combina tu enlace de <b>Purple Ticket / Tienda TikTok</b> con la fila oficial para canjear cupones en menos tiempo.\n\n"
            "👥 <b>{users}</b> miembros conectados — ¡envía tu enlace ahora y ayuda a uno para subir en la fila! 👇"
        ),
        "zh": (
            "🎟️ <b>Purple Ticket 与购物券额度加速解锁！</b>\n"
            "聪明的玩家不只发一个活动 — 把你的 <b>Purple Ticket / 每日奖励链接</b>也放进队列，大家一起互点更快提现换券！\n\n"
            "👥 <b>{users}</b> 位成员在线 — 发送链接并互助 1 位成员，下一位就推你！👇"
        ),
        "pt": (
            "🎟️ <b>ACUMULE CRÉDITOS DO PURPLE TICKET MAIS RÁPIDO!</b>\n"
            "Combine seu link de <b>Purple Ticket / Cupons TikTok</b> com nossa fila oficial e resgate recompensas mais cedo.\n\n"
            "👥 <b>{users}</b> membros online agora — envie seu link e ajude 1 pessoa para ganhar impulso! 👇"
        ),
        "ru": (
            "🎟️ <b>НАКАПЛИВАЙТЕ КУПОНЫ PURPLE TICKET БЫСТРЕЕ!</b>\n"
            "Используйте <b>Purple Ticket и ежедневные бонусы TikTok</b> вместе с нашей очередью, чтобы быстрее дойти до вывода.\n\n"
            "👥 <b>{users}</b> участников в сети — отправьте ссылку и помогите 1 человеку, чтобы продвинуть свою! 👇"
        ),
        "tr": (
            "🎟️ <b>PURPLE TICKET &amp; MAĞAZA KREDİLERİNİ HIZLA TOPLA!</b>\n"
            "Sadece tek oyunla kalma — <b>Purple Ticket / Günlük Ödül</b> linkini de gönder, gerçek üyeler tıklasın.\n\n"
            "👥 <b>{users}</b> üye şu an aktif — linkini bırak ve 1 kişiye yardım ederek öne geç! 👇"
        ),
    },
    "ad_cap_slash": {
        "en": (
            "⚔️ <b>YOUR $0 SLASH CARD WON'T FINISH ITSELF!</b>\n"
            "Remember why you joined: finishing a card before TikTok's <b>24h countdown</b> drops it to <b>$0.00</b>.\n\n"
            "👥 <b>{users}</b> active members are slashing live — paste your freshest link &amp; help 1 member right now so the community pushes yours next! 👇"
        ),
        "ar": (
            "⚔️ <b>بطاقتك المجانية $0 لن تكتمل وحدها!</b>\n"
            "تذكّر هدفك: إكمال الضغطات قبل انتهاء <b>عداد الـ 24 ساعة</b> للحصول على هديتك مجاناً.\n\n"
            "👥 <b>{users}</b> عضو نشط يتبادلون الآن — أرسل رابطك المحدّث وساعد عضواً الآن ليصل دور رابطك فوراً! 👇"
        ),
        "fr": (
            "⚔️ <b>VOTRE CARTE À 0€ NE SE REMPLIRA PAS SEULE !</b>\n"
            "Le compte à rebours <b>24h</b> avance : gardez un lien frais dans la file et donnez un coup de pouce pour passer ensuite.\n\n"
            "👥 <b>{users}</b> membres actifs vous attendent — cliquez maintenant ! 👇"
        ),
        "es": (
            "⚔️ <b>¡TU TARJETA DE $0 NO SE COMPLETA SOLA!</b>\n"
            "El reloj de <b>24 horas</b> sigue corriendo — mantén tu enlace activo y ayuda a un miembro para que todos empujen el tuyo.\n\n"
            "👥 <b>{users}</b> miembros activos están en línea ahora mismo. 👇"
        ),
        "zh": (
            "⚔️ <b>别让 24 小时倒计时白白结束！</b>\n"
            "距离 <b>$0 免单</b>只差最后几次助力 — 保持你的最新链接在线，并帮 1 位成员点一下，大家立刻推你！\n\n"
            "👥 当前有 <b>{users}</b> 位真实成员在线互助中。👇"
        ),
        "pt": (
            "⚔️ <b>SEU PRÊMIO DE $0 NÃO SE COMPLETA SOZINHO!</b>\n"
            "O cronômetro de <b>24h</b> continua rodando — mantenha um link novo ativo e ajude 1 membro para ser o próximo.\n\n"
            "👥 <b>{users}</b> membros ativos estão clicando agora mesmo. 👇"
        ),
        "ru": (
            "⚔️ <b>ВАША КАРТА НА $0 САМА СЕБЯ НЕ ЗАКРОЕТ!</b>\n"
            "Таймер <b>24 часа</b> тикает — держите свежую ссылку в очереди и помогите 1 участнику, чтобы мы продвинули вас следующим.\n\n"
            "👥 <b>{users}</b> участников уже активно помогают! 👇"
        ),
        "tr": (
            "⚔️ <b>$0 ÖDÜL KARTIN KENDİLİĞİNDEN DOLMAZ!</b>\n"
            "<b>24 saatlik sayaç</b> ilerliyor — taze linkini paylaş ve 1 üyeye yardım et ki topluluk senin linkini öne alsın.\n\n"
            "👥 <b>{users}</b> aktif üye şu an sırada! 👇"
        ),
    },
    "games_hub_msg": {
        "en": (
            "🎮 <b>ALL TIKTOK REWARD GAMES SUPPORTED HERE</b>\n"
            "──────────────────\n"
            "You can paste ANY official TikTok reward invite link below — the bot verifies &amp; rotates all of them:\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free ($0 Items)</b> — share your Cut-Price / Slash invite link\n"
            "2️⃣ <b>🎁 TikTok Pro Gifts (<code>pro.tiktok.com</code>)</b> — Gift Cards, Alexa Echo Dot, AirPods, Medicube &amp; cosmetics\n"
            "3️⃣ <b>🎡 Lucky Spinner / Cash Wheel</b> — share your spin-invite link for extra wheel turns\n"
            "4️⃣ <b>🌳 Tree Points / Fruit Water</b> — share your Tree invite link to claim water &amp; points\n"
            "5️⃣ <b>🎟️ Purple Ticket &amp; Daily Rewards</b> — share your Ticket / Shop credits referral link\n\n"
            "📲 <i>Tip: Open TikTok on your phone → tap the event's Share / Invite button → Copy Link → paste it right here!</i>"
        ),
        "ar": (
            "🎮 <b>جميع ألعاب مكافآت تيك توك المدعومة هنا</b>\n"
            "──────────────────\n"
            "يمكنك لصق أي رابط دعوة رسمي لمكافآت تيك توك وسيدعمه البوت مباشرة:\n\n"
            "1️⃣ <b>⚔️ سلاش أند فري (Slash &amp; Free)</b> — رابط خفض السعر إلى $0\n"
            "2️⃣ <b>🎁 هدايا تيك توك برو (<code>pro.tiktok.com</code>)</b> — بطاقات هدايا، Echo Dot، سماعات AirPods، ومنتجات Medicube\n"
            "3️⃣ <b>🎡 عجلة الحظ (Lucky Spinner)</b> — رابط دعوة لجمع لفّات إضافية\n"
            "4️⃣ <b>🌳 شجرة النقاط (Tree Points)</b> — رابط دعوة للسقي وجمع النقاط\n"
            "5️⃣ <b>🎟️ البطاقة البنفسجية (Purple Ticket)</b> — رابط رصيد المتجر والمكافآت اليومية\n\n"
            "📲 <i>نصيحة: افتح تيك توك من هاتفك ← اضغط مشاركة/دعوة داخل اللعبة ← نسخ الرابط ← الصقه هنا مباشرة!</i>"
        ),
        "fr": (
            "🎮 <b>TOUS LES JEUX TIKTOK ACCEPTÉS ICI</b>\n"
            "──────────────────\n"
            "Collez n'importe lequel de vos liens d'invitation TikTok officiels :\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free</b> — articles gratuits à 0€\n"
            "2️⃣ <b>🎁 Cadeaux TikTok Pro (<code>pro.tiktok.com</code>)</b> — Cartes cadeaux, Echo Dot, AirPods, cosmétiques Medicube\n"
            "3️⃣ <b>🎡 Lucky Spinner / Roue</b> — tours bonus par invitation\n"
            "4️⃣ <b>🌳 Arbre à points (Tree Points)</b> — gouttes et points quotidiens\n"
            "5️⃣ <b>🎟️ Purple Ticket</b> — coupons et crédits TikTok Shop\n\n"
            "📲 <i>Astuce : TikTok sur mobile → Partager / Inviter → Copier le lien → coller ici !</i>"
        ),
        "es": (
            "🎮 <b>TODOS LOS JUEGOS DE TIKTOK COMPATIBLES</b>\n"
            "──────────────────\n"
            "Pega cualquiera de estos enlaces oficiales de recompensa de TikTok:\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free</b> — artículos a $0\n"
            "2️⃣ <b>🎁 Regalos TikTok Pro (<code>pro.tiktok.com</code>)</b> — Gift Cards, Echo Dot, AirPods, Medicube y cosméticos\n"
            "3️⃣ <b>🎡 Ruleta / Lucky Spinner</b> — giros extra por invitación\n"
            "4️⃣ <b>🌳 Árbol de Puntos (Tree Points)</b> — agua y puntos diarios\n"
            "5️⃣ <b>🎟️ Purple Ticket</b> — créditos y cupones de TikTok Shop\n\n"
            "📲 <i>Tip: Abre TikTok en tu teléfono → Compartir / Invitar → Copiar enlace → pégalo aquí.</i>"
        ),
        "zh": (
            "🎮 <b>本机器人支持的所有 TikTok 奖励小游戏</b>\n"
            "──────────────────\n"
            "以下任意官方 TikTok 助力/邀请链接都可直接粘贴进来：\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free 免费砍价</b>\n"
            "2️⃣ <b>🎁 TikTok Pro 实物好礼（<code>pro.tiktok.com</code>）</b> — 礼品卡、Echo Dot、AirPods、Medicube 美妆\n"
            "3️⃣ <b>🎡 Lucky Spinner 幸运转盘抽奖</b>\n"
            "4️⃣ <b>🌳 Tree Points 果树浇水领积分</b>\n"
            "5️⃣ <b>🎟️ Purple Ticket 紫色门票 / 购物券</b>\n\n"
            "📲 <i>操作方法：手机打开 TikTok 活动页 → 点分享/邀请好友 → 复制链接 → 直接粘贴到这里！</i>"
        ),
        "pt": (
            "🎮 <b>TODOS OS JOGOS TIKTOK SUPORTADOS AQUI</b>\n"
            "──────────────────\n"
            "Cole qualquer um destes links oficiais de convite do TikTok:\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free</b> — itens a $0\n"
            "2️⃣ <b>🎁 Prêmios TikTok Pro (<code>pro.tiktok.com</code>)</b> — Gift Cards, Echo Dot, AirPods, Medicube &amp; beleza\n"
            "3️⃣ <b>🎡 Roleta / Lucky Spinner</b> — giros extras por convite\n"
            "4️⃣ <b>🌳 Árvore de Pontos</b> — pontos e água diários\n"
            "5️⃣ <b>🎟️ Purple Ticket</b> — créditos e cupons TikTok Shop\n\n"
            "📲 <i>Dica: Abra o TikTok no celular → Convidar / Compartilhar → Copiar link → cole aqui!</i>"
        ),
        "ru": (
            "🎮 <b>ВСЕ ИГРЫ НАГРАД TIKTOK В ОДНОМ БОТЕ</b>\n"
            "──────────────────\n"
            "Сюда можно вставлять любую официальную реферальную ссылку TikTok:\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free</b> — товары за $0\n"
            "2️⃣ <b>🎁 Подарки TikTok Pro (<code>pro.tiktok.com</code>)</b> — карты, Echo Dot, AirPods, косметика Medicube\n"
            "3️⃣ <b>🎡 Колесо удачи / Spinner</b> — дополнительные вращения\n"
            "4️⃣ <b>🌳 Денежное / Фруктовое дерево</b> — баллы и вода\n"
            "5️⃣ <b>🎟️ Purple Ticket</b> — купоны и баланс TikTok Shop\n\n"
            "📲 <i>Совет: откройте TikTok на телефоне → Поделиться → Копировать ссылку → вставьте сюда!</i>"
        ),
        "tr": (
            "🎮 <b>BURADA DESTEKLENEN TÜM TIKTOK ÖDÜL OYUNLARI</b>\n"
            "──────────────────\n"
            "Aşağıdaki tüm resmi TikTok davet linklerini buraya yapıştırabilirsiniz:\n\n"
            "1️⃣ <b>⚔️ Slash &amp; Free</b> — $0 indirim kartı\n"
            "2️⃣ <b>🎁 TikTok Pro Hediyeleri (<code>pro.tiktok.com</code>)</b> — Hediye Kartı, Echo Dot, AirPods, Medicube kozmetik\n"
            "3️⃣ <b>🎡 Şans Çarkı / Spinner</b> — ekstra çevirme linki\n"
            "4️⃣ <b>🌳 Puan Ağacı / Sulama</b> — günlük puan toplama\n"
            "5️⃣ <b>🎟️ Purple Ticket</b> — TikTok Shop kupon ve kredileri\n\n"
            "📲 <i>İpucu: Telefonda TikTok'u aç → Davet Et / Paylaş → Linki Kopyala → buraya yapıştır!</i>"
        ),
    },
    "btn_news_feed": {
        "en": "📰 News & Pro Updates",
        "ar": "📰 الأخبار وتحديثات برو",
        "fr": "📰 Actus & Jeux Pro",
        "es": "📰 Noticias y Juegos Pro",
        "zh": "📰 最新资讯与攻略",
        "pt": "📰 Notícias e Jogos Pro",
        "ru": "📰 Новости и TikTok Pro",
        "tr": "📰 Haberler ve Pro İpuçları",
    },
    "game_tag_slash": {
        "en": "\n🎮 Game: <b>⚔️ Slash &amp; Free ($0)</b>",
        "ar": "\n🎮 اللعبة: <b>⚔️ سلاش $0</b>",
        "fr": "\n🎮 Jeu : <b>⚔️ Slash &amp; Free</b>",
        "es": "\n🎮 Juego: <b>⚔️ Slash &amp; Free</b>",
        "zh": "\n🎮 活动：<b>⚔️ 免费砍价 $0</b>",
        "pt": "\n🎮 Jogo: <b>⚔️ Slash &amp; Free</b>",
        "ru": "\n🎮 Игра: <b>⚔️ Slash &amp; Free</b>",
        "tr": "\n🎮 Oyun: <b>⚔️ Slash &amp; Free</b>",
    },
    "game_tag_pro_gifts": {
        "en": "\n🎮 Game: <b>🎁 TikTok Pro Gifts</b>",
        "ar": "\n🎮 اللعبة: <b>🎁 هدايا تيك توك برو</b>",
        "fr": "\n🎮 Jeu : <b>🎁 Cadeaux TikTok Pro</b>",
        "es": "\n🎮 Juego: <b>🎁 Regalos TikTok Pro</b>",
        "zh": "\n🎮 活动：<b>🎁 TikTok Pro 实物好礼</b>",
        "pt": "\n🎮 Jogo: <b>🎁 Prêmios TikTok Pro</b>",
        "ru": "\n🎮 Игра: <b>🎁 Подарки TikTok Pro</b>",
        "tr": "\n🎮 Oyun: <b>🎁 TikTok Pro Hediyeleri</b>",
    },
    "game_tag_spinner": {
        "en": "\n🎮 Game: <b>🎡 Lucky Spinner</b>",
        "ar": "\n🎮 اللعبة: <b>🎡 عجلة الحظ</b>",
        "fr": "\n🎮 Jeu : <b>🎡 Lucky Spinner</b>",
        "es": "\n🎮 Juego: <b>🎡 Ruleta Spinner</b>",
        "zh": "\n🎮 活动：<b>🎡 幸运转盘</b>",
        "pt": "\n🎮 Jogo: <b>🎡 Roleta Spinner</b>",
        "ru": "\n🎮 Игра: <b>🎡 Колесо удачи</b>",
        "tr": "\n🎮 Oyun: <b>🎡 Şans Çarkı</b>",
    },
    "game_tag_tree": {
        "en": "\n🎮 Game: <b>🌳 Tree Points</b>",
        "ar": "\n🎮 اللعبة: <b>🌳 شجرة النقاط</b>",
        "fr": "\n🎮 Jeu : <b>🌳 Arbre à points</b>",
        "es": "\n🎮 Juego: <b>🌳 Árbol de Puntos</b>",
        "zh": "\n🎮 活动：<b>🌳 果树积分</b>",
        "pt": "\n🎮 Jogo: <b>🌳 Árvore de Pontos</b>",
        "ru": "\n🎮 Игра: <b>🌳 Дерево баллов</b>",
        "tr": "\n🎮 Oyun: <b>🌳 Puan Ağacı</b>",
    },
    "game_tag_ticket": {
        "en": "\n🎮 Game: <b>🎟️ Purple Ticket</b>",
        "ar": "\n🎮 اللعبة: <b>🎟️ البطاقة البنفسجية</b>",
        "fr": "\n🎮 Jeu : <b>🎟️ Purple Ticket</b>",
        "es": "\n🎮 Juego: <b>🎟️ Purple Ticket</b>",
        "zh": "\n🎮 活动：<b>🎟️ 紫色门票</b>",
        "pt": "\n🎮 Jogo: <b>🎟️ Purple Ticket</b>",
        "ru": "\n🎮 Игра: <b>🎟️ Purple Ticket</b>",
        "tr": "\n🎮 Oyun: <b>🎟️ Purple Ticket</b>",
    },
    "high_value_tip": {
        "en": "\n💡 <i>Pro Tip: Carts under $50–$100 finish way faster than $150+ boards!</i>",
        "ar": "\n💡 <i>نصيحة ذكية: البطاقات أقل من $50–$100 تكتمل أسرع بكثير من البطاقات الكبيرة!</i>",
        "fr": "\n💡 <i>Astuce : les paniers sous 50–100 $ se terminent bien plus vite !</i>",
        "es": "\n💡 <i>Consejo: ¡los carritos menores de $50–$100 se completan mucho más rápido!</i>",
        "zh": "\n💡 <i>小贴士：总价低于 $50–$100 的商品比高价商品更容易快速砍成！</i>",
        "pt": "\n💡 <i>Dica: carrinhos abaixo de $50–$100 completam muito mais rápido!</i>",
        "ru": "\n💡 <i>Совет: корзины до $50–$100 закрываются намного быстрее, чем $150+!</i>",
        "tr": "\n💡 <i>İpucu: $50–$100 altındaki sepetler çok daha hızlı tamamlanır!</i>",
    },
    "news_cap_news_pro": {
        "en": (
            "📰 <b>COMMUNITY NEWS • TIKTOK PRO GIFTS LIVE!</b>\n"
            "You can now paste <b><code>pro.tiktok.com</code></b> gift links right alongside Slash, Spinner, Tree &amp; Purple Ticket.\n\n"
            "🎁 Gift Cards, Echo Dot, AirPods &amp; Medicube — 👥 <b>{users}</b> active members help push links 24/7! 👇"
        ),
        "ar": (
            "📰 <b>خبر عاجل • دعم هدايا تيك توك برو الآن!</b>\n"
            "يمكنك الآن إرسال روابط <b><code>pro.tiktok.com</code></b> بجانب روابط السلاش والعجلة والشجرة.\n\n"
            "🎁 بطاقات هدايا، Echo Dot، سماعات AirPods، ومستحضرات Medicube — 👥 <b>{users}</b> عضو نشط يساعدون الآن! 👇"
        ),
        "fr": (
            "📰 <b>ACTU COMMUNAUTÉ • CADEAUX TIKTOK PRO EN LIGNE !</b>\n"
            "Collez vos liens <b><code>pro.tiktok.com</code></b> avec vos liens Slash, Spinner et Arbre.\n\n"
            "🎁 Cartes cadeaux, Echo Dot, AirPods &amp; Medicube — 👥 <b>{users}</b> membres actifs 24/7 ! 👇"
        ),
        "es": (
            "📰 <b>NOTICIA • ¡REGALOS TIKTOK PRO YA ACTIVOS!</b>\n"
            "Ya puedes pegar enlaces de <b><code>pro.tiktok.com</code></b> junto a Slash, Spinner, Árbol y Purple Ticket.\n\n"
            "🎁 Gift Cards, Echo Dot, AirPods y Medicube — 👥 <b>{users}</b> miembros ayudan 24/7. 👇"
        ),
        "zh": (
            "📰 <b>社区快讯 • 现已全面支持 TikTok Pro 好礼链接！</b>\n"
            "现在可直接粘贴 <b><code>pro.tiktok.com</code></b>、砍价、转盘与果树链接！\n\n"
            "🎁 礼品卡、Echo Dot、AirPods 与 Medicube — 👥 <b>{users}</b> 位活跃成员全天互助！👇"
        ),
        "pt": (
            "📰 <b>NOVIDADE • PRÊMIOS TIKTOK PRO LIBERADOS!</b>\n"
            "Agora aceitamos links <b><code>pro.tiktok.com</code></b> junto com Slash, Roleta e Árvore.\n\n"
            "🎁 Gift Cards, Echo Dot, AirPods e Medicube — 👥 <b>{users}</b> membros online 24h! 👇"
        ),
        "ru": (
            "📰 <b>НОВОСТИ • ПОДАРКИ TIKTOK PRO УЖЕ РАБОТАЮТ!</b>\n"
            "Теперь принимаются ссылки <b><code>pro.tiktok.com</code></b> наряду со Slash, Колесом и Деревом.\n\n"
            "🎁 Карты, Echo Dot, AirPods и Medicube — 👥 <b>{users}</b> активных участников 24/7! 👇"
        ),
        "tr": (
            "📰 <b>TOPLULUK HABERİ • TIKTOK PRO HEDİYELERİ AKTİF!</b>\n"
            "Artık <b><code>pro.tiktok.com</code></b> linklerini Slash, Çark ve Ağaç ile birlikte paylaşabilirsiniz.\n\n"
            "🎁 Hediye Kartı, Echo Dot, AirPods &amp; Medicube — 👥 <b>{users}</b> aktif üye 7/24 sırada! 👇"
        ),
    },
    "news_cap_news_tips": {
        "en": (
            "📰 <b>EXPERT GUIDE • 3 SECRETS TO WIN FASTER</b>\n"
            "1️⃣ Pick a <b>&lt;$100</b> cart/reward — finishes way easier\n"
            "2️⃣ Always open on your <b>phone TikTok app</b> with VPN OFF\n"
            "3️⃣ Claim within <b>48h</b> once you hit $0!\n\n"
            "👥 <b>{users}</b> members · Tap <b>🔗 Paste My Game Link</b> or <b>🤝 Help</b> below! 👇"
        ),
        "ar": (
            "📰 <b>دليل الخبراء • 3 أسرار للفوز بشكل أسرع</b>\n"
            "1️⃣ اختر بطاقة أو هدية <b>أقل من $100</b> لأنها تكتمل أسرع\n"
            "2️⃣ افتح دائماً عبر <b>تطبيق تيك توك بالهاتف</b> وأغلق VPN\n"
            "3️⃣ استلم هديتك خلال <b>48 ساعة</b> فور اكتمال $0!\n\n"
            "👥 <b>{users}</b> عضو — اضغط <b>🔗 الصق رابطي</b> أو <b>🤝 ساعد الآن</b>! 👇"
        ),
        "fr": (
            "📰 <b>GUIDE EXPERT • 3 SECRETS POUR FINIR PLUS VITE</b>\n"
            "1️⃣ Choisissez un panier <b>&lt;100 $</b>\n"
            "2️⃣ Ouvrez dans l'<b>appli mobile TikTok</b> sans VPN\n"
            "3️⃣ Réclamez sous <b>48h</b> dès que c'est à 0€ !\n\n"
            "👥 <b>{users}</b> membres actifs — c'est parti ! 👇"
        ),
        "es": (
            "📰 <b>GUÍA EXPERTA • 3 CLAVES PARA GANAR MÁS RÁPIDO</b>\n"
            "1️⃣ Elige productos menores de <b>$100</b>\n"
            "2️⃣ Usa siempre la <b>app TikTok móvil</b> sin VPN\n"
            "3️⃣ Reclama dentro de <b>48h</b> al llegar a $0.\n\n"
            "👥 <b>{users}</b> miembros — ¡toca abajo para empezar! 👇"
        ),
        "zh": (
            "📰 <b>高手攻略 • 更快成功领奖的 3 个技巧</b>\n"
            "1️⃣ 选择 <b>$100 以内</b>的商品更容易集满\n"
            "2️⃣ 务必用<b>手机 TikTok App</b>打开并关闭 VPN\n"
            "3️⃣ 砍到 $0 后请在 <b>48 小时内</b>领取！\n\n"
            "👥 已有 <b>{users}</b> 位成员互助中 👇"
        ),
        "pt": (
            "📰 <b>GUIA RÁPIDO • 3 SEGREDOS PARA GANHAR MAIS RÁPIDO</b>\n"
            "1️⃣ Escolha itens abaixo de <b>$100</b>\n"
            "2️⃣ Use o <b>app TikTok no celular</b> sem VPN\n"
            "3️⃣ Resgate em até <b>48h</b> ao bater $0!\n\n"
            "👥 <b>{users}</b> membros ativos 👇"
        ),
        "ru": (
            "📰 <b>ГАЙД • 3 СЕКРЕТА БЫСТРОЙ ПОБЕДЫ</b>\n"
            "1️⃣ Выбирайте корзину до <b>$100</b>\n"
            "2️⃣ Открывайте в <b>приложении TikTok на телефоне</b> без VPN\n"
            "3️⃣ Забирайте приз в течение <b>48 часов</b> после $0!\n\n"
            "👥 <b>{users}</b> участников онлайн 👇"
        ),
        "tr": (
            "📰 <b>UZMAN REHBERİ • DAHA HIZLI KAZANMANIN 3 SIRRI</b>\n"
            "1️⃣ <b>$100 altı</b> ürünleri seçin — çok daha kolay biter\n"
            "2️⃣ VPN kapalı, <b>telefon TikTok uygulaması</b> ile açın\n"
            "3️⃣ $0 olunca <b>48 saat</b> içinde ödülünüzü alın!\n\n"
            "👥 <b>{users}</b> aktif üye 👇"
        ),
    },
    "news_cap_news_midnight": {
        "en": (
            "📰 <b>12:00 AM DAILY RESET ALERT!</b>\n"
            "Every midnight (EST), daily help limits refresh across <b>Slash, TikTok Pro, Spinner &amp; Tree</b>.\n\n"
            "⏰ Early clickers fill their queues first — tap <b>🤝 Help Someone</b> or update your link now! 👇"
        ),
        "ar": (
            "📰 <b>تنبيه التجديد اليومي الساعة 12:00 منتصف الليل!</b>\n"
            "كل منتصف ليل تتجدد فرص المساعدة في <b>سلاش وتيك توك برو والعجلة والشجرة</b>.\n\n"
            "⏰ المبادرون أوائل الناس وصولاً — اضغط <b>🤝 ساعد شخصاً</b> أو حدّث رابطك الآن! 👇"
        ),
        "fr": (
            "📰 <b>ALERTE RÉINITIALISATION À MINUIT !</b>\n"
            "Chaque nuit à 00h00 (EST), les limites quotidiennes repartent sur tous les jeux.\n\n"
            "⏰ Passez en premier — touchez <b>🤝 Aider</b> ou collez votre lien ! 👇"
        ),
        "es": (
            "📰 <b>¡ALERTA DE REINICIO DIARIO 12:00 AM!</b>\n"
            "Cada medianoche se renuevan los clics diarios en todos los juegos TikTok y TikTok Pro.\n\n"
            "⏰ Entra primero a la fila tocando abajo 👇"
        ),
        "zh": (
            "📰 <b>每日 12:00 零点重置提醒！</b>\n"
            "每天午夜后，砍价、TikTok Pro、转盘和果树的每日助力次数都会刷新。\n\n"
            "⏰ 抢先帮别人点一下，更快把你的链接推上热榜！👇"
        ),
        "pt": (
            "📰 <b>ALERTA DE VIRADA ÀS 00:00!</b>\n"
            "Toda meia-noite os limites diários zeram no Slash, TikTok Pro, Roleta e Árvore.\n\n"
            "⏰ Garanta sua vez na frente tocando abaixo 👇"
        ),
        "ru": (
            "📰 <b>СБРОС ЛИМИТОВ В 00:00 ПОЛНОЧЬ!</b>\n"
            "Каждую ночь счётчики помощи обновляются для всех игр TikTok и TikTok Pro.\n\n"
            "⏰ Успейте занять очередь первым — нажмите ниже 👇"
        ),
        "tr": (
            "📰 <b>HER GECE 00:00 GÜNLÜK SIFIRLAMA!</b>\n"
            "Her gece yarısı Slash, TikTok Pro, Çark ve Ağaç yardım limitleri yenilenir.\n\n"
            "⏰ İlk sırayı kapmak için aşağıdan hemen katılın 👇"
        ),
    },
    "news_cap_news_weekly": {
        "en": (
            "📰 <b>COMMUNITY SPOTLIGHT &amp; LIVE QUEUE REPORT</b>\n"
            "• 👥 <b>{users}</b> active members\n"
            "• 🤝 <b>{helps}</b> verified phone helps\n"
            "• 🏆 <b>{winners}</b> draw winners confirmed\n\n"
            "Help others honestly + invite 1 real friend to unlock bonus priority points! 👇"
        ),
        "ar": (
            "📰 <b>تقرير المجتمع المباشر • أبطال الأسبوع</b>\n"
            "• 👥 <b>{users}</b> عضو نشط\n"
            "• 🤝 <b>{helps}</b> مساعدة حقيقية موثقة\n"
            "• 🏆 <b>{winners}</b> فائز مؤكد\n\n"
            "ساعد الأعضاء بصدق وادعُ صديقاً حقيقياً لكسب نقاط أولوية إضافية! 👇"
        ),
        "fr": (
            "📰 <b>BULLETIN COMMUNAUTÉ EN DIRECT</b>\n"
            "• 👥 <b>{users}</b> membres actifs\n"
            "• 🤝 <b>{helps}</b> aides vérifiées\n"
            "• 🏆 <b>{winners}</b> gagnants confirmés\n\n"
            "Aidez honnêtement et invitez 1 ami pour gagner des points bonus ! 👇"
        ),
        "es": (
            "📰 <b>RESUMEN DE LA COMUNIDAD EN VIVO</b>\n"
            "• 👥 <b>{users}</b> miembros activos\n"
            "• 🤝 <b>{helps}</b> ayudas verificadas\n"
            "• 🏆 <b>{winners}</b> ganadores confirmados\n\n"
            "¡Ayuda hoy e invita 1 amigo real para sumar puntos extra! 👇"
        ),
        "zh": (
            "📰 <b>社区每周精选与实时播报</b>\n"
            "• 👥 <b>{users}</b> 位成员\n"
            "• 🤝 <b>{helps}</b> 次真实有效助力\n"
            "• 🏆 <b>{winners}</b> 位真实获奖者\n\n"
            "真实互助并邀请 1 位好友，即可获得优先加分！👇"
        ),
        "pt": (
            "📰 <b>BOLETIM AO VIVO DA COMUNIDADE</b>\n"
            "• 👥 <b>{users}</b> membros ativos\n"
            "• 🤝 <b>{helps}</b> ajudas reais\n"
            "• 🏆 <b>{winners}</b> ganhadores confirmados\n\n"
            "Ajude com honestidade e convide 1 amigo para ganhar pontos extras! 👇"
        ),
        "ru": (
            "📰 <b>ДАЙДЖЕСТ СООБЩЕСТВА 24/7</b>\n"
            "• 👥 <b>{users}</b> участников\n"
            "• 🤝 <b>{helps}</b> подтверждённых кликов\n"
            "• 🏆 <b>{winners}</b> победителей\n\n"
            "Помогайте честно и пригласите 1 друга за бонусные баллы! 👇"
        ),
        "tr": (
            "📰 <b>TOPLULUK BÜLTENİ &amp; CANLI DURUM</b>\n"
            "• 👥 <b>{users}</b> aktif üye\n"
            "• 🤝 <b>{helps}</b> doğrulanmış yardım\n"
            "• 🏆 <b>{winners}</b> onaylı kazanan\n\n"
            "Dürüstçe yardım edin ve bonus öncelik puanı için 1 arkadaş davet edin! 👇"
        ),
    },
    "btn_share_priority": {
        "en": "🚀 Share Bot (+Priority Pts)",
        "ar": "🚀 شارك البوت (+نقاط أولوية)",
        "fr": "🚀 Partager (+Points Priorité)",
        "es": "🚀 Compartir (+Puntos Prioridad)",
        "zh": "🚀 分享机器人（+优先积分）",
        "pt": "🚀 Compartilhar (+Pontos Prioridade)",
        "ru": "🚀 Поделиться (+Баллы приоритета)",
        "tr": "🚀 Botu Paylaş (+Öncelik Puanı)",
    },
    "nudge_replace_expired": {
        "en": (
            "⏰ <b>Your old link (<code>{code}</code>) expired or paused!</b>\n"
            "Don't sit outside the queue — generate a fresh TikTok / TikTok Pro link on your phone and tap <b>🔄 Replace Link</b> below!\n\n"
            "🚀 <i>Tip: Share your personal bot invite with friends to earn priority points so your new link fills faster!</i>"
        ),
        "ar": (
            "⏰ <b>انتهت صلاحية رابطك القديم (<code>{code}</code>) أو توقف مؤقتاً!</b>\n"
            "لا تبقَ خارج الطابور — أنشئ رابط تيك توك أو تيك توك برو جديد من هاتفك واضغط <b>🔄 استبدال الرابط</b> بالأسفل!\n\n"
            "🚀 <i>نصيحة: شارك رابط البوت الخاص بك مع أصدقائك لتكسب نقاط أولوية ويُملأ رابطك الجديد أسرع!</i>"
        ),
        "fr": (
            "⏰ <b>Votre ancien lien (<code>{code}</code>) a expiré ou est en pause !</b>\n"
            "Ne restez pas hors file — générez un nouveau lien TikTok / TikTok Pro sur votre téléphone et touchez <b>🔄 Remplacer</b> !\n\n"
            "🚀 <i>Astuce : partagez le bot avec vos amis pour gagner des points de priorité !</i>"
        ),
        "es": (
            "⏰ <b>¡Tu enlace anterior (<code>{code}</code>) expiró o se pausó!</b>\n"
            "No te quedes fuera — genera un nuevo enlace TikTok / TikTok Pro en tu móvil y toca <b>🔄 Reemplazar</b> abajo.\n\n"
            "🚀 <i>Tip: comparte el bot con amigos para ganar puntos de prioridad y llenar tu fila más rápido.</i>"
        ),
        "zh": (
            "⏰ <b>你的旧链接（<code>{code}</code>）已过期或暂停！</b>\n"
            "别错过本轮互助 — 在手机 TikTok 生成新链接后点击下方 <b>🔄 替换链接</b> 即可继续！\n\n"
            "🚀 <i>分享机器人给好友还可赚取优先积分，让你的新链接更快排到前面！</i>"
        ),
        "pt": (
            "⏰ <b>Seu link antigo (<code>{code}</code>) expirou ou pausou!</b>\n"
            "Não fique de fora — gere um link novo no TikTok / TikTok Pro do celular e toque em <b>🔄 Substituir</b> abaixo!\n\n"
            "🚀 <i>Dica: compartilhe o bot para ganhar pontos de prioridade e completar mais rápido!</i>"
        ),
        "ru": (
            "⏰ <b>Ваша старая ссылка (<code>{code}</code>) истекла или на паузе!</b>\n"
            "Создайте свежую ссылку TikTok / TikTok Pro на телефоне и нажмите <b>🔄 Заменить ссылку</b> ниже!\n\n"
            "🚀 <i>Совет: пригласите друзей по вашей ссылке, чтобы повысить приоритет в очереди!</i>"
        ),
        "tr": (
            "⏰ <b>Eski linkin (<code>{code}</code>) süresi doldu veya duraklatıldı!</b>\n"
            "Sıradan düşme — telefonundan yeni bir TikTok / TikTok Pro linki alıp aşağıdaki <b>🔄 Linki Yenile</b>'ye dokun!\n\n"
            "🚀 <i>İpucu: Arkadaşlarını davet ederek öncelik puanı kazan ve linkini daha hızlı doldur!</i>"
        ),
    },
    "nudge_motivate_active": {
        "en": (
            "🔥 <b>KEEP GOING — YOUR LINK IS AT {filled}/{needed}!</b>\n"
            "Members who help others today AND invite 1–2 real friends earn <b>bonus priority points</b> so their link rises to the top faster.\n\n"
            "Tap <b>🤝 Help Someone</b> or <b>🚀 Share Bot</b> right now!"
        ),
        "ar": (
            "🔥 <b>واصل التقدم — رابطك الآن عند {filled}/{needed}!</b>\n"
            "الأعضاء الذين يساعدون اليوم ويشاركون البوت مع 1–2 من أصدقائهم يحصلون على <b>نقاط أولوية إضافية</b> ليتقدم رابطهم للأعلى أسرع.\n\n"
            "اضغط <b>🤝 ساعد شخصاً</b> أو <b>🚀 شارك البوت</b> الآن!"
        ),
        "fr": (
            "🔥 <b>CONTINUEZ — VOTRE LIEN EST À {filled}/{needed} !</b>\n"
            "Aidez un membre aujourd'hui et invitez 1–2 amis pour gagner des <b>points de priorité</b> et monter plus vite.\n\n"
            "Touchez <b>🤝 Aider</b> ou <b>🚀 Partager</b> maintenant !"
        ),
        "es": (
            "🔥 <b>¡SIGUE ASÍ — TU ENLACE VA EN {filled}/{needed}!</b>\n"
            "Quienes ayudan hoy e invitan 1–2 amigos reales ganan <b>puntos de prioridad</b> para subir más rápido en la fila.\n\n"
            "¡Toca <b>🤝 Ayudar</b> o <b>🚀 Compartir</b> ahora!"
        ),
        "zh": (
            "🔥 <b>继续加油 — 你的链接已达到 {filled}/{needed}！</b>\n"
            "今天继续帮别人助力并邀请 1–2 位好友，即可获得<b>优先积分</b>，让你的链接更快集满！\n\n"
            "立即点击 <b>🤝 帮别人助力</b> 或 <b>🚀 分享机器人</b>！"
        ),
        "pt": (
            "🔥 <b>CONTINUE FIRME — SEU LINK ESTÁ EM {filled}/{needed}!</b>\n"
            "Ajude hoje e convide 1–2 amigos reais para ganhar <b>pontos de prioridade</b> e subir na fila!\n\n"
            "Toque em <b>🤝 Ajudar</b> ou <b>🚀 Compartilhar</b> agora!"
        ),
        "ru": (
            "🔥 <b>НЕ ОСТАНАВЛИВАЙТЕСЬ — У ВАС {filled}/{needed}!</b>\n"
            "Помогайте участникам сегодня и пригласите 1–2 друзей за <b>баллы приоритета</b>, чтобы быстрее закрыть цель!\n\n"
            "Нажмите <b>🤝 Помочь</b> или <b>🚀 Поделиться</b>!"
        ),
        "tr": (
            "🔥 <b>DEVAM ET — LİNKİN ŞU AN {filled}/{needed}!</b>\n"
            "Bugün yardım eden ve 1–2 arkadaş davet eden üyeler <b>öncelik puanı</b> kazanıp sırada daha hızlı yükselir.\n\n"
            "Hemen <b>🤝 Yardım Et</b> veya <b>🚀 Botu Paylaş</b>'a dokun!"
        ),
    },
    "win_owner_dm": {
        "en": (
            "🏆 <b>CONGRATULATIONS — YOU WON &amp; YOU ARE ALL SET!</b> ✅\n\n"
            "Your link (<code>{code}</code>) passed verification with real slashes and won today's draw.\n\n"
            "Please confirm in TikTok that everything succeeded (and optionally share your reward screenshot for <b>+50 bonus pts</b>):"
        ),
        "ar": (
            "🏆 <b>ألف مبروك — لقد فزت واكتملت مهمتك بنجاح!</b> ✅\n\n"
            "اجتاز رابطك (<code>{code}</code>) التحقق بضغطات حقيقية وفاز في السحب اليومي.\n\n"
            "يرجى التأكد داخل تيك توك من إتمام الفوز (ويمكنك مشاركة لقطة الشاشة لكسب <b>+50 نقطة مكافأة</b>):"
        ),
        "fr": (
            "🏆 <b>FÉLICITATIONS — VOUS AVEZ GAGNÉ !</b> ✅\n\n"
            "Votre lien (<code>{code}</code>) a passé la vérification avec de vrais clics et remporté le tirage du jour.\n\n"
            "Confirmez dans TikTok et partagez une capture d'écran pour <b>+50 pts bonus</b> :"
        ),
        "es": (
            "🏆 <b>¡FELICIDADES — GANASTE Y ESTÁS LISTO!</b> ✅\n\n"
            "Tu enlace (<code>{code}</code>) superó la verificación con clics reales y ganó el sorteo de hoy.\n\n"
            "Confirma en TikTok y sube tu captura si deseas ganar <b>+50 pts extra</b>:"
        ),
        "zh": (
            "🏆 <b>恭喜你 — 今日抽奖获胜！</b> ✅\n\n"
            "你的链接（<code>{code}</code>）已通过真实点击验证并赢得今日大奖。\n\n"
            "请在 TikTok 中确认成功，并可上传获奖截图领取 <b>+50 额外积分</b>："
        ),
        "pt": (
            "🏆 <b>PARABÉNS — VOCÊ GANHOU E ESTÁ TUDO PRONTO!</b> ✅\n\n"
            "Seu link (<code>{code}</code>) foi verificado com cliques reais e venceu o sorteio de hoje.\n\n"
            "Confirme no TikTok e envie o print da vitória para ganhar <b>+50 pts bônus</b>:"
        ),
        "ru": (
            "🏆 <b>ПОЗДРАВЛЯЕМ — ВЫ ПОБЕДИЛИ В РОЗЫГРЫШЕ!</b> ✅\n\n"
            "Ваша ссылка (<code>{code}</code>) прошла проверку реальными кликами и выиграла сегодня.\n\n"
            "Подтвердите успех в TikTok и при желании отправьте скриншот за <b>+50 бонусных баллов</b>:"
        ),
        "tr": (
            "🏆 <b>TEBRİKLER — ÇEKİLİŞİ KAZANDINIZ!</b> ✅\n\n"
            "Linkiniz (<code>{code}</code>) gerçek tıklamalarla doğrulandı ve bugünkü çekilişi kazandı.\n\n"
            "TikTok'ta onaylayın ve isterseniz <b>+50 bonus puan</b> için ekran görüntüsü paylaşın:"
        ),
    },
    "win_supporter_dm": {
        "en": "🌟 <b>HARD-WORKER BONUS: +25 PTS!</b>\n\nA link you slashed (<code>{code}</code>) just WON today's draw! Keep helping to boost your priority &amp; leaderboard rank.",
        "ar": "🌟 <b>مكافأة المجتهد: +25 نقطة!</b>\n\nالرابط الذي ساعدته (<code>{code}</code>) فاز الآن في السحب! واصل المساعدة لترتفع نقاطك وأولويتك.",
        "fr": "🌟 <b>BONUS TRAVAILLEUR : +25 PTS !</b>\n\nUn lien que vous avez aidé (<code>{code}</code>) vient de GAGNER le tirage ! Continuez pour monter en priorité.",
        "es": "🌟 <b>BONO DE ESFUERZO: +25 PTS!</b>\n\n¡Un enlace que ayudaste (<code>{code}</code>) acaba de GANAR el sorteo! Sigue ayudando para subir tu prioridad.",
        "zh": "🌟 <b>勤劳助力奖励：+25 积分！</b>\n\n你助力的链接（<code>{code}</code>）刚刚在今日抽奖获胜！继续互助可继续提升排名与优先积分。",
        "pt": "🌟 <b>BÔNUS DE DEDICAÇÃO: +25 PTS!</b>\n\nUm link que você ajudou (<code>{code}</code>) acabou de VENCER o sorteio! Continue ajudando para subir de nível.",
        "ru": "🌟 <b>БОНУС АКТИВНОМУ УЧАСТНИКУ: +25 БАЛЛОВ!</b>\n\nСсылка, которой вы помогли (<code>{code}</code>), только что ПОБЕДИЛА! Продолжайте, чтобы расти в рейтинге.",
        "tr": (
            "🌟 <b>EMEK BONUSU: +25 PUAN!</b>\n\n"
            "Yardım ettiğiniz link (<code>{code}</code>) bugünkü çekilişi KAZANDI! Sıralama ve öncelik için yardıma devam edin."
        ),
    },
    "err_bad_link": {
        "en": (
            "⚠️ <b>That doesn't look like a valid TikTok reward link.</b>\n\n"
            "1️⃣ Open <b>TikTok / TikTok Pro</b> on your phone\n"
            "2️⃣ Tap <b>Share / Invite</b> inside the game → <b>Copy Link</b>\n"
            "3️⃣ Paste it right here (e.g. <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "ar": (
            "⚠️ <b>هذا لا يبدو كرابط دعوة تيك توك صحيح.</b>\n\n"
            "1️⃣ افتح <b>تيك توك / TikTok Pro</b> من هاتفك\n"
            "2️⃣ اضغط <b>مشاركة / دعوة</b> داخل اللعبة ← <b>نسخ الرابط</b>\n"
            "3️⃣ الصقه هنا مباشرة (مثال: <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "fr": (
            "⚠️ <b>Ce texte ne ressemble pas à un lien d'invitation TikTok valide.</b>\n\n"
            "1️⃣ Ouvrez <b>TikTok / TikTok Pro</b> sur votre téléphone\n"
            "2️⃣ Touchez <b>Partager / Inviter</b> → <b>Copier le lien</b>\n"
            "3️⃣ Collez-le ici (ex : <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "es": (
            "⚠️ <b>Eso no parece un enlace de invitación de TikTok válido.</b>\n\n"
            "1️⃣ Abre <b>TikTok / TikTok Pro</b> en tu teléfono\n"
            "2️⃣ Toca <b>Compartir / Invitar</b> → <b>Copiar enlace</b>\n"
            "3️⃣ Pégalo aquí (ej: <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "zh": (
            "⚠️ <b>这看起来不是有效的 TikTok 活动邀请链接。</b>\n\n"
            "1️⃣ 在手机打开 <b>TikTok / TikTok Pro</b>\n"
            "2️⃣ 点活动内的 <b>分享 / 邀请</b> → <b>复制链接</b>\n"
            "3️⃣ 直接粘贴到这里（例如 <code>https://www.tiktok.com/d/1/...</code>）"
        ),
        "pt": (
            "⚠️ <b>Isso não parece um link de convite válido do TikTok.</b>\n\n"
            "1️⃣ Abra o <b>TikTok / TikTok Pro</b> no celular\n"
            "2️⃣ Toque em <b>Compartilhar / Convidar</b> → <b>Copiar link</b>\n"
            "3️⃣ Cole aqui (ex: <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "ru": (
            "⚠️ <b>Это не похоже на пригласительную ссылку TikTok.</b>\n\n"
            "1️⃣ Откройте <b>TikTok / TikTok Pro</b> на телефоне\n"
            "2️⃣ Нажмите <b>Поделиться / Пригласить</b> → <b>Копировать</b>\n"
            "3️⃣ Вставьте ссылку сюда (напр. <code>https://www.tiktok.com/d/1/...</code>)"
        ),
        "tr": (
            "⚠️ <b>Bu geçerli bir TikTok davet linkine benzemiyor.</b>\n\n"
            "1️⃣ Telefonda <b>TikTok / TikTok Pro</b>'yu aç\n"
            "2️⃣ Oyundan <b>Paylaş / Davet Et</b> → <b>Bağlantıyı Kopyala</b>\n"
            "3️⃣ Buraya yapıştır (örn. <code>https://www.tiktok.com/d/1/...</code>)"
        ),
    },
    "coach_pending": {
        "en": "👋 <b>Need help? You have 1 quick task waiting!</b>\n\n1️⃣ Tap <b>🤝 Open Task</b> below\n2️⃣ Tap <b>Open in TikTok</b> on your phone\n3️⃣ Tap <b>✅ I Helped</b> back here when done!",
        "ar": "👋 <b>تحتاج مساعدة؟ لديك مهمة واحدة سريعة بانتظارك!</b>\n\n1️⃣ اضغط <b>🤝 ساعد شخصاً</b> بالأسفل\n2️⃣ افتح الرابط داخل تيك توك على هاتفك\n3️⃣ ارجع واضغط <b>✅ ساعدت</b> عند الانتهاء!",
        "fr": "👋 <b>Besoin d'aide ? Une tâche rapide vous attend !</b>\n\n1️⃣ Touchez <b>🤝 Aider un membre</b>\n2️⃣ Ouvrez dans TikTok sur votre téléphone\n3️⃣ Revenez et touchez <b>✅ J'ai aidé</b> !",
        "es": "👋 <b>¿Necesitas ayuda? ¡Tienes 1 tarea rápida pendiente!</b>\n\n1️⃣ Toca <b>🤝 Ayudar a alguien</b>\n2️⃣ Ábrelo en TikTok en tu móvil\n3️⃣ Vuelve y pulsa <b>✅ Ya ayudé</b>.",
        "zh": "👋 <b>不知道怎么操作？你当前有 1 个待完成任务！</b>\n\n1️⃣ 点击下方 <b>🤝 帮别人助力</b>\n2️⃣ 在手机 TikTok App 中点助力\n3️⃣ 回来点击 <b>✅ 我已助力</b>！",
        "pt": "👋 <b>Precisa de ajuda? Você tem 1 tarefa rápida esperando!</b>\n\n1️⃣ Toque em <b>🤝 Ajudar alguém</b>\n2️⃣ Abra no TikTok do celular\n3️⃣ Volte e toque em <b>✅ Já ajudei</b>!",
        "ru": "👋 <b>Нужна подсказка? Вас ждёт 1 быстрое задание!</b>\n\n1️⃣ Нажмите <b>🤝 Помочь</b> ниже\n2️⃣ Откройте в TikTok на телефоне\n3️⃣ Вернитесь и нажмите <b>✅ Я помог</b>!",
        "tr": "👋 <b>Yardım mı lazım? Seni bekleyen 1 hızlı görev var!</b>\n\n1️⃣ Aşağıdan <b>🤝 Yardım Et</b>'e dokun\n2️⃣ Telefonda TikTok'u aç\n3️⃣ Dönüp <b>✅ Yardım Ettim</b>'e bas!",
    },
    "coach_need_link": {
        "en": "👋 <b>Not sure what to do? It takes 10 seconds:</b>\n\n1️⃣ Open <b>TikTok / TikTok Pro</b> on your phone\n2️⃣ Tap <b>Share / Invite → Copy Link</b>\n3️⃣ <b>Paste your link right here</b> — no button needed!\n\nOr tap <b>🔗 Send My Link</b> below 👇",
        "ar": "👋 <b>لا تعرف ماذا تفعل؟ الأمر يستغرق 10 ثوانٍ فقط:</b>\n\n1️⃣ افتح <b>تيك توك / TikTok Pro</b> على هاتفك\n2️⃣ اضغط <b>مشاركة / دعوة ← نسخ الرابط</b>\n3️⃣ <b>الصق رابطك هنا مباشرة</b> في الدردشة!\n\nأو اضغط <b>🔗 أرسل رابطي</b> بالأسفل 👇",
        "fr": "👋 <b>Vous ne savez pas quoi faire ? C'est prêt en 10s :</b>\n\n1️⃣ Ouvrez <b>TikTok / TikTok Pro</b> sur votre mobile\n2️⃣ Touchez <b>Partager / Inviter → Copier le lien</b>\n3️⃣ <b>Collez votre lien ici</b> — aucun bouton requis !\n\nOu touchez <b>🔗 Envoyer mon lien</b> 👇",
        "es": "👋 <b>¿No sabes qué hacer? Solo toma 10 segundos:</b>\n\n1️⃣ Abre <b>TikTok / TikTok Pro</b> en tu móvil\n2️⃣ Toca <b>Compartir / Invitar → Copiar enlace</b>\n3️⃣ <b>Pega tu enlace aquí mismo</b> sin tocar botones.\n\n¡O toca <b>🔗 Enviar mi enlace</b> abajo! 👇",
        "zh": "👋 <b>不确定怎么开始？只需 10 秒：</b>\n\n1️⃣ 手机打开 <b>TikTok / TikTok Pro</b>\n2️⃣ 点 <b>分享 / 邀请 → 复制链接</b>\n3️⃣ <b>直接把链接粘贴到这里发送即可！</b>\n\n或点击下方 <b>🔗 发送我的链接</b> 👇",
        "pt": "👋 <b>Não sabe por onde começar? Leva 10 segundos:</b>\n\n1️⃣ Abra o <b>TikTok / TikTok Pro</b> no celular\n2️⃣ Toque em <b>Compartilhar / Convidar → Copiar link</b>\n3️⃣ <b>Cole seu link aqui mesmo</b> no chat!\n\nOu toque em <b>🔗 Enviar meu link</b> 👇",
        "ru": "👋 <b>Не знаете, с чего начать? Это займёт 10 секунд:</b>\n\n1️⃣ Откройте <b>TikTok / TikTok Pro</b> на телефоне\n2️⃣ Нажмите <b>Поделиться → Копировать ссылку</b>\n3️⃣ <b>Вставьте ссылку прямо сюда</b> в чат!\n\nИли нажмите <b>🔗 Отправить ссылку</b> ниже 👇",
        "tr": "👋 <b>Ne yapacağını bilmiyor musun? Sadece 10 saniye sürer:</b>\n\n1️⃣ Telefonunda <b>TikTok / TikTok Pro</b>'yu aç\n2️⃣ <b>Paylaş / Davet Et → Bağlantıyı Kopyala</b>\n3️⃣ <b>Linkini doğrudan buraya yapıştır!</b>\n\nVeya aşağıdan <b>🔗 Linkimi Gönder</b>'e dokun 👇",
    },
    "coach_idle_active": {
        "en": "👍 <b>Your link is live ({filled}/{needed})!</b>\nNow tap <b>🤝 Help Someone</b> below to help 1 member — or <b>🚀 Share Bot</b> to boost your queue priority!",
        "ar": "👍 <b>رابطك نشط الآن ({filled}/{needed})!</b>\nاضغط <b>🤝 ساعد شخصاً</b> بالأسفل لمساعدة عضو — أو <b>🚀 شارك البوت</b> لرفع أولويتك في الدور!",
        "fr": "👍 <b>Votre lien est actif ({filled}/{needed}) !</b>\nTouchez <b>🤝 Aider un membre</b> ci-dessous ou <b>🚀 Partager</b> pour monter en priorité !",
        "es": "👍 <b>¡Tu enlace está activo ({filled}/{needed})!</b>\nToca <b>🤝 Ayudar a alguien</b> abajo o <b>🚀 Compartir</b> para subir en la fila.",
        "zh": "👍 <b>你的链接正在队列中（{filled}/{needed}）！</b>\n点击下方 <b>🤝 帮别人助力</b> 或 <b>🚀 分享机器人</b> 加速集满！",
        "pt": "👍 <b>Seu link está ativo ({filled}/{needed})!</b>\nToque em <b>🤝 Ajudar alguém</b> ou <b>🚀 Compartilhar</b> para acelerar sua fila!",
        "ru": "👍 <b>Ваша ссылка активна ({filled}/{needed})!</b>\nНажмите <b>🤝 Помочь</b> или <b>🚀 Поделиться</b>, чтобы ускорить очередь!",
        "tr": "👍 <b>Linkin şu an aktif ({filled}/{needed})!</b>\nSıranı hızlandırmak için <b>🤝 Yardım Et</b> veya <b>🚀 Botu Paylaş</b>'a dokun!",
    },
    "btn_ready_scripts": {
        "en": "📋 3 Ready Posts (FB / WhatsApp / TikTok)",
        "ar": "📋 3 منشورات جاهزة (فيسبوك / واتساب / تيك توك)",
        "fr": "📋 3 Messages prêts (FB / WhatsApp / TikTok)",
        "es": "📋 3 Textos listos (FB / WhatsApp / TikTok)",
        "zh": "📋 3 条现成推广文案（FB / WhatsApp / TikTok）",
        "pt": "📋 3 Textos prontos (FB / WhatsApp / TikTok)",
        "ru": "📋 3 Готовых поста (FB / WhatsApp / TikTok)",
        "tr": "📋 3 Hazır Paylaşım (FB / WhatsApp / TikTok)",
    },
    "share_scripts_pack": {
        "en": (
            "📋 <b>TAP ANY TEXT BELOW TO COPY &amp; POST (+30 PTS PER FRIEND!)</b>\n\n"
            "<b>1️⃣ Facebook / WhatsApp Group Post:</b>\n"
            "<code>Anyone playing TikTok Slash &amp; Free or TikTok Pro Gifts? Found an active 24/7 Telegram queue where real members help each other's links daily to reach $0 faster: {url}</code>\n\n"
            "<b>2️⃣ Short TikTok Comment (under Slash/Pro videos):</b>\n"
            "<code>Active Slash 4 Slash + Pro Gifts swap queue here 👉 {url}</code>\n\n"
            "<b>3️⃣ Quick Friend DM:</b>\n"
            "<code>Hey! Drop your TikTok Slash/Pro link in this bot so we can both get clicks faster: {url}</code>"
        ),
        "ar": (
            "📋 <b>اضغط على أي نص بالأسفل للنسخ والنشر (+30 نقطة لكل صديق!)</b>\n\n"
            "<b>1️⃣ منشور لمجموعات فيسبوك وواتساب:</b>\n"
            "<code>شباب اللي يلعب تحدي تيك توك سلاش أو هدايا TikTok Pro هذا بوت تيليجرام شغال 24 ساعة الكل يتبادل فيه الضغطات الحقيقية يومياً عشان نخلص أسرع: {url}</code>\n\n"
            "<b>2️⃣ تعليق قصير لفيديوهات تيك توك:</b>\n"
            "<code>تبادل ضغطات تيك توك سلاش وبرو حقيقي 24 ساعة هنا 👇 {url}</code>\n\n"
            "<b>3️⃣ رسالة سريعة لصديق:</b>\n"
            "<code>هلا! حط رابط تيك توك سلاش حقك في هذا البوت عشان نجمع الضغطات أسرع: {url}</code>"
        ),
        "fr": (
            "📋 <b>COPIEZ ET PUBLIEZ (+30 PTS PAR AMI ACTIF !)</b>\n\n"
            "<b>1️⃣ Groupe Facebook / WhatsApp :</b>\n"
            "<code>Qui joue à TikTok Slash &amp; Free ou TikTok Pro ? Voici une file Telegram active 24/7 pour échanger de vrais clics et finir plus vite : {url}</code>\n\n"
            "<b>2️⃣ Commentaire TikTok court :</b>\n"
            "<code>Échange de clics Slash &amp; Pro 24/7 ici 👉 {url}</code>\n\n"
            "<b>3️⃣ Message privé à un ami :</b>\n"
            "<code>Salut ! Mets ton lien TikTok dans ce bot, on s'entraide plus vite : {url}</code>"
        ),
        "es": (
            "📋 <b>TOCA PARA COPIAR Y PUBLICAR (+30 PTS POR AMIGO!)</b>\n\n"
            "<b>1️⃣ Grupo Facebook / WhatsApp:</b>\n"
            "<code>¿Alguien jugando TikTok Slash &amp; Free o TikTok Pro? Aquí hay una fila en Telegram 24/7 donde nos ayudamos con clics reales todos los días: {url}</code>\n\n"
            "<b>2️⃣ Comentario corto en TikTok:</b>\n"
            "<code>Fila activa 24/7 para Slash y Pro Gifts aquí 👉 {url}</code>\n\n"
            "<b>3️⃣ Mensaje directo a un amigo:</b>\n"
            "<code>¡Oye! Pon tu enlace de TikTok aquí para ayudarnos más rápido: {url}</code>"
        ),
        "zh": (
            "📋 <b>点击下方任意文案即可复制发布（每位好友 +30 优先分！）</b>\n\n"
            "<b>1️⃣ Facebook / WhatsApp 群组文案：</b>\n"
            "<code>有人在玩 TikTok 砍价或 TikTok Pro 领礼物吗？推荐这个 24 小时真实互助队列，大家每天互点更快拿奖励：{url}</code>\n\n"
            "<b>2️⃣ TikTok 视频短评论：</b>\n"
            "<code>24 小时真实 Slash / Pro 互助队列 👉 {url}</code>\n\n"
            "<b>3️⃣ 好友私信：</b>\n"
            "<code>把你的 TikTok 链接也放到这个互助队列里吧，大家一起点更快：{url}</code>"
        ),
        "pt": (
            "📋 <b>TOQUE PARA COPIAR E POSTAR (+30 PTS POR AMIGO!)</b>\n\n"
            "<b>1️⃣ Grupo Facebook / WhatsApp:</b>\n"
            "<code>Alguém jogando TikTok Slash &amp; Free ou TikTok Pro? Tem uma fila 24h no Telegram com cliques reais todo dia para completar mais rápido: {url}</code>\n\n"
            "<b>2️⃣ Comentário curto no TikTok:</b>\n"
            "<code>Fila ativa 24h de Slash &amp; TikTok Pro aqui 👉 {url}</code>\n\n"
            "<b>3️⃣ DM para amigo:</b>\n"
            "<code>Ei! Coloca seu link do TikTok nesse bot pra gente completar bem mais rápido: {url}</code>"
        ),
        "ru": (
            "📋 <b>НАЖМИТЕ ДЛЯ КОПИРОВАНИЯ И ПУБЛИКАЦИИ (+30 БАЛЛОВ ЗА ДРУГА!)</b>\n\n"
            "<b>1️⃣ Пост для групп Facebook / WhatsApp:</b>\n"
            "<code>Кто играет в TikTok Slash &amp; Free или TikTok Pro? Вот активная очередь в Telegram 24/7, где реальные участники помогают друг другу быстрее забрать призы: {url}</code>\n\n"
            "<b>2️⃣ Короткий комментарий в TikTok:</b>\n"
            "<code>Живая очередь Slash &amp; Pro Gifts 24/7 тут 👉 {url}</code>\n\n"
            "<b>3️⃣ Личное сообщение другу:</b>\n"
            "<code>Привет! Вставь свою ссылку TikTok в этого бота, так закроем быстрее: {url}</code>"
        ),
        "tr": (
            "📋 <b>KOPYALAMAK İÇİN DOKUN (+30 ÖNCELİK PUANI!)</b>\n\n"
            "<b>1️⃣ Facebook / WhatsApp Grubu Paylaşımı:</b>\n"
            "<code>TikTok Slash &amp; Free veya TikTok Pro oynayan var mı? Gerçek üyelerin 7/24 birbirine tıkladığı aktif Telegram sırası buldum: {url}</code>\n\n"
            "<b>2️⃣ Kısa TikTok Yorumu:</b>\n"
            "<code>7/24 aktif Slash &amp; Pro Gifts yardımlaşma sırası 👉 {url}</code>\n\n"
            "<b>3️⃣ Arkadaşa Kısa Mesaj:</b>\n"
            "<code>Selam! TikTok linkini bu bota ekle, birlikte çok daha hızlı tamamlayalım: {url}</code>"
        ),
    },
}


def t(lang: str | None, key: str, **kwargs) -> str:
    code = lang if lang in LANGS else "en"
    entry = STRINGS.get(key) or {}
    tmpl = entry.get(code) or entry.get("en") or key
    return tmpl.format(**kwargs) if kwargs else tmpl
