"""Все переводы. Слева немецкое предложение из кода, справа английский, украинский, русский.

В фигурных скобках то, что подставит бот. Нет перевода: останется немецкий текст.
Новый язык: дописать его в SPRACHEN и добавить к каждой строке ещё один перевод.
"""

SPRACHEN = {"de": "Deutsch", "en": "English", "uk": "Українська", "ru": "Русский"}

TEXTE = {
    # ------------------------------------------------------------ Gespräch (ablauf.py)
    "Hallo! Ich bin ein Programm, kein Mensch. Ich helfe bei Computerproblemen. Bevor ich etwas ansehe oder ändere, frage ich dich.": (
        "Hello! I am a program, not a person. I help with computer problems. Before I look at anything or change anything, I ask you.",
        "Вітаю! Я програма, а не людина. Я допомагаю з проблемами комп'ютера. Перш ніж щось подивитися або змінити, я питаю вас.",
        "Здравствуйте! Я программа, а не человек. Я помогаю с проблемами компьютера. Прежде чем что-то посмотреть или изменить, я спрашиваю вас."),
    "Eine Webseite geht nicht auf": ("A website won't open", "Не відкривається сайт", "Не открывается сайт"),
    "Der Computer ist langsam": ("The computer is slow", "Комп'ютер гальмує", "Компьютер тормозит"),
    "Der Drucker druckt nicht": ("The printer won't print", "Принтер не друкує", "Принтер не печатает"),
    "Etwas anderes": ("Something else", "Щось інше", "Что-то другое"),
    "Das klingt nach einer Webseite, die nicht aufgeht.": (
        "That sounds like a website that won't open.", "Схоже, не відкривається сайт.", "Похоже, не открывается сайт."),
    "Das klingt nach einem Computer, der zu langsam ist.": (
        "That sounds like a computer that is too slow.", "Схоже, комп'ютер працює надто повільно.", "Похоже, компьютер работает слишком медленно."),
    "Das klingt nach einem Problem mit dem Drucker.": (
        "That sounds like a problem with the printer.", "Схоже на проблему з принтером.", "Похоже на проблему с принтером."),
    "Das war für mich nicht eindeutig. Drück bitte auf das, was am besten passt.": (
        "I'm not sure what you mean. Please press what fits best.",
        "Мені не зовсім зрозуміло. Натисніть, будь ласка, те, що підходить найкраще.",
        "Мне не совсем понятно. Нажмите, пожалуйста, то, что подходит лучше всего."),
    "Da ist mir selbst etwas kaputtgegangen. Ich mache nichts weiter.": (
        "Something broke inside me. I won't do anything else.",
        "У мене самого щось зламалося. Далі я нічого не роблю.", "У меня самого что-то сломалось. Дальше я ничего не делаю."),
    "Im Bot ist ein Fehler aufgetreten.": ("An error occurred in the bot.", "У боті сталася помилка.", "В боте произошла ошибка."),
    "Ja, du darfst": ("Yes, you may", "Так, можна", "Да, можно"),
    "Ja, alles gut": ("Yes, all good", "Так, усе добре", "Да, всё хорошо"),
    "Schön! Gespeichert habe ich nichts.": ("Great! I stored nothing.", "Чудово! Я нічого не зберіг.", "Отлично! Я ничего не сохранил."),
    "Nein, gib es an die IT": ("No, pass it on to IT", "Ні, передайте це в IT", "Нет, передайте это в IT"),
    "Änderung rückgängig machen": ("Undo the change", "Скасувати зміну", "Отменить изменение"),
    "Klappt es jetzt?": ("Does it work now?", "Тепер працює?", "Теперь работает?"),
    "Worum geht es?": ("What is it about?", "Що саме не працює?", "Что именно не работает?"),
    "Das kann ich nicht. Ich gebe es an einen Menschen in der IT weiter, wenn du möchtest.": (
        "I can't do that. I'll pass it on to a person in IT if you like.",
        "Цього я не вмію. Якщо хочете, я передам це людині з IT.", "Этого я не умею. Если хотите, я передам это человеку из IT."),
    "Das steht nicht auf der Liste des Bots.": ("This is not on the bot's list.", "Цього немає у списку бота.", "Этого нет в списке бота."),
    "Es geht um etwas anderes": ("It's about something else", "Йдеться про інше", "Речь о другом"),

    # Webseite
    "Darf ich nachsehen, warum {adresse} nicht aufgeht?": (
        "May I check why {adresse} won't open?", "Можна подивитися, чому не відкривається {adresse}?", "Можно посмотреть, почему не открывается {adresse}?"),
    "Ich klopfe bei {adresse} an und zum Vergleich bei {vergleich}.": (
        "I knock at {adresse} and, to compare, at {vergleich}.",
        "Я постукаю до {adresse} і для порівняння до {vergleich}.", "Я постучусь на {adresse} и для сравнения на {vergleich}."),
    "Ich sehe nach, ob Windows einen Umweg ins Internet (Proxy) benutzt und ob der antwortet.": (
        "I check whether Windows takes a detour to the internet (proxy) and whether it answers.",
        "Я перевірю, чи ходить Windows в інтернет через посередника (Proxy) і чи він відповідає.",
        "Я проверю, ходит ли Windows в интернет через посредника (Proxy) и отвечает ли он."),
    "Deine Dateien und deinen Browserverlauf sehe ich nicht.": (
        "I don't see your files or your browsing history.", "Ваших файлів та історії браузера я не бачу.", "Ваши файлы и историю браузера я не вижу."),
    "Nachsehen, warum {adresse} nicht aufgeht": (
        "Check why {adresse} won't open", "Подивитися, чому не відкривається {adresse}", "Посмотреть, почему не открывается {adresse}"),
    "Es ist eine andere Seite": ("It's a different website", "Це інший сайт", "Это другой сайт"),
    "Das sieht nicht nach einer Internetadresse aus. Ein Beispiel: www.verdi.de": (
        "That doesn't look like a web address. An example: www.verdi.de",
        "Це не схоже на адресу сайту. Приклад: www.verdi.de", "Это не похоже на адрес сайта. Пример: www.verdi.de"),
    "Welche Seite geht nicht auf?": ("Which website won't open?", "Який сайт не відкривається?", "Какой сайт не открывается?"),
    "Weiter": ("Next", "Далі", "Дальше"),
    "Gefunden. Windows schickt {adresse} über einen Umweg ({umweg}), und dort antwortet niemand. Ohne den Umweg ist die Seite erreichbar.": (
        "Found it. Windows sends {adresse} through a detour ({umweg}), and nobody answers there. Without the detour the website can be reached.",
        "Знайшов. Windows відкриває {adresse} через посередника ({umweg}), а там ніхто не відповідає. Без посередника сайт доступний.",
        "Нашёл. Windows открывает {adresse} через посредника ({umweg}), а там никто не отвечает. Без посредника сайт доступен."),
    "Darf ich diesen Umweg entfernen?": ("May I remove this detour?", "Можна прибрати цього посередника?", "Можно убрать этого посредника?"),
    "Ich ändere nur diesen einen Eintrag in Windows.": (
        "I change only this one entry in Windows.", "Я зміню лише цей один запис у Windows.", "Я изменю только эту одну запись в Windows."),
    "Hilft es nicht, stelle ich ihn sofort wieder her.": (
        "If it doesn't help, I restore it right away.", "Якщо не допоможе, я одразу поверну його назад.", "Если не поможет, я сразу верну её обратно."),
    "Direkt danach kannst du es auch selbst rückgängig machen.": (
        "Right afterwards you can also undo it yourself.", "Одразу після цього ви зможете скасувати це й самі.", "Сразу после этого вы сможете отменить это и сами."),
    "Den Umweg (Proxy) entfernen": ("Remove the detour (proxy)", "Прибрати посередника (Proxy)", "Убрать посредника (Proxy)"),
    "Windows schickt {adresse} über einen Umweg ({umweg}), und der antwortet. Vielleicht hat ihn die IT eingerichtet, deshalb ändere ich daran nichts.": (
        "Windows sends {adresse} through a detour ({umweg}), and it answers. Maybe IT set it up, so I won't change anything.",
        "Windows відкриває {adresse} через посередника ({umweg}), і він відповідає. Можливо, його налаштував IT-відділ, тому я нічого не змінюю.",
        "Windows открывает {adresse} через посредника ({umweg}), и он отвечает. Возможно, его настроил IT-отдел, поэтому я ничего не меняю."),
    "Der Proxy antwortet, die Seite geht trotzdem nicht auf.": (
        "The proxy answers, but the website still won't open.", "Proxy відповідає, але сайт усе одно не відкривається.", "Proxy отвечает, но сайт всё равно не открывается."),
    "Der Umweg ins Internet ({umweg}) antwortet nicht. Die IT hat ihn fest eingestellt, oder er gehört zu einem VPN. Deshalb ändere ich daran nichts.": (
        "The detour to the internet ({umweg}) doesn't answer. IT has fixed this setting, or it belongs to a VPN. So I won't change anything.",
        "Посередник ({umweg}) не відповідає. Його жорстко задав IT-відділ, або він належить до VPN. Тому я нічого не змінюю.",
        "Посредник ({umweg}) не отвечает. Его жёстко задал IT-отдел, или он относится к VPN. Поэтому я ничего не меняю."),
    "Ein vorgegebener Proxy antwortet nicht. Vorgaben ändert der Bot nicht.": (
        "A preset proxy doesn't answer. The bot doesn't change presets.",
        "Заданий IT-відділом Proxy не відповідає. Такі налаштування бот не змінює.", "Заданный IT-отделом Proxy не отвечает. Такие настройки бот не меняет."),
    "Der Umweg ins Internet ({umweg}) antwortet nicht. Er steht nicht auf deinem Computer, vielleicht gehört er der Firma. Deshalb entferne ich ihn nicht. Bist du gerade nicht im Büro? Dann verbinde zuerst das VPN.": (
        "The detour to the internet ({umweg}) doesn't answer. It isn't on your computer, maybe it belongs to the company. So I won't remove it. Not in the office right now? Then connect the VPN first.",
        "Посередник ({umweg}) не відповідає. Він не на вашому комп'ютері, можливо, він належить фірмі. Тому я його не прибираю. Ви зараз не в офісі? Тоді спочатку увімкніть VPN.",
        "Посредник ({umweg}) не отвечает. Он не на вашем компьютере, возможно, он принадлежит фирме. Поэтому я его не убираю. Вы сейчас не в офисе? Тогда сначала включите VPN."),
    "Der Proxy antwortet nicht. Er liegt nicht auf diesem Computer.": (
        "The proxy doesn't answer. It is not on this computer.", "Proxy не відповідає. Він не на цьому комп'ютері.", "Proxy не отвечает. Он не на этом компьютере."),
    "Windows schickt {adresse} über einen Umweg ({umweg}), und dort antwortet niemand. Direkt komme ich auch nicht hin, deshalb ändere ich nichts.": (
        "Windows sends {adresse} through a detour ({umweg}), and nobody answers there. I can't reach it directly either, so I won't change anything.",
        "Windows відкриває {adresse} через посередника ({umweg}), а там ніхто не відповідає. Напряму сайт теж недоступний, тому я нічого не змінюю.",
        "Windows открывает {adresse} через посредника ({umweg}), а там никто не отвечает. Напрямую сайт тоже недоступен, поэтому я ничего не меняю."),
    "Weder der Proxy noch die Seite selbst antwortet.": (
        "Neither the proxy nor the website itself answers.", "Не відповідає ні Proxy, ні сам сайт.", "Не отвечает ни Proxy, ни сам сайт."),
    "{adresse} ist von deinem Computer aus erreichbar. Lade die Seite im Browser neu.": (
        "{adresse} can be reached from your computer. Reload the page in the browser.",
        "{adresse} доступний з вашого комп'ютера. Оновіть сторінку в браузері.", "{adresse} доступен с вашего компьютера. Обновите страницу в браузере."),
    "Die Adresse {adresse} gibt es nicht. Vielleicht ein Tippfehler?": (
        "The address {adresse} doesn't exist. Maybe a typo?", "Адреси {adresse} не існує. Можливо, це друкарська помилка?", "Адреса {adresse} не существует. Может быть, это опечатка?"),
    "{adresse} antwortet gerade nicht, andere Seiten schon. Das liegt nicht an deinem Computer. Versuch es später noch einmal.": (
        "{adresse} isn't answering right now, but other websites are. It's not your computer. Try again later.",
        "{adresse} зараз не відповідає, а інші сайти відповідають. Справа не у вашому комп'ютері. Спробуйте пізніше.",
        "{adresse} сейчас не отвечает, а другие сайты отвечают. Дело не в вашем компьютере. Попробуйте позже."),
    "Dein Computer kommt gerade gar nicht ins Internet. Ist das WLAN an? Steckt das Kabel?": (
        "Your computer can't get online at all right now. Is the Wi-Fi on? Is the cable plugged in?",
        "Ваш комп'ютер зараз зовсім не виходить в інтернет. Чи увімкнено Wi-Fi? Чи вставлено кабель?",
        "Ваш компьютер сейчас совсем не выходит в интернет. Включён ли Wi-Fi? Вставлен ли кабель?"),
    "Hier hat sich inzwischen etwas geändert. Deshalb habe ich nichts angefasst.": (
        "Something has changed here in the meantime. So I didn't touch anything.",
        "Тут тим часом щось змінилося. Тому я нічого не чіпав.", "Здесь тем временем что-то изменилось. Поэтому я ничего не трогал."),
    "Das hat nicht geholfen. Die alte Einstellung ist wieder da.": (
        "That didn't help. The old setting is back.", "Це не допомогло. Я повернув попереднє налаштування.", "Это не помогло. Я вернул прежнюю настройку."),
    "Den Proxy-Eintrag zu entfernen hat nicht geholfen. Er steht wieder drin.": (
        "Removing the proxy entry didn't help. It is back in place.", "Видалення запису Proxy не допомогло. Він знову на місці.", "Удаление записи Proxy не помогло. Она снова на месте."),
    "Das hat nicht geholfen, und ich konnte die alte Einstellung nicht sicher wiederherstellen. Bitte lass das die IT ansehen.": (
        "That didn't help, and I couldn't make sure that the old setting is back. Please let IT take a look.",
        "Це не допомогло, і я не зміг надійно повернути попереднє налаштування. Нехай на це подивиться IT-відділ.",
        "Это не помогло, и я не смог надёжно вернуть прежнюю настройку. Пусть на это посмотрит IT-отдел."),
    "Der Proxy-Eintrag muss geprüft werden. Vorher stand dort: {alt}": (
        "The proxy entry must be checked. It used to say: {alt}", "Запис Proxy треба перевірити. Раніше там було: {alt}", "Запись Proxy нужно проверить. Раньше там было: {alt}"),
    "Alter Proxy-Eintrag auf Wunsch wiederhergestellt.": (
        "Old proxy entry restored on request.", "Попередній запис Proxy повернуто на прохання.", "Прежняя запись Proxy возвращена по просьбе."),
    "Die alte Einstellung ist wieder da.": ("The old setting is back.", "Попереднє налаштування знову на місці.", "Прежняя настройка снова на месте."),
    "Hier hat sich inzwischen etwas geändert. Ich lasse alles, wie es ist.": (
        "Something has changed here in the meantime. I'll leave everything as it is.",
        "Тут тим часом щось змінилося. Я залишаю все як є.", "Здесь тем временем что-то изменилось. Я оставляю всё как есть."),
    "Hier soll ein Mensch weitermachen.": ("A person should take over from here.", "Далі цим має зайнятися людина.", "Дальше этим должен заняться человек."),
    "Proxy-Eintrag entfernt, Seite wieder erreichbar. Vorher stand dort: {alt}": (
        "Proxy entry removed, website reachable again. It used to say: {alt}",
        "Запис Proxy прибрано, сайт знову доступний. Раніше там було: {alt}", "Запись Proxy убрана, сайт снова доступен. Раньше там было: {alt}"),
    "Erledigt. {adresse} ist wieder erreichbar. Zeigt der Browser noch den Fehler, lade die Seite neu.": (
        "Done. {adresse} can be reached again. If the browser still shows the error, reload the page.",
        "Готово. {adresse} знову доступний. Якщо браузер ще показує помилку, оновіть сторінку.",
        "Готово. {adresse} снова доступен. Если браузер ещё показывает ошибку, обновите страницу."),

    # Langsam
    "Darf ich nachsehen, welches Programm deinen Computer bremst?": (
        "May I check which program is slowing down your computer?",
        "Можна подивитися, яка програма гальмує ваш комп'ютер?", "Можно посмотреть, какая программа тормозит ваш компьютер?"),
    "Ich sehe die Namen der laufenden Programme und wie viel Rechenzeit sie brauchen.": (
        "I see the names of the running programs and how much processor time they use.",
        "Я бачу назви запущених програм і скільки процесорного часу вони забирають.", "Я вижу названия запущенных программ и сколько процессорного времени они забирают."),
    "Was du darin machst, sehe ich nicht.": ("I don't see what you do in them.", "Що ви в них робите, я не бачу.", "Что вы в них делаете, я не вижу."),
    "Laufende Programme ansehen": ("Look at the running programs", "Подивитися запущені програми", "Посмотреть запущенные программы"),
    "Der Prozessor ist zu {prozent} % ausgelastet, aber kein einzelnes Programm fällt auf.": (
        "The processor is {prozent}% busy, but no single program stands out.",
        "Процесор завантажений на {prozent} %, але жодна програма не виділяється.", "Процессор загружен на {prozent} %, но ни одна программа не выделяется."),
    "Der Bot hat keine Ursache gefunden.": ("The bot found no cause.", "Бот не знайшов причини.", "Бот не нашёл причину."),
    "Gefunden. „{name}“ braucht gerade {prozent} % der Rechenzeit.": (
        "Found it. “{name}” is using {prozent}% of the processor time right now.",
        "Знайшов. «{name}» зараз забирає {prozent} % процесорного часу.", "Нашёл. «{name}» сейчас забирает {prozent} % процессорного времени."),
    "Darf ich „{name}“ schließen?": ("May I close “{name}”?", "Можна закрити «{name}»?", "Можно закрыть «{name}»?"),
    "Speichere vorher, was du darin offen hast.": (
        "First save what you have open in it.", "Спочатку збережіть те, що у вас там відкрито.", "Сначала сохраните то, что у вас там открыто."),
    "Es hat {zahl} Fenster offen, sie gehen alle zu.": (
        "It has {zahl} windows open, they will all close.", "Відкритих вікон: {zahl}. Закриються всі.", "Открытых окон: {zahl}. Закроются все."),
    "Das ist wie ein Klick auf das Kreuz oben rechts: Das Programm kann noch nachfragen.": (
        "It's like clicking the X in the top right corner: the program can still ask you.",
        "Це як натиснути хрестик угорі праворуч: програма ще може перепитати.", "Это как нажать крестик вверху справа: программа ещё может переспросить."),
    "Danach messe ich einmal nach.": ("Afterwards I measure once more.", "Після цього я виміряю ще раз.", "После этого я измерю ещё раз."),
    "„{name}“ schließen": ("Close “{name}”", "Закрити «{name}»", "Закрыть «{name}»"),
    "Am meisten Rechenzeit braucht gerade „{name}“ ({prozent} %). Das schließe ich nicht, vielleicht brauchst du es gerade, zum Beispiel für einen Anruf. Starte es selbst neu, wenn es passt.": (
        "“{name}” is using the most processor time right now ({prozent}%). I won't close it, you may need it, for example for a call. Restart it yourself when it suits you.",
        "Найбільше процесорного часу зараз забирає «{name}» ({prozent} %). Я цю програму не закриваю: можливо, вона вам зараз потрібна, наприклад для дзвінка. Перезапустіть її самі, коли буде зручно.",
        "Больше всего процессорного времени сейчас забирает «{name}» ({prozent} %). Я эту программу не закрываю: возможно, она вам сейчас нужна, например для звонка. Перезапустите её сами, когда будет удобно."),
    "Am meisten Rechenzeit braucht gerade „{name}“ ({prozent} %). Das läuft nicht unter deinem Konto, deshalb fasse ich es nicht an. Oft ist es ein Update und in zehn Minuten vorbei.": (
        "“{name}” is using the most processor time right now ({prozent}%). It doesn't run under your account, so I won't touch it. Often it is an update and over in ten minutes.",
        "Найбільше процесорного часу зараз забирає «{name}» ({prozent} %). Ця програма працює не під вашим обліковим записом, тому я її не чіпаю. Часто це оновлення, і за десять хвилин воно закінчується.",
        "Больше всего процессорного времени сейчас забирает «{name}» ({prozent} %). Эта программа работает не под вашей учётной записью, поэтому я её не трогаю. Часто это обновление, и через десять минут оно заканчивается."),
    "{name} geschlossen. Prozessor vorher {vorher} %, danach {danach} %.": (
        "{name} closed. Processor before {vorher}%, after {danach}%.",
        "Програму {name} закрито. Процесор до: {vorher} %, після: {danach} %.", "Программа {name} закрыта. Процессор до: {vorher} %, после: {danach} %."),
    "Erledigt. „{name}“ ist zu. Auslastung vorher: {vorher} %, jetzt: {danach} %.": (
        "Done. “{name}” is closed. Load before: {vorher}%, now: {danach}%.",
        "Готово. Програму «{name}» закрито. Навантаження до: {vorher} %, тепер: {danach} %.", "Готово. Программа «{name}» закрыта. Нагрузка до: {vorher} %, теперь: {danach} %."),
    "„{name}“ lässt sich nicht beenden, dafür fehlen mir die Rechte.": (
        "“{name}” can't be ended, I don't have the rights for that.",
        "«{name}» не вдається завершити, для цього в мене немає прав.", "«{name}» не удаётся завершить, для этого у меня нет прав."),
    "{name} lässt sich ohne Admin-Rechte nicht beenden.": (
        "{name} can't be ended without admin rights.", "{name} не можна завершити без прав адміністратора.", "{name} нельзя завершить без прав администратора."),
    "„{name}“ ist noch offen. Vielleicht wartet es auf dich, zum Beispiel auf „Speichern“.": (
        "“{name}” is still open. Maybe it is waiting for you, for example for “Save”.",
        "Програма «{name}» ще відкрита. Можливо, вона чекає на вас, наприклад на «Зберегти».", "Программа «{name}» ещё открыта. Возможно, она ждёт вас, например кнопку «Сохранить»."),
    "Darf ich „{name}“ sofort beenden?": ("May I end “{name}” immediately?", "Можна завершити «{name}» негайно?", "Можно завершить «{name}» немедленно?"),
    "Alles, was darin nicht gespeichert ist, geht verloren.": (
        "Everything in it that isn't saved will be lost.", "Усе, що там не збережено, буде втрачено.", "Всё, что там не сохранено, пропадёт."),
    "„{name}“ sofort beenden": ("End “{name}” immediately", "Негайно завершити «{name}»", "Немедленно завершить «{name}»"),

    # Drucker
    "Darf ich nachsehen, ob der Druckdienst läuft?": (
        "May I check whether the print service is running?", "Можна подивитися, чи працює служба друку?", "Можно посмотреть, работает ли служба печати?"),
    "Das ist der Teil von Windows, ohne den kein Drucker druckt.": (
        "That is the part of Windows without which no printer prints.", "Це частина Windows, без якої не друкує жоден принтер.", "Это часть Windows, без которой не печатает ни один принтер."),
    "Was du drucken willst, sehe ich nicht.": (
        "I don't see what you want to print.", "Що ви хочете надрукувати, я не бачу.", "Что вы хотите напечатать, я не вижу."),
    "Druckdienst ansehen": ("Look at the print service", "Подивитися службу друку", "Посмотреть службу печати"),
    "Druckdienst (Spooler) läuft: unbekannt": (
        "Print service (Spooler) running: unknown", "Служба друку (Spooler) працює: невідомо", "Служба печати (Spooler) работает: неизвестно"),
    "Druckdienst (Spooler) läuft: ja": ("Print service (Spooler) running: yes", "Служба друку (Spooler) працює: так", "Служба печати (Spooler) работает: да"),
    "Druckdienst (Spooler) läuft: nein": ("Print service (Spooler) running: no", "Служба друку (Spooler) працює: ні", "Служба печати (Spooler) работает: нет"),
    "Ich konnte nicht herausfinden, ob der Druckdienst läuft.": (
        "I couldn't find out whether the print service is running.", "Мені не вдалося з'ясувати, чи працює служба друку.", "Мне не удалось выяснить, работает ли служба печати."),
    "Der Zustand des Druckdienstes ist unbekannt.": ("The state of the print service is unknown.", "Стан служби друку невідомий.", "Состояние службы печати неизвестно."),
    "Der Druckdienst läuft. Dann liegt es eher am Drucker selbst: Ist er an? Hat er Papier?": (
        "The print service is running. So it's more likely the printer itself: Is it on? Does it have paper?",
        "Служба друку працює. Тоді справа, скоріше, у самому принтері: чи він увімкнений? Чи є в ньому папір?",
        "Служба печати работает. Тогда дело, скорее, в самом принтере: включён ли он? Есть ли в нём бумага?"),
    "Gefunden. Der Druckdienst von Windows ist aus. Einschalten darf ihn nur die IT, ich habe dafür keine Rechte.": (
        "Found it. The Windows print service is off. Only IT may turn it on, I don't have the rights for that.",
        "Знайшов. Службу друку Windows вимкнено. Увімкнути її може лише IT-відділ, у мене немає на це прав.",
        "Нашёл. Служба печати Windows выключена. Включить её может только IT-отдел, у меня нет на это прав."),
    "Der Druckdienst ist aus. Zum Einschalten braucht man Admin-Rechte.": (
        "The print service is off. Turning it on requires admin rights.",
        "Службу друку вимкнено. Щоб її увімкнути, потрібні права адміністратора.", "Служба печати выключена. Чтобы её включить, нужны права администратора."),

    # Ticket
    "In Ordnung.": ("All right.", "Гаразд.", "Хорошо."),
    "Schreib bitte noch kurz dazu, worum es geht.": (
        "Please add in a few words what it is about.", "Напишіть, будь ласка, кількома словами, у чому справа.", "Напишите, пожалуйста, в двух словах, в чём дело."),
    "Ticket {nummer} liegt jetzt in der IT-Ansicht. Unter „Was ist gespeichert?“ kannst du es ansehen und löschen.": (
        "Ticket {nummer} is now in the IT view. Under “What is stored?” you can look at it and delete it.",
        "Заявка {nummer} тепер у розділі «Для IT». У розділі «Що збережено?» її можна переглянути й видалити.",
        "Заявка {nummer} теперь в разделе «Для IT». В разделе «Что сохранено?» её можно посмотреть и удалить."),
    "Ticket {nummer} ist fertig. Ich schicke es jetzt aufs Telefon der IT.": (
        "Ticket {nummer} is ready. I'm sending it to IT's phone now.",
        "Заявка {nummer} готова. Зараз я надсилаю її на телефон IT-відділу.", "Заявка {nummer} готова. Сейчас я отправляю её на телефон IT-отдела."),
    "Verschickt. Die IT bekommt Ticket {nummer} jetzt aufs Telefon.": (
        "Sent. IT is getting ticket {nummer} on the phone now.",
        "Надіслано. Заявка {nummer} зараз приходить на телефон IT-відділу.", "Отправлено. Заявка {nummer} сейчас приходит на телефон IT-отдела."),
    "Das Verschicken klappt gerade nicht. Mit dem QR-Code kommt Ticket {nummer} auch ohne Internet zur IT. Ich versuche es weiter, solange dieses Fenster offen ist.": (
        "Sending doesn't work right now. With the QR code, ticket {nummer} gets to IT even without the internet. I'll keep trying as long as this window is open.",
        "Зараз надіслати не виходить. За допомогою QR-коду заявка {nummer} потрапить до IT-відділу й без інтернету. Я пробуватиму далі, поки це вікно відкрите.",
        "Сейчас отправить не получается. С QR-кодом заявка {nummer} попадёт в IT-отдел и без интернета. Я буду пробовать дальше, пока это окно открыто."),
    "Jetzt hat es geklappt. Ticket {nummer} ist verschickt.": (
        "It worked now. Ticket {nummer} is sent.", "Тепер вийшло. Заявку {nummer} надіслано.", "Теперь получилось. Заявка {nummer} отправлена."),
    "Das Telefon der IT ist nicht mehr verbunden. Ticket {nummer} liegt in der IT-Ansicht.": (
        "IT's phone is no longer connected. Ticket {nummer} is in the IT view.",
        "Телефон IT-відділу більше не підключено. Заявка {nummer} лежить у розділі «Для IT».", "Телефон IT-отдела больше не подключён. Заявка {nummer} лежит в разделе «Для IT»."),
    "Es geht verschlüsselt auf das Telefon der IT.": (
        "It goes to IT's phone, encrypted.", "Заявка піде на телефон IT-відділу в зашифрованому вигляді.", "Заявка уйдёт на телефон IT-отдела в зашифрованном виде."),
    "Ja, abschicken": ("Yes, send it", "Так, надіслати", "Да, отправить"),
    "Nein": ("No", "Ні", "Нет"),
    "In Ordnung. Ich habe nichts verschickt und nichts gespeichert.": (
        "All right. I sent nothing and stored nothing.", "Гаразд. Я нічого не надіслав і нічого не зберіг.", "Хорошо. Я ничего не отправил и ничего не сохранил."),
    "Darf ich das an die IT schicken?": ("May I send this to IT?", "Можна надіслати це в IT-відділ?", "Можно отправить это в IT-отдел?"),
    "Ticket an die IT schicken": ("Send a ticket to IT", "Надіслати заявку в IT-відділ", "Отправить заявку в IT-отдел"),
    "Die IT bekommt diese Angaben auf Deutsch. Deinen eigenen Text übersetze ich nicht.": (
        "IT gets this in German. I don't translate your own text.",
        "IT-відділ отримає це німецькою. Ваш текст я не перекладаю.", "IT-отдел получит это на немецком. Ваш текст я не перевожу."),

    # ------------------------------------------------------------ Befunde (werkzeuge.py)
    "{adresse} direkt erreichbar: ja": ("{adresse} directly reachable: yes", "{adresse} доступний напряму: так", "{adresse} доступен напрямую: да"),
    "{adresse} direkt erreichbar: nein": ("{adresse} directly reachable: no", "{adresse} доступний напряму: ні", "{adresse} доступен напрямую: нет"),
    "Proxy für diese Seite: {proxy}": ("Proxy for this website: {proxy}", "Proxy для цього сайту: {proxy}", "Proxy для этого сайта: {proxy}"),
    "keiner eingetragen, automatische Suche ist an": (
        "none entered, automatic search is on", "не вказано, увімкнено автоматичний пошук", "не указан, включён автоматический поиск"),
    "keiner": ("none", "немає", "нет"),
    "Der Proxy antwortet.": ("The proxy answers.", "Proxy відповідає.", "Proxy отвечает."),
    "Der Proxy antwortet nicht.": ("The proxy doesn't answer.", "Proxy не відповідає.", "Proxy не отвечает."),
    "Die Einstellung ist vorgegeben oder gehört zu einem VPN.": (
        "The setting is preset or belongs to a VPN.", "Налаштування задав IT-відділ, або воно належить до VPN.", "Настройку задал IT-отдел, или она относится к VPN."),
    "{adresse} erreichbar: ja": ("{adresse} reachable: yes", "{adresse} доступний: так", "{adresse} доступен: да"),
    "{adresse} erreichbar: nein": ("{adresse} reachable: no", "{adresse} доступний: ні", "{adresse} доступен: нет"),
    "Diese Adresse kennt das Internet nicht (DNS).": (
        "The internet doesn't know this address (DNS).", "Інтернет не знає такої адреси (DNS).", "Интернет не знает такого адреса (DNS)."),
    "Prozessor insgesamt: {prozent} %": ("Processor in total: {prozent}%", "Процесор загалом: {prozent} %", "Процессор всего: {prozent} %"),
    "Kein Programm fällt auf.": ("No program stands out.", "Жодна програма не виділяється.", "Ни одна программа не выделяется."),
    "Am meisten braucht: {name} ({prozent} %)": (
        "Uses the most: {name} ({prozent}%)", "Найбільше забирає: {name} ({prozent} %)", "Больше всего забирает: {name} ({prozent} %)"),

    # ------------------------------------------------------------ Fenster (server.py, chat.html)
    "Sprache": ("Language", "Мова", "Язык"),
    "KI wird geladen …": ("The AI is loading …", "ШІ завантажується …", "ИИ загружается …"),
    "KI bereit. Sie läuft auf diesem Computer.": (
        "AI ready. It runs on this computer.", "ШІ готовий. Працює на цьому комп'ютері.", "ИИ готов. Работает на этом компьютере."),
    "Ohne KI. Ich achte auf Stichwörter.": ("Without AI. I look for keywords.", "Без ШІ. Я шукаю ключові слова.", "Без ИИ. Я ищу ключевые слова."),
    "Weitere Seiten": ("More pages", "Інші сторінки", "Другие страницы"),
    "Neu beginnen": ("Start over", "Почати знову", "Начать заново"),
    "Regeln": ("Rules", "Правила", "Правила"),
    "Was ist gespeichert?": ("What is stored?", "Що збережено?", "Что сохранено?"),
    "IT-Ansicht": ("IT view", "Для IT", "Для IT"),
    "Gespräch": ("Conversation", "Розмова", "Разговор"),
    "Deine Erlaubnisse": ("Your permissions", "Ваші дозволи", "Ваши разрешения"),
    "Noch hast du mir nichts erlaubt.": ("You haven't allowed me anything yet.", "Ви мені ще нічого не дозволили.", "Вы мне ещё ничего не разрешили."),
    "Diese Liste siehst nur du. Sie verschwindet, wenn du das Fenster schließt.": (
        "Only you can see this list. It disappears when you close the window.",
        "Цей список бачите лише ви. Він зникне, коли ви закриєте вікно.", "Этот список видите только вы. Он исчезнет, когда вы закроете окно."),
    "Du bist dran": ("Your turn", "Ваша черга", "Ваша очередь"),
    "Meine Regeln": ("My rules", "Мої правила", "Мои правила"),
    "Ich bin ein Programm, kein Mensch. Ganz oben steht, ob eine KI mitliest.": (
        "I am a program, not a person. At the very top it says whether an AI is reading along.",
        "Я програма, а не людина. Угорі написано, чи читає ваш текст ШІ.", "Я программа, а не человек. Вверху написано, читает ли ваш текст ИИ."),
    "Ich starte nur, wenn du mich öffnest.": ("I only start when you open me.", "Я запускаюся, лише коли ви мене відкриваєте.", "Я запускаюсь, только когда вы меня открываете."),
    "Vor jedem Blick und vor jeder Änderung frage ich: Darf ich? Nein ist immer in Ordnung.": (
        "Before every look and before every change I ask: May I? No is always fine.",
        "Перед кожним поглядом і перед кожною зміною я питаю: можна? Відповідь «ні» завжди нормальна.",
        "Перед каждым взглядом и перед каждым изменением я спрашиваю: можно? Ответ «нет» всегда нормален."),
    "Deine Dateien, E-Mails und Passwörter lese ich nicht. Deinen Bildschirm sehe ich nicht.": (
        "I don't read your files, emails or passwords. I don't see your screen.",
        "Ваших файлів, листів і паролів я не читаю. Вашого екрана я не бачу.", "Ваши файлы, письма и пароли я не читаю. Ваш экран я не вижу."),
    "Ich mache nur, was auf meiner Liste steht. Alles andere macht ein Mensch.": (
        "I only do what is on my list. A person does everything else.",
        "Я роблю лише те, що є в моєму списку. Усе інше робить людина.", "Я делаю только то, что есть в моём списке. Всё остальное делает человек."),
    "Die KI läuft auf diesem Computer, nicht in der Cloud. Sie liest unser Gespräch mit, aber keine Namen von Programmen, keine Zahlen und keine Einstellungen von deinem Computer.": (
        "The AI runs on this computer, not in the cloud. It reads our conversation, but no names of programs, no numbers and no settings from your computer.",
        "ШІ працює на цьому комп'ютері, а не в хмарі. Він читає нашу розмову, але не бачить назв програм, чисел і налаштувань вашого комп'ютера.",
        "ИИ работает на этом компьютере, а не в облаке. Он читает наш разговор, но не видит названий программ, чисел и настроек вашего компьютера."),
    "Steht „KI“ vor einem Satz, hat ihn die KI geschrieben. Sie kann sich irren. Erlauben kannst nur du etwas.": (
        "If a sentence starts with “AI”, the AI wrote it. It can be wrong. Only you can give permission.",
        "Якщо перед реченням стоїть «ШІ», його написав ШІ. Він може помилятися. Дозволяти щось можете лише ви.",
        "Если перед предложением стоит «ИИ», его написал ИИ. Он может ошибаться. Разрешать что-то можете только вы."),
    "Dein Text geht nur an die IT, und nur wenn du ihn abschickst. Im Internet ist er verschlüsselt. Ohne Internet steht er als QR-Code auf deinem Bildschirm.": (
        "Your text only goes to IT, and only if you send it. On the internet it is encrypted. Without the internet it is on your screen as a QR code.",
        "Ваш текст потрапляє лише в IT-відділ, і лише якщо ви його надішлете. В інтернеті він зашифрований. Без інтернету він з'являється QR-кодом на вашому екрані.",
        "Ваш текст попадает только в IT-отдел, и только если вы его отправите. В интернете он зашифрован. Без интернета он появляется QR-кодом на вашем экране."),
    "Ich arbeite ohne KI und ohne Cloud.": ("I work without AI and without the cloud.", "Я працюю без ШІ та без хмари.", "Я работаю без ИИ и без облака."),
    "Gespeichert werden nur dein Ticket, deine Sprache und die Verbindung zum Telefon der IT. Das Ticket kannst du ansehen und löschen. Nach {tage} Tagen lösche ich es, spätestens beim nächsten Öffnen. Auf dem Telefon der IT gilt dieselbe Frist.": (
        "Only your ticket, your language and the connection to IT's phone are stored. You can look at the ticket and delete it. After {tage} days I delete it, at the latest the next time I am opened. The same applies on IT's phone.",
        "Зберігаються лише ваша заявка, ваша мова і зв'язок із телефоном IT-відділу. Заявку можна переглянути й видалити. Через {tage} днів я її видаляю, щонайпізніше під час наступного відкриття. На телефоні IT-відділу діє той самий термін.",
        "Сохраняются только ваша заявка, ваш язык и связь с телефоном IT-отдела. Заявку можно посмотреть и удалить. Через {tage} дней я её удаляю, самое позднее при следующем открытии. На телефоне IT-отдела действует тот же срок."),
    "Ich führe keine Statistik darüber, wer wie oft Hilfe braucht.": (
        "I keep no statistics on who needs help how often.", "Я не веду статистики, хто і як часто потребує допомоги.", "Я не веду статистику, кому и как часто нужна помощь."),
    "Schließen": ("Close", "Закрити", "Закрыть"),
    "Sonst nur deine Sprache: {sprache}. Kein Gesprächsverlauf, kein Name, keine Statistik.": (
        "Otherwise only your language: {sprache}. No conversation history, no name, no statistics.",
        "Окрім цього, лише ваша мова: {sprache}. Ні історії розмов, ні імені, ні статистики.", "Кроме этого, только ваш язык: {sprache}. Ни истории разговоров, ни имени, ни статистики."),
    "Alles liegt in diesem Ordner: {ordner}. Wenn du mich nicht mehr brauchst, lösch ihn und das Symbol auf dem Desktop.": (
        "Everything is in this folder: {ordner}. If you no longer need me, delete it and the icon on the desktop.",
        "Усе лежить у цій папці: {ordner}. Якщо я вам більше не потрібен, видаліть її та значок на робочому столі.",
        "Всё лежит в этой папке: {ordner}. Если я вам больше не нужен, удалите её и значок на рабочем столе."),

    "Dazu die Verbindung zum Telefon der IT, damit Tickets dort ankommen.": (
        "Also the connection to IT's phone, so that tickets arrive there.",
        "А також зв'язок із телефоном IT-відділу, щоб заявки туди доходили.", "А также связь с телефоном IT-отдела, чтобы заявки туда доходили."),

    # chat.js und gemeinsam.js
    "Ticket {nummer} wird verschickt …": ("Sending ticket {nummer} …", "Надсилаю заявку {nummer} …", "Отправляю заявку {nummer} …"),
    "Ticket {nummer} ist noch nicht verschickt.": ("Ticket {nummer} is not sent yet.", "Заявку {nummer} ще не надіслано.", "Заявка {nummer} ещё не отправлена."),
    "Ticket {nummer} liegt in der IT-Ansicht.": ("Ticket {nummer} is in the IT view.", "Заявка {nummer} лежить у розділі «Для IT».", "Заявка {nummer} лежит в разделе «Для IT»."),
    "QR-Code zeigen": ("Show QR code", "Показати QR-код", "Показать QR-код"),
    "Ticket {nummer} als QR-Code": ("Ticket {nummer} as a QR code", "Заявка {nummer} у QR-коді", "Заявка {nummer} в QR-коде"),
    "Scanne ihn auf dem Telefon der IT mit der App „Tickets“. Das klappt auch ganz ohne Internet.": (
        "Scan it on IT's phone with the app “Tickets”. This works even without any internet.",
        "Відскануйте його на телефоні IT-відділу в застосунку «Tickets». Це працює навіть зовсім без інтернету.",
        "Отсканируйте его на телефоне IT-отдела в приложении «Tickets». Это работает даже совсем без интернета."),
    "Jede andere Handykamera zeigt das Ticket auch. Dann kannst du es per Nachricht weitergeben.": (
        "Any other phone camera shows the ticket too. Then you can pass it on in a message.",
        "Будь-яка інша камера телефону теж покаже заявку. Тоді її можна переслати повідомленням.",
        "Любая другая камера телефона тоже покажет заявку. Тогда её можно переслать сообщением."),
    "Im Code steht das ganze Ticket. Zeig ihn nur der IT.": (
        "The code contains the whole ticket. Show it only to IT.", "У коді вся заявка. Показуйте його лише IT-відділу.", "В коде вся заявка. Показывайте его только IT-отделу."),
    "Dieses Ticket hat die IT auch auf dem Telefon. Löschst du es hier, bleibt es dort.": (
        "IT also has this ticket on the phone. If you delete it here, it stays there.",
        "Ця заявка є і на телефоні IT-відділу. Якщо видалити її тут, там вона залишиться.", "Эта заявка есть и на телефоне IT-отдела. Если удалить её здесь, там она останется."),
    "Du": ("You", "Ви", "Вы"),
    "Bot": ("Bot", "Бот", "Бот"),
    "Ja": ("Yes", "Так", "Да"),
    "{zeit} Uhr": ("{zeit}", "{zeit}", "{zeit}"),
    "Ich bin noch dabei …": ("I'm still working on it …", "Я ще працюю …", "Я ещё работаю …"),
    "Was ist los?": ("What's wrong?", "Що сталося?", "Что случилось?"),
    "Schreib einfach, was nicht geht. Fehler sind egal.": (
        "Just write what doesn't work. Mistakes don't matter.", "Просто напишіть, що не працює. Помилки не важливі.", "Просто напишите, что не работает. Ошибки не важны."),
    "Abschicken": ("Send", "Надіслати", "Отправить"),
    "Oder drück einfach auf das, was nicht geht:": (
        "Or just press what doesn't work:", "Або просто натисніть на те, що не працює:", "Или просто нажмите на то, что не работает:"),
    "Ich denke nach …": ("I'm thinking …", "Я думаю …", "Я думаю …"),
    "Oder schreib mir einfach …": ("Or just write to me …", "Або просто напишіть мені …", "Или просто напишите мне …"),
    "Senden": ("Send", "Надіслати", "Отправить"),
    "KI": ("AI", "ШІ", "ИИ"),
    "Kurzfassung (KI)": ("Summary (AI)", "Коротко (ШІ)", "Кратко (ИИ)"),
    "Kurzfassung für die IT, von der KI (änderbar)": (
        "Summary for IT, by the AI (you can change it)", "Коротко для IT, від ШІ (можна змінити)", "Кратко для IT, от ИИ (можно изменить)"),
    "Meinst du Ja? Dann drück bitte auf den Knopf oder schreib nur „ja“.": (
        "Do you mean yes? Then please press the button or just type “yes”.",
        "Це «так»? Тоді натисніть кнопку або напишіть лише «так».", "Это «да»? Тогда нажмите кнопку или напишите только «да»."),
    "Gern, ab jetzt in dieser Sprache.": ("Sure, in this language from now on.", "Добре, відтепер цією мовою.", "Хорошо, теперь на этом языке."),
    "Darauf habe ich keine gute Antwort.": ("I don't have a good answer to that.", "На це в мене немає доброї відповіді.", "На это у меня нет хорошего ответа."),
    "Bis jetzt habe ich hier noch nichts gemacht.": ("So far I haven't done anything here.", "Поки що я тут нічого не зробив.", "Пока я здесь ничего не сделал."),
    "Das habe ich nicht verstanden. Drück bitte auf einen der Knöpfe.": (
        "I didn't understand that. Please press one of the buttons.", "Я цього не зрозумів. Натисніть, будь ласка, одну з кнопок.", "Я этого не понял. Нажмите, пожалуйста, одну из кнопок."),
    "Dein Passwort brauche ich nie. Schreib es bitte auch nicht hierher.": (
        "I never need your password. Please don't type it here either.", "Ваш пароль мені ніколи не потрібен. Не пишіть його й сюди, будь ласка.", "Ваш пароль мне никогда не нужен. Не пишите его и сюда, пожалуйста."),
    "Darf ich die alte Einstellung wiederherstellen?": ("May I restore the old setting?", "Можна повернути старе налаштування?", "Можно вернуть старую настройку?"),
    "{adresse} geht danach vielleicht wieder nicht auf.": (
        "{adresse} may stop opening again after that.", "Після цього {adresse} може знову не відкриватися.", "После этого {adresse} может снова не открываться."),
    "Die alte Einstellung wiederherstellen": ("Restore the old setting", "Повернути старе налаштування", "Вернуть старую настройку"),
    "In Ordnung. Ich lasse alles, wie es ist.": ("All right. I leave everything as it is.", "Гаразд. Залишаю все як є.", "Хорошо. Оставляю всё как есть."),
    "Einen Moment …": ("One moment …", "Хвилинку …", "Минутку …"),
    "Ich bin dabei …": ("I'm on it …", "Я працюю …", "Я работаю …"),
    "Deine Meldung (du kannst sie noch ändern)": (
        "Your message (you can still change it)", "Ваше повідомлення (його ще можна змінити)", "Ваше сообщение (его ещё можно изменить)"),
    "Wie erreicht dich die IT? Zum Beispiel Raum oder Telefon (freiwillig)": (
        "How can IT reach you? For example room or phone (optional)",
        "Як з вами зв'язатися? Кабінет або телефон (необов'язково)", "Как с вами связаться? Кабинет или телефон (необязательно)"),
    "Adresse, zum Beispiel www.verdi.de": ("Address, for example www.verdi.de", "Адреса, наприклад www.verdi.de", "Адрес, например www.verdi.de"),
    "Die Verbindung ist weg.": ("The connection is gone.", "Зв'язок утрачено.", "Связь потеряна."),
    "Schließ dieses Fenster und öffne „Darf ich“ noch einmal über das Symbol auf dem Desktop.": (
        "Close this window and open “Darf ich” again with the icon on the desktop.",
        "Закрийте це вікно й відкрийте «Darf ich» знову значком на робочому столі.", "Закройте это окно и откройте «Darf ich» снова значком на рабочем столе."),
    "Das hat nicht geklappt. Schließ „Darf ich“ und öffne es noch einmal.": (
        "That didn't work. Close “Darf ich” and open it again.", "Не вийшло. Закрийте «Darf ich» і відкрийте ще раз.", "Не получилось. Закройте «Darf ich» и откройте ещё раз."),
    "Das hier, Wort für Wort:": ("This, word for word:", "Ось це, слово в слово:", "Вот это, слово в слово:"),
    "Nichts. Es gibt kein Ticket.": ("Nothing. There is no ticket.", "Нічого. Заявок немає.", "Ничего. Заявок нет."),
    "Löschen": ("Delete", "Видалити", "Удалить"),
    "Ticket {nummer}": ("Ticket {nummer}", "Заявка {nummer}", "Заявка {nummer}"),
    "{zeit}, erledigt": ("{zeit}, done", "{zeit}, виконано", "{zeit}, выполнено"),
    "Meldung": ("Message", "Повідомлення", "Сообщение"),
    "Geprüft": ("Checked", "Перевірено", "Проверено"),
    "Grund": ("Reason", "Причина", "Причина"),
    "Vorschlag": ("Suggestion", "Порада", "Совет"),
    "Kontakt": ("Contact", "Контакт", "Контакт"),

    # ------------------------------------------------------------ Einrichten (einrichten.py, anfang.py)
    "Darf ich mich einrichten?": ("May I set myself up?", "Можна мені встановитися?", "Можно мне установиться?"),
    "Ich lege mich in einen eigenen Ordner: {ordner}": (
        "I put myself into a folder of my own: {ordner}", "Я покладу себе в окрему папку: {ordner}", "Я положу себя в отдельную папку: {ordner}"),
    "Auf deinen Desktop kommt ein Symbol: „{name}“.": (
        "Your desktop gets one icon: “{name}”.", "На робочому столі з'явиться один значок: «{name}».", "На рабочем столе появится один значок: «{name}»."),
    "Die allererste Fassung räume ich weg, ihre Tickets nehme ich mit.": (
        "I clear away the very first version and keep its tickets.", "Найпершу версію я приберу, її заявки заберу із собою.", "Самую первую версию я уберу, её заявки заберу с собой."),
    "Sonst ändere ich nichts. Internet und Administrator-Rechte brauche ich dafür nicht.": (
        "I change nothing else. I don't need the internet or administrator rights for this.",
        "Більше я нічого не змінюю. Інтернет і права адміністратора для цього не потрібні.", "Больше я ничего не меняю. Интернет и права администратора для этого не нужны."),
    "Darf ich mich erneuern?": ("May I update myself?", "Можна мені оновитися?", "Можно мне обновиться?"),
    "In {ordner} liegt eine andere Fassung von mir. Ich ersetze sie durch diese.": (
        "There is a different version of me in {ordner}. I replace it with this one.",
        "У {ordner} лежить інша моя версія. Я заміню її на цю.", "В {ordner} лежит другая моя версия. Я заменю её на эту."),
    "Deine Tickets bleiben. Die andere Fassung hebe ich auf, im Ordner „programm-alt“ mit dem Datum.": (
        "Your tickets stay. I keep the other version in the folder “programm-alt” with the date.",
        "Ваші заявки залишаться. Іншу версію я збережу в папці «programm-alt» з датою.", "Ваши заявки останутся. Другую версию я сохраню в папке «programm-alt» с датой."),
    "Bei „Nein“ ändere ich nichts und öffne mich so, wie ich bin.": (
        "If you press “No”, I change nothing and open as I am.", "Якщо «Ні», я нічого не змінюю і відкриваюся як є.", "Если «Нет», я ничего не меняю и открываюсь как есть."),
    "Darf ich mein Symbol auf deinen Desktop legen?": (
        "May I put my icon on your desktop?", "Можна покласти мій значок на ваш робочий стіл?", "Можно положить мой значок на ваш рабочий стол?"),
    "Bei „Nein“ öffne ich mich ohne Symbol.": ("If you press “No”, I open without an icon.", "Якщо «Ні», я відкриюся без значка.", "Если «Нет», я откроюсь без значка."),
    "Ab jetzt findest du mich auf deinem Desktop: „{name}“.": (
        "From now on you find me on your desktop: “{name}”.", "Відтепер я на вашому робочому столі: «{name}».", "Теперь я на вашем рабочем столе: «{name}»."),
    "Ein Symbol auf dem Desktop hat Windows nicht erlaubt. Öffne mich einfach wieder mit dieser Datei.": (
        "Windows did not allow an icon on the desktop. Just open me again with this file.",
        "Windows не дозволила створити значок на робочому столі. Просто відкривайте мене цим файлом.", "Windows не разрешила создать значок на рабочем столе. Просто открывайте меня этим файлом."),
    "Ich öffne mich …": ("I'm opening …", "Я відкриваюся …", "Я открываюсь …"),
    "Ich richte mich ein …": ("I'm setting myself up …", "Я встановлююся …", "Я устанавливаюсь …"),
    "Bin ich noch offen?": ("Am I still open?", "Я ще відкритий?", "Я ещё открыт?"),
    "Etwas benutzt meinen Ordner noch. Schließ das andere Fenster von „Darf ich“ und alles, was in {ordner} offen ist. Dann drück auf „Noch einmal“.": (
        "Something is still using my folder. Close the other “Darf ich” window and everything that is open in {ordner}. Then press “Try again”.",
        "Щось іще користується моєю папкою. Закрийте інше вікно «Darf ich» і все, що відкрито в {ordner}. Потім натисніть «Ще раз».",
        "Что-то ещё пользуется моей папкой. Закройте другое окно «Darf ich» и всё, что открыто в {ordner}. Потом нажмите «Ещё раз»."),
    "Noch einmal": ("Try again", "Ще раз", "Ещё раз"),
    "Abbrechen": ("Cancel", "Скасувати", "Отмена"),
    "Diese Datei ist beschädigt.": ("This file is damaged.", "Цей файл пошкоджено.", "Этот файл повреждён."),
    "Lade sie bitte noch einmal herunter.": ("Please download it again.", "Завантажте його, будь ласка, ще раз.", "Скачайте его, пожалуйста, ещё раз."),
    "Das hat nicht geklappt.": ("That didn't work.", "Не вийшло.", "Не получилось."),
    "Ich brauche ein anderes Python.": ("I need a different Python.", "Мені потрібен інший Python.", "Мне нужен другой Python."),
    "Hier läuft Python {fassung} für {art}.": ("This is Python {fassung} for {art}.", "Тут працює Python {fassung} для {art}.", "Здесь работает Python {fassung} для {art}."),
    "Nötig ist Python 3.10 oder neuer für Windows, 64 Bit. Du bekommst es auf python.org.": (
        "Python 3.10 or newer for Windows, 64-bit, is required. You can get it at python.org.",
        "Потрібен Python 3.10 або новіший для Windows, 64 біти. Його можна взяти на python.org.", "Нужен Python 3.10 или новее для Windows, 64 бита. Его можно взять на python.org."),
    "Bitte ohne Administrator-Rechte.": ("Without administrator rights, please.", "Без прав адміністратора, будь ласка.", "Без прав администратора, пожалуйста."),
    "Ich brauche diese Rechte nicht, und ich soll sie auch nicht haben.": (
        "I don't need these rights, and I shouldn't have them.", "Мені ці права не потрібні, і я не повинен їх мати.", "Мне эти права не нужны, и у меня их быть не должно."),
    "Öffne mich mit einem normalen Doppelklick.": ("Open me with a normal double-click.", "Відкрийте мене звичайним подвійним клацанням.", "Откройте меня обычным двойным щелчком."),
    "Das Programm ist gleich wieder ausgegangen.": ("The program closed again right away.", "Програма одразу ж закрилася.", "Программа сразу же закрылась."),
    "Zum Reparieren öffne einmal diese Datei: {datei}": (
        "To repair it, open this file once: {datei}", "Щоб полагодити, відкрийте один раз цей файл: {datei}", "Чтобы починить, откройте один раз этот файл: {datei}"),
}

# Тексты для chat.js: там стоит только имя слева
WORTE = {
    "laedt": "KI wird geladen …",
    "bereit": "KI bereit. Sie läuft auf diesem Computer.",
    "fehlt": "Ohne KI. Ich achte auf Stichwörter.",
    "du": "Du",
    "bot": "Bot",
    "ki": "KI",
    "ja": "Ja",
    "nein": "Nein",
    "uhr": "{zeit} Uhr",
    "nochDabei": "Ich bin noch dabei …",
    "wasIstLos": "Was ist los?",
    "schreib": "Schreib einfach, was nicht geht. Fehler sind egal.",
    "abschicken": "Abschicken",
    "oder": "Oder drück einfach auf das, was nicht geht:",
    "denke": "Ich denke nach …",
    "oderSchreib": "Oder schreib mir einfach …",
    "senden": "Senden",
    "moment": "Einen Moment …",
    "dabei": "Ich bin dabei …",
    "feldMeldung": "Deine Meldung (du kannst sie noch ändern)",
    "feldKurz": "Kurzfassung für die IT, von der KI (änderbar)",
    "feldKontakt": "Wie erreicht dich die IT? Zum Beispiel Raum oder Telefon (freiwillig)",
    "feldAdresse": "Adresse, zum Beispiel www.verdi.de",
    "getrennt": "Die Verbindung ist weg.",
    "neuOeffnen": "Schließ dieses Fenster und öffne „Darf ich“ noch einmal über das Symbol auf dem Desktop.",
    "fehler": "Das hat nicht geklappt. Schließ „Darf ich“ und öffne es noch einmal.",
    "wortFuerWort": "Das hier, Wort für Wort:",
    "nichts": "Nichts. Es gibt kein Ticket.",
    "loeschen": "Löschen",
    "ticket": "Ticket {nummer}",
    "erledigt": "{zeit}, erledigt",
    "meldung": "Meldung",
    "kurz": "Kurzfassung (KI)",
    "geprueft": "Geprüft",
    "grund": "Grund",
    "vorschlag": "Vorschlag",
    "kontakt": "Kontakt",
    "schliessen": "Schließen",
    "postNeu": "Ticket {nummer} wird verschickt …",
    "postWartet": "Ticket {nummer} ist noch nicht verschickt.",
    "postHier": "Ticket {nummer} liegt in der IT-Ansicht.",
    "codeKnopf": "QR-Code zeigen",
    "codeTitel": "Ticket {nummer} als QR-Code",
    "codeApp": "Scanne ihn auf dem Telefon der IT mit der App „Tickets“. Das klappt auch ganz ohne Internet.",
    "codeKamera": "Jede andere Handykamera zeigt das Ticket auch. Dann kannst du es per Nachricht weitergeben.",
    "codeWarnung": "Im Code steht das ganze Ticket. Zeig ihn nur der IT.",
    "aufTelefon": "Dieses Ticket hat die IT auch auf dem Telefon. Löschst du es hier, bleibt es dort.",
}
