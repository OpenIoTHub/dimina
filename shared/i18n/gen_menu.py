#!/usr/bin/env python3
"""Write the mini program menu strings for Android, iOS, Harmony and the web container."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEYS = [
    "reenter",
    "reenterA11y",
    "reenterShort",
    "close",
    "cancel",
    "kind",
    "mark",
    "copyLink",
    "copied",
    "copyFailed",
    "unnamed",
    "appId",
    "page",
]

# One row per language, values in KEYS order.
ROWS = {
    "en": "Re-enter\nmini program|Re-enter mini program|Re-enter|Close mini program|Cancel|Mini program|M|Copy link|Link copied|Could not copy|Untitled mini program|AppID: {id}|Page: {path}",
    "zh": "重新进入\n小程序|重新进入小程序|重新进入|关闭小程序|取消|小程序|小|复制链接|链接已复制|复制失败|未命名小程序|AppID：{id}|当前页面：{path}",
    "zh-Hant": "重新進入\n小程式|重新進入小程式|重新進入|關閉小程式|取消|小程式|小|複製連結|連結已複製|複製失敗|未命名小程式|AppID：{id}|目前頁面：{path}",
    "ja": "入り直す|ミニプログラムを入り直す|入り直す|ミニプログラムを閉じる|キャンセル|ミニプログラム|M|リンクをコピー|リンクをコピーしました|コピーできませんでした|名称未設定|AppID: {id}|ページ: {path}",
    "ko": "다시 열기|미니프로그램 다시 열기|다시 열기|미니프로그램 닫기|취소|미니프로그램|M|링크 복사|링크를 복사했습니다|복사하지 못했습니다|이름 없는 미니프로그램|AppID: {id}|페이지: {path}",
    "de": "Erneut öffnen|Mini-Programm erneut öffnen|Erneut öffnen|Mini-Programm schließen|Abbrechen|Mini-Programm|M|Link kopieren|Link kopiert|Kopieren fehlgeschlagen|Unbenanntes Mini-Programm|AppID: {id}|Seite: {path}",
    "fr": "Rouvrir|Rouvrir le mini-programme|Rouvrir|Fermer le mini-programme|Annuler|Mini-programme|M|Copier le lien|Lien copié|Copie impossible|Mini-programme sans nom|AppID : {id}|Page : {path}",
    "es": "Volver a entrar|Volver a entrar al miniprograma|Volver a entrar|Cerrar miniprograma|Cancelar|Miniprograma|M|Copiar enlace|Enlace copiado|No se pudo copiar|Miniprograma sin nombre|AppID: {id}|Página: {path}",
    "pt": "Entrar de novo|Entrar de novo no miniprograma|Entrar de novo|Fechar miniprograma|Cancelar|Miniprograma|M|Copiar link|Link copiado|Não foi possível copiar|Miniprograma sem nome|AppID: {id}|Página: {path}",
    "it": "Riapri|Riapri il miniprogramma|Riapri|Chiudi miniprogramma|Annulla|Miniprogramma|M|Copia link|Link copiato|Copia non riuscita|Miniprogramma senza nome|AppID: {id}|Pagina: {path}",
    "nl": "Opnieuw openen|Miniprogramma opnieuw openen|Opnieuw openen|Miniprogramma sluiten|Annuleren|Miniprogramma|M|Link kopiëren|Link gekopieerd|Kopiëren mislukt|Naamloos miniprogramma|AppID: {id}|Pagina: {path}",
    "pl": "Otwórz ponownie|Otwórz miniprogram ponownie|Otwórz ponownie|Zamknij miniprogram|Anuluj|Miniprogram|M|Kopiuj link|Link skopiowany|Nie udało się skopiować|Miniprogram bez nazwy|AppID: {id}|Strona: {path}",
    "ru": "Открыть снова|Открыть мини-программу снова|Открыть снова|Закрыть мини-программу|Отмена|Мини-программа|M|Копировать ссылку|Ссылка скопирована|Не удалось скопировать|Мини-программа без имени|AppID: {id}|Страница: {path}",
    "uk": "Відкрити знову|Відкрити мініпрограму знову|Відкрити знову|Закрити мініпрограму|Скасувати|Мініпрограма|M|Копіювати посилання|Посилання скопійовано|Не вдалося скопіювати|Мініпрограма без назви|AppID: {id}|Сторінка: {path}",
    "ar": "إعادة الدخول|إعادة الدخول إلى البرنامج المصغر|إعادة الدخول|إغلاق البرنامج المصغر|إلغاء|برنامج مصغر|M|نسخ الرابط|تم نسخ الرابط|تعذر النسخ|برنامج مصغر بلا اسم|AppID: {id}|الصفحة: {path}",
    "he": "כניסה מחדש|כניסה מחדש למיני-תוכנית|כניסה מחדש|סגירת המיני-תוכנית|ביטול|מיני-תוכנית|M|העתקת קישור|הקישור הועתק|ההעתקה נכשלה|מיני-תוכנית ללא שם|AppID: {id}|עמוד: {path}",
    "hi": "फिर से खोलें|मिनी प्रोग्राम फिर से खोलें|फिर से खोलें|मिनी प्रोग्राम बंद करें|रद्द करें|मिनी प्रोग्राम|M|लिंक कॉपी करें|लिंक कॉपी हो गया|कॉपी नहीं हो सका|बिना नाम का मिनी प्रोग्राम|AppID: {id}|पृष्ठ: {path}",
    "bn": "আবার খুলুন|মিনি প্রোগ্রাম আবার খুলুন|আবার খুলুন|মিনি প্রোগ্রাম বন্ধ করুন|বাতিল|মিনি প্রোগ্রাম|M|লিঙ্ক কপি করুন|লিঙ্ক কপি হয়েছে|কপি হয়নি|নামহীন মিনি প্রোগ্রাম|AppID: {id}|পৃষ্ঠা: {path}",
    "th": "เข้าใหม่|เข้ามินิโปรแกรมใหม่|เข้าใหม่|ปิดมินิโปรแกรม|ยกเลิก|มินิโปรแกรม|M|คัดลอกลิงก์|คัดลอกลิงก์แล้ว|คัดลอกไม่ได้|มินิโปรแกรมไม่มีชื่อ|AppID: {id}|หน้า: {path}",
    "vi": "Vào lại|Vào lại chương trình nhỏ|Vào lại|Đóng chương trình nhỏ|Hủy|Chương trình nhỏ|M|Sao chép liên kết|Đã sao chép liên kết|Không sao chép được|Chương trình nhỏ chưa đặt tên|AppID: {id}|Trang: {path}",
    "id": "Masuk lagi|Masuk lagi ke program mini|Masuk lagi|Tutup program mini|Batal|Program mini|M|Salin tautan|Tautan disalin|Tidak dapat menyalin|Program mini tanpa nama|AppID: {id}|Halaman: {path}",
    "ms": "Masuk semula|Masuk semula ke program mini|Masuk semula|Tutup program mini|Batal|Program mini|M|Salin pautan|Pautan disalin|Tidak dapat menyalin|Program mini tanpa nama|AppID: {id}|Halaman: {path}",
    "tr": "Yeniden gir|Mini programa yeniden gir|Yeniden gir|Mini programı kapat|İptal|Mini program|M|Bağlantıyı kopyala|Bağlantı kopyalandı|Kopyalanamadı|Adsız mini program|AppID: {id}|Sayfa: {path}",
    "da": "Åbn igen|Åbn miniprogrammet igen|Åbn igen|Luk miniprogram|Annuller|Miniprogram|M|Kopiér link|Link kopieret|Kunne ikke kopiere|Unavngivet miniprogram|AppID: {id}|Side: {path}",
    "nb": "Åpne igjen|Åpne miniprogrammet igjen|Åpne igjen|Lukk miniprogram|Avbryt|Miniprogram|M|Kopier lenke|Lenke kopiert|Kunne ikke kopiere|Miniprogram uten navn|AppID: {id}|Side: {path}",
    "sv": "Öppna igen|Öppna miniprogrammet igen|Öppna igen|Stäng miniprogram|Avbryt|Miniprogram|M|Kopiera länk|Länk kopierad|Kunde inte kopiera|Namnlöst miniprogram|AppID: {id}|Sida: {path}",
    "fi": "Avaa uudelleen|Avaa miniohjelma uudelleen|Avaa uudelleen|Sulje miniohjelma|Peruuta|Miniohjelma|M|Kopioi linkki|Linkki kopioitu|Kopiointi epäonnistui|Nimetön miniohjelma|AppID: {id}|Sivu: {path}",
    "cs": "Otevřít znovu|Otevřít miniprogram znovu|Otevřít znovu|Zavřít miniprogram|Zrušit|Miniprogram|M|Kopírovat odkaz|Odkaz zkopírován|Kopírování se nezdařilo|Miniprogram bez názvu|AppID: {id}|Stránka: {path}",
    "sk": "Otvoriť znova|Otvoriť miniprogram znova|Otvoriť znova|Zavrieť miniprogram|Zrušiť|Miniprogram|M|Kopírovať odkaz|Odkaz skopírovaný|Kopírovanie zlyhalo|Miniprogram bez názvu|AppID: {id}|Stránka: {path}",
    "hu": "Újranyitás|Miniprogram újranyitása|Újranyitás|Miniprogram bezárása|Mégse|Miniprogram|M|Hivatkozás másolása|Hivatkozás másolva|A másolás nem sikerült|Névtelen miniprogram|AppID: {id}|Oldal: {path}",
    "ro": "Deschide din nou|Deschide miniprogramul din nou|Deschide din nou|Închide miniprogramul|Anulează|Miniprogram|M|Copiază linkul|Link copiat|Nu s-a putut copia|Miniprogram fără nume|AppID: {id}|Pagină: {path}",
    "bg": "Отвори отново|Отвори минипрограмата отново|Отвори отново|Затвори минипрограмата|Отказ|Минипрограма|M|Копирай връзката|Връзката е копирана|Копирането не успя|Минипрограма без име|AppID: {id}|Страница: {path}",
    "hr": "Otvori ponovno|Ponovno otvori miniprogram|Otvori ponovno|Zatvori miniprogram|Odustani|Miniprogram|M|Kopiraj poveznicu|Poveznica je kopirana|Kopiranje nije uspjelo|Miniprogram bez naziva|AppID: {id}|Stranica: {path}",
    "el": "Άνοιγμα ξανά|Άνοιγμα της μίνι εφαρμογής ξανά|Άνοιγμα ξανά|Κλείσιμο μίνι εφαρμογής|Ακύρωση|Μίνι εφαρμογή|M|Αντιγραφή συνδέσμου|Ο σύνδεσμος αντιγράφηκε|Η αντιγραφή απέτυχε|Μίνι εφαρμογή χωρίς όνομα|AppID: {id}|Σελίδα: {path}",
    "ca": "Torna a entrar|Torna a entrar al miniprograma|Torna a entrar|Tanca el miniprograma|Cancel·la|Miniprograma|M|Copia l'enllaç|Enllaç copiat|No s'ha pogut copiar|Miniprograma sense nom|AppID: {id}|Pàgina: {path}",
    "fil": "Buksan muli|Buksan muli ang mini program|Buksan muli|Isara ang mini program|Kanselahin|Mini program|M|Kopyahin ang link|Nakopya ang link|Hindi makopya|Mini program na walang pangalan|AppID: {id}|Pahina: {path}",
}


def table() -> dict[str, dict[str, str]]:
    out = {}
    for code, raw in ROWS.items():
        parts = raw.split("|")
        if len(parts) != len(KEYS):
            raise SystemExit(f"{code}: {len(parts)} values, want {len(KEYS)}")
        out[code] = dict(zip(KEYS, parts))
    return out


def kotlin(data: dict[str, dict[str, str]]) -> str:
    lines = [
        "package com.didi.dimina.ui.container",
        "",
        "import java.util.Locale",
        "",
        "/** Menu sheet of a mini program. The host may set [localeOverride] to the app language. */",
        "internal object DiminaMenuText {",
        "    @JvmField",
        "    var localeOverride: String? = null",
        "",
        "    fun text(key: String): String {",
        "        val pack = TABLE[canonical(localeOverride ?: Locale.getDefault().toLanguageTag())]",
        "            ?: TABLE.getValue(\"en\")",
        "        return pack[key] ?: TABLE.getValue(\"en\")[key] ?: key",
        "    }",
        "",
        "    private fun canonical(raw: String): String {",
        "        val parts = raw.replace('_', '-').lowercase().split('-').filter { it.isNotEmpty() }",
        "        if (parts.isEmpty()) return \"en\"",
        "        if (parts[0] == \"zh\") {",
        "            val traditional = parts.any { it == \"hant\" || it == \"tw\" || it == \"hk\" || it == \"mo\" }",
        "            return if (traditional) \"zh-Hant\" else \"zh\"",
        "        }",
        "        return if (TABLE.containsKey(parts[0])) parts[0] else \"en\"",
        "    }",
        "",
        "    private val TABLE: Map<String, Map<String, String>> = mapOf(",
    ]
    for code, pack in data.items():
        lines.append(f"        {json.dumps(code)} to mapOf(")
        for key in KEYS:
            lines.append(f"            {json.dumps(key)} to {json.dumps(pack[key], ensure_ascii=False)},")
        lines.append("        ),")
    lines.append("    )")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def swift(data: dict[str, dict[str, str]]) -> str:
    body = json.dumps(data, ensure_ascii=False, indent=2)
    return f"""import Foundation

/// Menu sheet of a mini program. The host may set `localeOverride` to the app language.
public enum DMPMenuText {{
    public static var localeOverride: String?

    public static func text(_ key: String) -> String {{
        let code = canonical(localeOverride ?? Locale.current.identifier)
        let pack = table[code] ?? table["en"]!
        return pack[key] ?? table["en"]![key] ?? key
    }}

    private static func canonical(_ raw: String) -> String {{
        let parts = raw.replacingOccurrences(of: "_", with: "-").lowercased().split(separator: "-").map(String.init)
        guard let language = parts.first, !language.isEmpty else {{ return "en" }}
        if language == "zh" {{
            let traditional = parts.contains {{ ["hant", "tw", "hk", "mo"].contains($0) }}
            return traditional ? "zh-Hant" : "zh"
        }}
        return table[language] != nil ? language : "en"
    }}

    private static let table: [String: [String: String]] = {swift_literal(data)}
}}
"""


def swift_literal(data: dict[str, dict[str, str]]) -> str:
    lines = ["["]
    for code, pack in data.items():
        lines.append(f"        {json.dumps(code)}: [")
        for key in KEYS:
            lines.append(f"            {json.dumps(key)}: {json.dumps(pack[key], ensure_ascii=False)},")
        lines.append("        ],")
    lines.append("    ]")
    return "\n".join(lines)


def typescript(data: dict[str, dict[str, str]]) -> str:
    return f"""// Menu sheet of a mini program. The host may set globalThis.__DIMINA_LOCALE__.
const TABLE: Record<string, Record<string, string>> = {json.dumps(data, ensure_ascii=False, indent=2)}

function canonical(raw: string): string {{
	const parts = raw.replace(/_/g, '-').toLowerCase().split('-').filter(Boolean)
	const language = parts[0] || 'en'
	if (language === 'zh') {{
		const traditional = parts.some(part => part === 'hant' || part === 'tw' || part === 'hk' || part === 'mo')
		return traditional ? 'zh-Hant' : 'zh'
	}}
	return TABLE[language] ? language : 'en'
}}

function currentLocale(): string {{
	const explicit = (globalThis as {{ __DIMINA_LOCALE__?: string }}).__DIMINA_LOCALE__
	if (explicit) return explicit
	if (typeof navigator !== 'undefined' && navigator.language) return navigator.language
	return 'en'
}}

export function menuText(key: string): string {{
	const pack = TABLE[canonical(currentLocale())] ?? TABLE.en
	return pack[key] ?? TABLE.en[key] ?? key
}}

export function menuFormat(key: string, values: Record<string, string>): string {{
	return menuText(key).replace(/\\{{(\\w+)\\}}/g, (_, name: string) => values[name] ?? '')
}}
"""


def main() -> None:
    data = table()
    (ROOT / "android/dimina/src/main/kotlin/com/didi/dimina/ui/container/DiminaMenuText.kt").write_text(kotlin(data), encoding="utf-8")
    (ROOT / "iOS/dimina/DiminaKit/Container/DMPMenuText.swift").write_text(swift(data), encoding="utf-8")
    (ROOT / "fe/packages/container-sdk/src/pages/miniApp/menuI18n.ts").write_text(typescript(data), encoding="utf-8")
    print("wrote menu strings")


if __name__ == "__main__":
    main()
