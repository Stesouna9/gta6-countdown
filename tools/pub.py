from pathlib import Path
#!/usr/bin/env python3
"""Pages d'acquisition automatiques (à lancer APRÈS prerender.py) :
   sortie/<pays>.html   heure de sortie par pays, dans la langue du pays
   q/<slug>.html        questions longue traîne (fr, en)
   prix.html, en/prix.html   comparateur de prix
   aujourdhui.html, en/today.html   article quotidien J-n (NewsArticle)
   sitemap.xml (ajout), sitemap-images.xml, robots.txt (ajout), feed.xml (hub WebSub + article du jour)
Les pages réutilisent l'habillage rendu (nav, pied) via <base href>."""
import datetime, glob, html, json, os, re, zoneinfo
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from version import ver

BASE = "https://gtavifrance.com/"
SORTIE = datetime.datetime(2026, 11, 19, 0, 0, tzinfo=zoneinfo.ZoneInfo("Europe/Paris"))
TODAY = datetime.date.today()
J = (SORTIE.date() - TODAY).days
e = lambda x: html.escape(x or "", quote=True)

# ------------------------------------------------------------------ textes
T = {
 "fr": dict(h1="GTA 6 : heure de sortie en {p}", kick="{p} · 19 novembre 2026",
   intro="À quelle heure GTA 6 sera jouable en {p}, selon les deux scénarios possibles, et ce qui est confirmé.",
   a="Confirmé : déblocage à minuit, heure locale", a_i="Rockstar l'a précisé sur sa page d'aide le 3 novembre : le jeu se débloque à minuit dans chaque fuseau horaire, la Nouvelle-Zélande en premier.",
   b="Pour comparer : minuit à Paris chez toi", b_i="Le compte à rebours de ce site suit minuit, heure de Paris. Chez toi, ce moment correspond à :",
   pre="Préchargement", pre_v="Ouvert depuis le 10 novembre 2026 en numérique (précommande requise), environ 212 Go.",
   plat="Plateformes", plat_v="PlayStation 5, PS5 Pro, Xbox Series X et S. Pas de version PC au lancement.",
   prix="Prix", nc="Faits vérifiés : minuit heure locale (Rockstar, 3 novembre) et environ 212 Go à télécharger.",
   q1="À quelle heure sort GTA 6 en {p} ?", r1="Le jeudi 19 novembre 2026 à 00:00, heure locale de {p}, comme l'a indiqué Rockstar. Pour comparer, minuit à Paris correspond chez toi au {b}.",
   q2="Peut-on précharger GTA 6 en {p} ?", r2="Oui, le préchargement numérique est ouvert depuis le 10 novembre 2026 sur PS5 et Xbox Series, avec une précommande. Il pèse environ 212 Go.",
   q3="GTA 6 sort-il sur PC en {p} ?", r3="Non, pas au lancement. Rockstar n'a donné aucune date pour la version PC.",
   tz="Voir les 21 fuseaux", cal="Ajouter au calendrier", buy="Acheter le jeu", verif="Faits vérifiés le", src="Source : Rockstar Games"),
 "en": dict(h1="GTA 6 release time in {p}", kick="{p} · November 19, 2026",
   intro="What time GTA 6 unlocks in {p} under the two possible scenarios, plus everything confirmed so far.",
   a="Confirmed: unlock at midnight, local time", a_i="Rockstar said so on its support page on November 3: the game unlocks at midnight in each time zone, New Zealand first.",
   b="For comparison: midnight in Paris, your time", b_i="This site's countdown follows midnight Paris time. Where you are, that moment is:",
   pre="Preload", pre_v="Open since November 10, 2026 for digital copies (pre-order required), about 212 GB.",
   plat="Platforms", plat_v="PlayStation 5, PS5 Pro, Xbox Series X and S. No PC version at launch.",
   prix="Price", nc="Verified: midnight local time (Rockstar, November 3) and about 212 GB to download.",
   q1="What time does GTA 6 come out in {p}?", r1="Thursday, November 19, 2026 at 00:00 local time in {p}, as Rockstar has stated. For comparison, midnight in Paris is {b} for you.",
   q2="Can I preload GTA 6 in {p}?", r2="Yes, digital preload has been open since November 10, 2026 on PS5 and Xbox Series with a pre-order. It is about 212 GB.",
   q3="Is GTA 6 coming to PC in {p}?", r3="Not at launch. Rockstar has given no date for the PC version.",
   tz="See all 21 time zones", cal="Add to calendar", buy="Buy the game", verif="Facts checked on", src="Source: Rockstar Games"),
 "es": dict(h1="GTA 6: hora de lanzamiento en {p}", kick="{p} · 19 de noviembre de 2026",
   intro="A qué hora se desbloquea GTA 6 en {p} según los dos escenarios posibles, y todo lo confirmado.",
   a="Confirmado: desbloqueo a medianoche, hora local", a_i="Rockstar lo dijo en su página de soporte el 3 de noviembre: el juego se desbloquea a la medianoche en cada zona horaria, primero en Nueva Zelanda.",
   b="A modo de comparación: medianoche en París, tu hora.", b_i="La cuenta regresiva de este sitio sigue a la medianoche, hora de París. Donde estés, ese momento es:",
   pre="Precarga", pre_v="Abierto desde el 10 de noviembre de 2026 para copias digitales (se requiere reserva previa), aproximadamente 212 GB.",
   plat="Plataformas", plat_v="PlayStation 5, PS5 Pro, Xbox Series X y S. Sin versión para PC en el lanzamiento.",
   prix="Precio", nc="Verificado: medianoche hora local (Rockstar, 3 de noviembre) y unos 212 GB para descargar.",
   q1="¿A qué hora sale GTA 6 en {p}?", r1="Jueves 19 de noviembre de 2026 a las 00:00 hora local en {p}, tal y como ha afirmado Rockstar. En comparación, la medianoche en París es {b} para ti.",
   q2="¿Se puede precargar GTA 6 en {p}?", r2="Sí, la precarga digital está abierta desde el 10 de noviembre de 2026 en PS5 y Xbox Series con reserva. Son unos 212 GB.",
   q3="¿GTA 6 sale en PC en {p}?", r3="No en el lanzamiento. Rockstar no ha dado fecha para la versión de PC.",
   tz="Ver las 21 zonas horarias", cal="Añadir al calendario", buy="Comprar el juego", verif="Datos verificados el", src="Fuente: Rockstar Games"),
 "pt": dict(h1="GTA 6: horário de lançamento no {p}", kick="{p} · 19 de novembro de 2026",
   intro="A que horas GTA 6 desbloqueia no {p} nos dois cenários possíveis, e tudo o que já está confirmado.",
   a="Confirmado: desbloqueio à meia-noite, horário local", a_i="A Rockstar disse isso em sua página de suporte em 3 de novembro: o jogo é desbloqueado à meia-noite em cada fuso horário, primeiro na Nova Zelândia.",
   b="Para efeito de comparação: meia-noite em Paris, seu horário", b_i="A contagem regressiva deste site segue a meia-noite, horário de Paris. Onde você está, esse momento é:",
   pre="Pré-carregamento", pre_v="Aberto desde 10 de novembro de 2026 para cópias digitais (é necessária pré-encomenda), cerca de 212 GB.",
   plat="Plataformas", plat_v="PlayStation 5, PS5 Pro, Xbox Series X e S. Sem versão para PC no lançamento.",
   prix="Preço", nc="Verificado: meia-noite no horário local (Rockstar, 3 de novembro) e cerca de 212 GB para download.",
   q1="Que horas GTA 6 sai no {p}?", r1="Quinta-feira, 19 de novembro de 2026 às 00h00 horário local em {p}, conforme declarado pela Rockstar. Para efeito de comparação, meia-noite em Paris é {b} para você.",
   q2="Dá para pré-carregar GTA 6 no {p}?", r2="Sim, o pré-carregamento digital está aberto desde 10 de novembro de 2026 no PS5 e Xbox Series com pré-encomenda. São cerca de 212 GB.",
   q3="GTA 6 sai no PC no {p}?", r3="Não no lançamento. A Rockstar não deu data para a versão de PC.",
   tz="Ver os 21 fusos horários", cal="Adicionar ao calendário", buy="Comprar o jogo", verif="Fatos verificados em", src="Fonte: Rockstar Games"),
 "de": dict(h1="GTA 6: Release-Uhrzeit in {p}", kick="{p} · 19. November 2026",
   intro="Um wie viel Uhr GTA 6 in {p} freigeschaltet wird, in beiden möglichen Szenarien, plus alles Bestätigte.",
   a="Bestätigt: Entsperrung um Mitternacht Ortszeit", a_i="Rockstar gab dies am 3. November auf seiner Support-Seite bekannt: Das Spiel wird in jeder Zeitzone um Mitternacht freigeschaltet, zuerst in Neuseeland.",
   b="Zum Vergleich: Mitternacht in Paris, Ihre Zeit", b_i="Der Countdown dieser Website folgt Mitternacht Pariser Zeit. Wo Sie sind, ist dieser Moment:",
   pre="Preload", pre_v="Seit 10. November 2026 für digitale Kopien geöffnet (Vorbestellung erforderlich), ca. 212 GB.",
   plat="Plattformen", plat_v="PlayStation 5, PS5 Pro, Xbox Series X und S. Keine PC-Version zum Start.",
   prix="Preis", nc="Verifiziert: Mitternacht Ortszeit (Rockstar, 3. November) und etwa 212 GB zum Herunterladen.",
   q1="Um wie viel Uhr erscheint GTA 6 in {p}?", r1="Donnerstag, 19. November 2026 um 00:00 Uhr Ortszeit in {p}, wie Rockstar mitgeteilt hat. Zum Vergleich: Mitternacht in Paris ist {b} für Sie.",
   q2="Kann man GTA 6 in {p} vorladen?", r2="Ja, der digitale Preload ist seit dem 10. November 2026 auf PS5 und Xbox Series mit Vorbestellung möglich. Es sind etwa 212 GB.",
   q3="Kommt GTA 6 in {p} für PC?", r3="Nicht zum Start. Rockstar hat keinen Termin für die PC-Version genannt.",
   tz="Alle 21 Zeitzonen", cal="Zum Kalender hinzufügen", buy="Spiel kaufen", verif="Fakten geprüft am", src="Quelle: Rockstar Games"),
 "it": dict(h1="GTA 6: orario di uscita in {p}", kick="{p} · 19 novembre 2026",
   intro="A che ora si sblocca GTA 6 in {p} nei due scenari possibili, e tutto ciò che è confermato.",
   a="Confermato: sblocco a mezzanotte, ora locale", a_i="Rockstar lo ha detto sulla sua pagina di supporto il 3 novembre: il gioco si sblocca a mezzanotte in ogni fuso orario, in Nuova Zelanda per primo.",
   b="Per fare un confronto: mezzanotte a Parigi, la tua ora", b_i="Il conto alla rovescia di questo sito segue la mezzanotte, ora di Parigi. Dove sei, quel momento è:",
   pre="Precaricamento", pre_v="Aperto dal 10 novembre 2026 per le copie digitali (è richiesto il preordine), circa 212 GB.",
   plat="Piattaforme", plat_v="PlayStation 5, PS5 Pro, Xbox Series X e S. Nessuna versione PC al lancio.",
   prix="Prezzo", nc="Verificato: mezzanotte ora locale (Rockstar, 3 novembre) e circa 212 GB da scaricare.",
   q1="A che ora esce GTA 6 in {p}?", r1="Giovedì 19 novembre 2026 alle 00:00 ora locale in {p}, come affermato da Rockstar. Per fare un confronto, mezzanotte a Parigi è {b} per te.",
   q2="Si può precaricare GTA 6 in {p}?", r2="Sì, il precaricamento digitale è aperto dal 10 novembre 2026 su PS5 e Xbox Series con un preordine. Si tratta di circa 212 GB.",
   q3="GTA 6 esce su PC in {p}?", r3="Non al lancio. Rockstar non ha dato date per la versione PC.",
   tz="Vedi i 21 fusi orari", cal="Aggiungi al calendario", buy="Compra il gioco", verif="Fatti verificati il", src="Fonte: Rockstar Games"),
 "ja": dict(h1="GTA6 {p}での発売時刻", kick="{p} · 2026年11月19日",
   intro="{p}でGTA6が遊べるようになる時刻を、考えられる2つのシナリオで整理。確定情報もまとめました。",
   a="確認済み: 現地時間の深夜にロックを解除します", a_i="ロックスターは11月3日、サポートページでそう述べた。ゲームは各タイムゾーンの真夜中にロック解除され、最初はニュージーランドだった。",
   b="比較のために：パリの真夜中、あなたの時間", b_i="このサイトのカウントダウンはパリ時間の深夜に続きます。あなたがいる場所、その瞬間は次のとおりです。",
   pre="事前ダウンロード", pre_v="2026 年 11 月 10 日からデジタル コピー (事前注文が必要) が開始されます (約 212 GB)。",
   plat="対応機種", plat_v="PlayStation 5、PS5 Pro、Xbox Series X|S。発売時にPC版はありません。",
   prix="価格", nc="検証済み: 現地時間深夜 (ロックスター、11 月 3 日)、ダウンロードには約 212 GB。",
   q1="GTA6は{p}では何時に発売されますか？", r1="ロックスターが述べたように、2026年11月19日木曜日、{p}現地時間00:00。ちなみに、パリの深夜は {b} です。",
   q2="{p}でGTA6の事前ダウンロードはできますか？", r2="はい、デジタル プリロードは 2026 年 11 月 10 日から PS5 および Xbox シリーズで予約注文を受け付けています。約212GBです。",
   q3="GTA6は{p}でPC版が出ますか？", r3="発売時にはありません。PC版の日程はRockstarから発表されていません。",
   tz="21都市の時刻を見る", cal="カレンダーに追加", buy="ゲームを買う", verif="事実確認日", src="出典：Rockstar Games"),
 "zh": dict(h1="GTA6 {p}发售时间", kick="{p} · 2026年11月19日",
   intro="按两种可能的方案，看看GTA6在{p}几点解锁，以及目前已确认的全部信息。",
   a="已确认：当地时间午夜解锁", a_i="Rockstar 11 月 3 日在其支持页面上如此表示：游戏在各个时区的午夜解锁，首先是新西兰。",
   b="作为比较：巴黎的午夜，你的时间", b_i="该网站的倒计时遵循巴黎时间午夜。无论你在哪里，那一刻就是：",
   pre="预载", pre_v="自 2026 年 11 月 10 日起开放数字副本（需要预订），约 212 GB。",
   plat="平台", plat_v="PlayStation 5、PS5 Pro、Xbox Series X|S。首发没有PC版。",
   prix="价格", nc="已验证：当地时间午夜（Rockstar，11 月 3 日），下载量约为 212 GB。",
   q1="GTA6在{p}几点发售？", r1="正如 Rockstar 所说，{p} 当地时间 2026 年 11 月 19 日星期四 00:00。相比之下，巴黎的午夜对您来说是 {b}。",
   q2="在{p}可以预载GTA6吗？", r2="是的，自 2026 年 11 月 10 日起，数字预载已在 PS5 和 Xbox 系列上开放预订。大约是212GB。",
   q3="GTA6在{p}有PC版吗？", r3="首发没有。Rockstar尚未公布PC版日期。",
   tz="查看21个时区", cal="添加到日历", buy="购买游戏", verif="事实核查日期", src="来源：Rockstar Games"),
 "tw": dict(h1="GTA6 {p}發售時間", kick="{p} · 2026年11月19日",
   intro="依兩種可能方案，看看GTA6在{p}幾點解鎖，以及目前已確認的全部資訊。",
   a="已確認：當地時間午夜解鎖", a_i="Rockstar 11 月 3 日在其支援頁面上如此表示：遊戲在各個時區的午夜解鎖，首先是紐西蘭。",
   b="作為比較：巴黎的午夜，你的時間", b_i="該網站的倒數計時遵循巴黎時間午夜。無論你在哪裡，那一刻就是：",
   pre="預載", pre_v="自 2026 年 11 月 10 日起開放數位副本（需預約），約 212 GB。",
   plat="平台", plat_v="PlayStation 5、PS5 Pro、Xbox Series X|S。首發沒有PC版。",
   prix="價格", nc="已驗證：當地時間午夜（Rockstar，11 月 3 日），下載量約 212 GB。",
   q1="GTA6在{p}幾點發售？", r1="正如 Rockstar 所說，{p} 當地時間 2026 年 11 月 19 日星期四 00:00。相比之下，巴黎的午夜對您來說是 {b}。",
   q2="在{p}可以預載GTA6嗎？", r2="是的，自 2026 年 11 月 10 日起，數位預載已在 PS5 和 Xbox 系列上開放預訂。大約是212GB。",
   q3="GTA6在{p}有PC版嗎？", r3="首發沒有。Rockstar尚未公布PC版日期。",
   tz="查看21個時區", cal="加入行事曆", buy="購買遊戲", verif="事實查核日期", src="來源：Rockstar Games"),
 "ar": dict(h1="GTA 6: موعد الإصدار في {p}", kick="{p} · 19 نوفمبر 2026",
   intro="في أي ساعة تُفتح GTA 6 في {p} وفق السيناريوهين المحتملين، مع كل ما تم تأكيده.",
   a="تم التأكيد: فتح القفل عند منتصف الليل بالتوقيت المحلي", a_i="قالت Rockstar ذلك على صفحة الدعم الخاصة بها في 3 نوفمبر: يتم فتح اللعبة عند منتصف الليل في كل منطقة زمنية، في نيوزيلندا أولاً.",
   b="للمقارنة: منتصف الليل في باريس، وقتك", b_i="العد التنازلي لهذا الموقع يتبع منتصف الليل بتوقيت باريس. أين أنت، تلك اللحظة هي:",
   pre="التحميل المسبق", pre_v="مفتوح منذ 10 نوفمبر 2026 للنسخ الرقمية (الطلب المسبق مطلوب)، حوالي 212 جيجابايت.",
   plat="المنصات", plat_v="PlayStation 5 وPS5 Pro وXbox Series X|S. لا نسخة PC عند الإطلاق.",
   prix="السعر", nc="تم التحقق: منتصف الليل بالتوقيت المحلي (Rockstar، 3 نوفمبر) وحوالي 212 جيجابايت للتنزيل.",
   q1="في أي ساعة تصدر GTA 6 في {p}؟", r1="الخميس 19 نوفمبر 2026 الساعة 00:00 بالتوقيت المحلي في {p}، كما ذكرت Rockstar. للمقارنة، منتصف الليل في باريس هو {b} بالنسبة لك.",
   q2="هل يمكن التحميل المسبق لـ GTA 6 في {p}؟", r2="نعم، لقد تم فتح التحميل الرقمي المسبق منذ 10 نوفمبر 2026 على أجهزة PS5 وXbox Series مع طلب مسبق. تبلغ مساحتها حوالي 212 جيجابايت.",
   q3="هل تصدر GTA 6 على PC في {p}؟", r3="ليس عند الإطلاق. لم تحدد Rockstar أي موعد لنسخة PC.",
   tz="عرض 21 منطقة زمنية", cal="إضافة إلى التقويم", buy="شراء اللعبة", verif="تم التحقق من المعلومات في", src="المصدر: Rockstar Games"),
 "hi": dict(h1="GTA 6: {p} में रिलीज़ का समय", kick="{p} · 19 नवंबर 2026",
   intro="दो संभावित परिदृश्यों के अनुसार {p} में GTA 6 किस समय अनलॉक होगा, और अब तक की सभी पुष्ट जानकारी।",
   a="पुष्टि की गई: स्थानीय समयानुसार आधी रात को अनलॉक करें", a_i="रॉकस्टार ने 3 नवंबर को अपने समर्थन पृष्ठ पर ऐसा कहा: खेल प्रत्येक समय क्षेत्र में आधी रात को अनलॉक होता है, पहले न्यूजीलैंड में।",
   b="तुलना के लिए: पेरिस में आधी रात, आपका समय", b_i="इस साइट की उलटी गिनती आधी रात के पेरिस समय के अनुसार होती है। आप जहां हैं, वह क्षण है:",
   pre="प्रीलोड", pre_v="डिजिटल प्रतियों (प्री-ऑर्डर आवश्यक) के लिए 10 नवंबर 2026 से खुला, लगभग 212 जीबी।",
   plat="प्लेटफ़ॉर्म", plat_v="PlayStation 5, PS5 Pro, Xbox Series X और S। लॉन्च पर PC संस्करण नहीं।",
   prix="कीमत", nc="सत्यापित: मध्यरात्रि स्थानीय समय (रॉकस्टार, 3 नवंबर) और डाउनलोड करने के लिए लगभग 212 जीबी।",
   q1="{p} में GTA 6 किस समय रिलीज़ होगा?", r1="गुरुवार, 19 नवंबर, 2026 को {p} में स्थानीय समयानुसार 00:00 बजे, जैसा कि रॉकस्टार ने कहा है। तुलना के लिए, पेरिस में आधी रात आपके लिए {b} है।",
   q2="क्या {p} में GTA 6 प्रीलोड कर सकते हैं?", r2="हां, प्री-ऑर्डर के साथ PS5 और Xbox सीरीज पर डिजिटल प्रीलोड 10 नवंबर, 2026 से खुला है। यह लगभग 212 जीबी है।",
   q3="क्या {p} में GTA 6 PC पर आएगा?", r3="लॉन्च पर नहीं। Rockstar ने PC संस्करण की कोई तारीख नहीं दी है।",
   tz="सभी 21 टाइम ज़ोन देखें", cal="कैलेंडर में जोड़ें", buy="गेम खरीदें", verif="तथ्य जांचे गए", src="स्रोत: Rockstar Games"),
 "ru": dict(h1="GTA 6: время выхода в {p}", kick="{p} · 19 ноября 2026",
   intro="Во сколько GTA 6 откроется в {p} по двум возможным сценариям, и всё, что уже подтверждено.",
   a="Подтверждено: разблокировка в полночь по местному времени.", a_i="Rockstar заявила об этом на своей странице поддержки 3 ноября: игра разблокируется в полночь в каждом часовом поясе, в первую очередь в Новой Зеландии.",
   b="Для сравнения: полночь в Париже, ваше время.", b_i="Обратный отсчет на этом сайте следует за полночью по парижскому времени. Где вы находитесь, этот момент:",
   pre="Предзагрузка", pre_v="Открыт с 10 ноября 2026 г. для цифровых копий (требуется предзаказ), объёмом около 212 ГБ.",
   plat="Платформы", plat_v="PlayStation 5, PS5 Pro, Xbox Series X и S. Версии для ПК на старте нет.",
   prix="Цена", nc="Проверено: полночь по местному времени (Rockstar, 3 ноября) и около 212 ГБ для загрузки.",
   q1="Во сколько выходит GTA 6 в {p}?", r1="Четверг, 19 ноября 2026 года, в 00:00 по местному времени в {p}, как заявила Rockstar. Для сравнения, полночь в Париже для вас — {b}.",
   q2="Можно ли предзагрузить GTA 6 в {p}?", r2="Да, цифровая предварительная загрузка открыта с 10 ноября 2026 года на PS5 и Xbox Series по предварительному заказу. Это около 212 ГБ.",
   q3="Выйдет ли GTA 6 на ПК в {p}?", r3="Не на старте. Rockstar не назвала дату версии для ПК.",
   tz="Все 21 часовой пояс", cal="Добавить в календарь", buy="Купить игру", verif="Факты проверены", src="Источник: Rockstar Games"),
 "ko": dict(h1="GTA 6 {p} 출시 시간", kick="{p} · 2026년 11월 19일",
   intro="두 가지 가능한 시나리오에 따라 {p}에서 GTA 6가 몇 시에 해금되는지, 그리고 확정된 정보를 정리했습니다.",
   a="확인됨: 현지 시간 자정에 잠금 해제됨", a_i="Rockstar는 11월 3일 지원 페이지에서 이렇게 밝혔습니다. 게임은 뉴질랜드 각 시간대의 자정에 먼저 잠금 해제됩니다.",
   b="비교를 위해: 파리의 자정, 당신의 시간", b_i="이 사이트의 카운트다운은 파리 시간 자정을 따릅니다. 당신이 있는 곳의 순간은 다음과 같습니다.",
   pre="사전 다운로드", pre_v="2026년 11월 10일부터 디지털 사본용으로 오픈(사전 주문 필요), 약 212GB.",
   plat="플랫폼", plat_v="PlayStation 5, PS5 Pro, Xbox Series X|S. 출시 시 PC판은 없습니다.",
   prix="가격", nc="확인됨: 현지 시간 자정(Rockstar, 11월 3일), 다운로드 용량 약 212GB.",
   q1="GTA 6는 {p}에서 몇 시에 출시되나요?", r1="Rockstar가 명시한 대로 2026년 11월 19일 목요일 00:00(현지 시간) {p}에 발표되었습니다. 비교해 보면 파리의 자정은 {b}입니다.",
   q2="{p}에서 GTA 6 사전 다운로드가 가능한가요?", r2="예, 디지털 사전 다운로드는 2026년 11월 10일부터 PS5 및 Xbox 시리즈에서 사전 주문을 통해 진행되었습니다. 약 212GB입니다.",
   q3="GTA 6는 {p}에서 PC로 나오나요?", r3="출시 시에는 아닙니다. Rockstar는 PC판 일정을 밝히지 않았습니다.",
   tz="21개 시간대 보기", cal="캘린더에 추가", buy="게임 구매", verif="사실 확인일", src="출처: Rockstar Games"),
 "tr": dict(h1="GTA 6: {p} çıkış saati", kick="{p} · 19 Kasım 2026",
   intro="GTA 6'nın {p} için iki olası senaryoda saat kaçta açılacağı ve şu ana kadar doğrulanan her şey.",
   a="Onaylandı: yerel saatle gece yarısı kilidi aç", a_i="Rockstar bunu 3 Kasım&#39;daki destek sayfasında söyledi: Oyunun kilidi her zaman diliminde gece yarısında açılıyor, önce Yeni Zelanda.",
   b="Karşılaştırma için: Paris&#39;te gece yarısı, sizin zamanınız", b_i="Bu sitenin geri sayımı Paris saatine göre gece yarısına göre yapılıyor. Neredesin, o an:",
   pre="Ön yükleme", pre_v="Yaklaşık 212 GB büyüklüğündeki dijital kopyalar için 10 Kasım 2026&#39;dan beri açıktır (ön sipariş gereklidir).",
   plat="Platformlar", plat_v="PlayStation 5, PS5 Pro, Xbox Series X ve S. Çıkışta PC sürümü yok.",
   prix="Fiyat", nc="Doğrulandı: Yerel saatle gece yarısı (Rockstar, 3 Kasım) ve yaklaşık 212 GB indirilebilir.",
   q1="GTA 6 {p} için saat kaçta çıkıyor?", r1="Rockstar&#39;ın belirttiği gibi 19 Kasım 2026 Perşembe yerel saatle 00:00&#39;da {p}&#39;de. Karşılaştırma yapmak gerekirse, Paris&#39;te gece yarısı sizin için {b}&#39;dir.",
   q2="{p} için GTA 6 ön yüklenebilir mi?", r2="Evet, dijital ön yükleme 10 Kasım 2026&#39;dan bu yana PS5 ve Xbox Series&#39;de ön siparişle açık. Yaklaşık 212 GB&#39;tır.",
   q3="GTA 6 {p} için PC'ye geliyor mu?", r3="Çıkışta değil. Rockstar PC sürümü için tarih vermedi.",
   tz="21 saat dilimini gör", cal="Takvime ekle", buy="Oyunu satın al", verif="Bilgiler şu tarihte doğrulandı:", src="Kaynak: Rockstar Games"),
 "id": dict(h1="GTA 6: jam rilis di {p}", kick="{p} · 19 November 2026",
   intro="Jam berapa GTA 6 terbuka di {p} menurut dua skenario yang mungkin, plus semua yang sudah dikonfirmasi.",
   a="Dikonfirmasi: buka kunci pada tengah malam, waktu setempat", a_i="Rockstar mengatakannya di halaman dukungannya pada tanggal 3 November: permainan dibuka pada tengah malam di setiap zona waktu, pertama di Selandia Baru.",
   b="Sebagai perbandingan: tengah malam di Paris, waktu Anda", b_i="Hitung mundur situs ini mengikuti tengah malam waktu Paris. Di mana Anda berada, momen itu adalah:",
   pre="Pramuat", pre_v="Buka sejak 10 November 2026 untuk salinan digital (perlu pre-order), sekitar 212 GB.",
   plat="Platform", plat_v="PlayStation 5, PS5 Pro, Xbox Series X dan S. Tidak ada versi PC saat rilis.",
   prix="Harga", nc="Terverifikasi: tengah malam waktu setempat (Rockstar, 3 November) dan sekitar 212 GB untuk diunduh.",
   q1="Jam berapa GTA 6 rilis di {p}?", r1="Kamis, 19 November 2026 pukul 00.00 waktu setempat di {p}, seperti yang diungkapkan Rockstar. Sebagai perbandingan, tengah malam di Paris adalah {b} untuk Anda.",
   q2="Bisakah pramuat GTA 6 di {p}?", r2="Ya, digital preload sudah dibuka sejak 10 November 2026 di PS5 dan Xbox Series dengan pre-order. Ini sekitar 212GB.",
   q3="Apakah GTA 6 rilis di PC di {p}?", r3="Tidak saat rilis. Rockstar belum memberi tanggal untuk versi PC.",
   tz="Lihat 21 zona waktu", cal="Tambahkan ke kalender", buy="Beli gim", verif="Fakta diverifikasi pada", src="Sumber: Rockstar Games"),
 "pl": dict(h1="GTA 6: godzina premiery w {p}", kick="{p} · 19 listopada 2026",
   intro="O której GTA 6 odblokuje się w {p} według dwóch możliwych scenariuszy, plus wszystko, co potwierdzone.",
   a="Potwierdzone: odblokowanie o północy czasu lokalnego", a_i="Rockstar poinformował o tym na swojej stronie wsparcia 3 listopada: gra odblokowuje się o północy w każdej strefie czasowej, najpierw w Nowej Zelandii.",
   b="Dla porównania: północ w Paryżu, twój czas", b_i="Odliczanie w tej witrynie następuje po północy czasu paryskiego. Tam, gdzie jesteś, ten moment to:",
   pre="Preload", pre_v="Dostępna od 10 listopada 2026 r. w wersjach cyfrowych (wymagana przedsprzedaż), około 212 GB.",
   plat="Platformy", plat_v="PlayStation 5, PS5 Pro, Xbox Series X i S. Brak wersji PC na premierę.",
   prix="Cena", nc="Zweryfikowano: północ czasu lokalnego (Rockstar, 3 listopada) i około 212 GB do pobrania.",
   q1="O której wychodzi GTA 6 w {p}?", r1="Jak podał Rockstar, czwartek, 19 listopada 2026 r. o godzinie 00:00 czasu lokalnego w {p}. Dla porównania północ w Paryżu to dla Ciebie {b}.",
   q2="Czy można pobrać GTA 6 wcześniej w {p}?", r2="Tak, cyfrowe pobieranie wstępne jest możliwe od 10 listopada 2026 r. na PS5 i Xbox Series po złożeniu zamówienia w przedsprzedaży. Jest to około 212 GB.",
   q3="Czy GTA 6 wyjdzie na PC w {p}?", r3="Nie na premierę. Rockstar nie podał daty wersji PC.",
   tz="Zobacz 21 stref czasowych", cal="Dodaj do kalendarza", buy="Kup grę", verif="Fakty sprawdzone", src="Źródło: Rockstar Games"),
 "vi": dict(h1="GTA 6: giờ phát hành tại {p}", kick="{p} · 19 tháng 11, 2026",
   intro="GTA 6 mở khóa lúc mấy giờ tại {p} theo hai kịch bản có thể, cùng mọi thông tin đã được xác nhận.",
   a="Đã xác nhận: mở khóa vào lúc nửa đêm, giờ địa phương", a_i="Rockstar đã nói như vậy trên trang hỗ trợ của mình vào ngày 3 tháng 11: trò chơi sẽ mở khóa vào lúc nửa đêm ở mỗi múi giờ, đầu tiên là New Zealand.",
   b="Để so sánh: nửa đêm ở Paris, thời gian của bạn", b_i="Việc đếm ngược của trang này diễn ra sau nửa đêm theo giờ Paris. Bạn đang ở đâu, khoảnh khắc đó là:",
   pre="Tải trước", pre_v="Mở cửa từ ngày 10 tháng 11 năm 2026 cho bản kỹ thuật số (yêu cầu đặt hàng trước), dung lượng khoảng 212 GB.",
   plat="Nền tảng", plat_v="PlayStation 5, PS5 Pro, Xbox Series X và S. Không có bản PC khi ra mắt.",
   prix="Giá", nc="Đã xác minh: nửa đêm giờ địa phương (Rockstar, ngày 3 tháng 11) và khoảng 212 GB để tải xuống.",
   q1="GTA 6 ra mắt lúc mấy giờ tại {p}?", r1="Thứ Năm, ngày 19 tháng 11 năm 2026 lúc 00:00 giờ địa phương ở {p}, như Rockstar đã tuyên bố. Để so sánh, nửa đêm ở Paris là {b} dành cho bạn.",
   q2="Có thể tải trước GTA 6 tại {p} không?", r2="Có, tính năng tải trước kỹ thuật số đã được mở kể từ ngày 10 tháng 11 năm 2026 trên PS5 và Xbox Series với tính năng đặt hàng trước. Nó có dung lượng khoảng 212GB.",
   q3="GTA 6 có ra trên PC tại {p} không?", r3="Không khi ra mắt. Rockstar chưa đưa ra ngày cho bản PC.",
   tz="Xem 21 múi giờ", cal="Thêm vào lịch", buy="Mua game", verif="Thông tin được kiểm chứng ngày", src="Nguồn: Rockstar Games"),
}

# slug, langue, nom du pays dans sa langue, fuseau, prix local confirmé ou None
PAYS = [
 ("france","fr","France","Europe/Paris","79,99 € (standard), 99,99 € (Ultimate numérique)"),
 ("belgique","fr","Belgique","Europe/Brussels","79,99 € (standard), 99,99 € (Ultimate numérique)"),
 ("suisse","fr","Suisse","Europe/Zurich",None),
 ("quebec","fr","Québec","America/Toronto",None),
 ("maroc","fr","Maroc","Africa/Casablanca",None),
 ("algerie","fr","Algérie","Africa/Algiers",None),
 ("tunisie","fr","Tunisie","Africa/Tunis",None),
 ("senegal","fr","Sénégal","Africa/Dakar",None),
 ("cote-d-ivoire","fr","Côte d'Ivoire","Africa/Abidjan",None),
 ("usa","en","the United States","America/New_York",None),
 ("usa-west-coast","en","the US West Coast","America/Los_Angeles",None),
 ("uk","en","the UK","Europe/London","£69.99 (standard), £89.99 (digital Ultimate)"),
 ("ireland","en","Ireland","Europe/Dublin","€79.99 (standard), €99.99 (digital Ultimate)"),
 ("canada","en","Canada","America/Toronto",None),
 ("australia","en","Australia","Australia/Sydney",None),
 ("new-zealand","en","New Zealand","Pacific/Auckland",None),
 ("india","en","India","Asia/Kolkata",None),
 ("south-africa","en","South Africa","Africa/Johannesburg",None),
 ("nigeria","en","Nigeria","Africa/Lagos",None),
 ("philippines","en","the Philippines","Asia/Manila",None),
 ("espana","es","España","Europe/Madrid","79,99 € (estándar), 99,99 € (Ultimate digital)"),
 ("mexico","es","México","America/Mexico_City",None),
 ("argentina","es","Argentina","America/Argentina/Buenos_Aires",None),
 ("colombia","es","Colombia","America/Bogota",None),
 ("chile","es","Chile","America/Santiago",None),
 ("brasil","pt","Brasil","America/Sao_Paulo",None),
 ("portugal","pt","Portugal","Europe/Lisbon","79,99 € (padrão), 99,99 € (Ultimate digital)"),
 ("deutschland","de","Deutschland","Europe/Berlin","79,99 € (Standard), 99,99 € (digitale Ultimate)"),
 ("osterreich","de","Österreich","Europe/Vienna","79,99 € (Standard), 99,99 € (digitale Ultimate)"),
 ("schweiz","de","der Schweiz","Europe/Zurich",None),
 ("italia","it","Italia","Europe/Rome","79,99 € (standard), 99,99 € (Ultimate digitale)"),
 ("japan","ja","日本","Asia/Tokyo",None),
 ("china","zh","中国","Asia/Shanghai",None),
 ("taiwan","tw","台灣","Asia/Taipei",None),
 ("saudi","ar","السعودية","Asia/Riyadh",None),
 ("egypt","ar","مصر","Africa/Cairo",None),
 ("uae","ar","الإمارات","Asia/Dubai",None),
 ("morocco","ar","المغرب","Africa/Casablanca",None),
 ("bharat","hi","भारत","Asia/Kolkata",None),
 ("russia","ru","России","Europe/Moscow",None),
 ("korea","ko","한국","Asia/Seoul",None),
 ("turkiye","tr","Türkiye","Europe/Istanbul",None),
 ("indonesia","id","Indonesia","Asia/Jakarta",None),
 ("polska","pl","Polsce","Europe/Warsaw",None),
 ("vietnam","vi","Việt Nam","Asia/Ho_Chi_Minh",None),
]
LOC = {"fr":"fr","en":"en","es":"es","pt":"pt","de":"de","it":"it","ja":"ja","zh":"zh-Hans","tw":"zh-Hant","ar":"ar","hi":"hi","ru":"ru","ko":"ko","tr":"tr","id":"id","pl":"pl","vi":"vi"}

# ------------------------------------------------------------------ habillage
def shell(l, page="sortie"):
    f = f"{page}.html" if l == "fr" else f"{l}/{page}.html"
    c = open(f, encoding="utf-8").read()
    head = c[:c.index('<header class="tete-page')]
    foot = '\n  <div class="pub" data-pub="page"></div>\n  ' + re.search(r'<script src="[^"]*site\.js[^"]*"></script>', c).group(0) + "\n</body>\n</html>\n"
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"\s*/?>\s*', "", head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", head, flags=re.S)
    head = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', "", head)
    head = re.sub(r'<meta property="og:(url|title|description|image)" content="[^"]*"\s*/?>\s*', "", head)
    head = re.sub(r'<meta name="(description|twitter:title|twitter:description|twitter:image)" content="[^"]*"\s*/?>\s*', "", head)
    head = re.sub(r"<title>.*?</title>", "", head, flags=re.S)
    head = head.replace("<head>", '<head>\n<base href="%s%s">' % (BASE, "" if l == "fr" else l + "/"), 1)
    return head, foot

def page(l, url, title, desc, body, ld, img=None, page_shell="sortie", alts=None):
    head, foot = shell(l, page_shell)
    img = img or BASE + f"assets/og/{l}/sortie.jpg"
    metas = (f"<title>{e(title)}</title>\n<meta name=\"description\" content=\"{e(desc)}\">\n<link rel=\"canonical\" href=\"{url}\">\n"
             f"<meta property=\"og:url\" content=\"{url}\"><meta property=\"og:title\" content=\"{e(title)}\"><meta property=\"og:description\" content=\"{e(desc)}\"><meta property=\"og:image\" content=\"{img}\">\n"
             f"<meta name=\"twitter:title\" content=\"{e(title)}\"><meta name=\"twitter:description\" content=\"{e(desc)}\"><meta name=\"twitter:image\" content=\"{img}\">\n"
             + "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld))
    if alts:  # hreflang entre les versions d'une même page (SEO 17 langues, 14/10/2026)
        HLX = {"zh": "zh-Hans", "tw": "zh-Hant"}
        metas += "".join(f'<link rel="alternate" hreflang="{HLX.get(x, x)}" href="{u}">\n' for x, u in alts.items())
        if "fr" in alts: metas += f'<link rel="alternate" hreflang="x-default" href="{alts["fr"]}">\n'
    head = head.replace("</head>", metas + "</head>", 1)
    return head + body + foot

def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(ver(content))

def fmt_local(dt, l):
    """Date et heure locales lisibles."""
    d = dt.strftime("%d/%m/%Y") if l in ("fr", "es", "pt", "it", "de", "pl", "ru", "tr", "id", "vi") else dt.strftime("%Y-%m-%d") if l in ("ja", "zh", "tw", "ko") else dt.strftime("%m/%d/%Y") if l == "en" else dt.strftime("%d/%m/%Y")
    return f"{d} {dt.strftime('%H:%M')}"

URLS = []  # (url, lang, prio)

# ------------------------------------------------------------------ 1. pages pays
for slug, l, nom, tz, prix in PAYS:
    t = {k: v.replace("{p}", nom) for k, v in T[l].items()}
    local_b = SORTIE.astimezone(zoneinfo.ZoneInfo(tz))
    b_txt = fmt_local(local_b, l)
    t["r1"] = t["r1"].replace("{b}", b_txt)
    url = f"{BASE}sortie/{slug}.html"
    title = t["h1"] + " | GTAVIFRANCE"
    body = f"""
  <header class="tete-page chaud"><div class="wrap"><span class="kicker">{e(t['kick'])}</span><h1>{e(t['h1'])}</h1><p>{e(t['intro'])}</p></div></header>
  <section class="papier"><div class="wrap">
    <div class="rubrique rv"><span class="num">01</span><h2>{e(t['a'])}</h2><p>{e(t['a_i'])}</p></div>
    <p class="display" style="font-size:clamp(3rem,9vw,7rem);line-height:.9;margin:0 0 40px">19.11.2026 · 00:00</p>
    <div class="rubrique rv"><span class="num">02</span><h2>{e(t['b'])}</h2><p>{e(t['b_i'])}</p></div>
    <p class="display" style="font-size:clamp(3rem,9vw,7rem);line-height:.9;margin:0 0 40px">{e(b_txt)}</p>
    <div class="scroll-x rv"><table class="tableau"><tbody>
      <tr><td>{e(t['pre'])}</td><td>{e(t['pre_v'])}</td></tr>
      <tr><td>{e(t['plat'])}</td><td>{e(t['plat_v'])}</td></tr>
      {f"<tr><td>{e(t['prix'])}</td><td>{e(prix)}</td></tr>" if prix else ""}
    </tbody></table></div>
    <p class="verifie">{e(t['verif'])} <span data-verif></span> · <a href="https://www.rockstargames.com/VI" target="_blank" rel="noopener">{e(t['src'])}</a></p>
    <div class="boutons"><a class="btn" href="sortie.html">{e(t['tz'])}</a><a class="btn clair" href="gta6.ics" download>{e(t['cal'])}</a><a class="btn or" href="acheter.html">{e(t['buy'])}</a></div>
  </div></section>
  <section><div class="wrap">
    <div class="rubrique rv"><span class="num">03</span><h2>FAQ</h2></div>
    <details open><summary><b>{e(t['q1'])}</b></summary><p>{e(t['r1'])}</p></details>
    <details><summary><b>{e(t['q2'])}</b></summary><p>{e(t['r2'])}</p></details>
    <details><summary><b>{e(t['q3'])}</b></summary><p>{e(t['r3'])}</p></details>
    <div class="partage"></div>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": LOC[l], "mainEntity": [
            {"@type": "Question", "name": t[q], "acceptedAnswer": {"@type": "Answer", "text": t[r]}} for q, r in (("q1", "r1"), ("q2", "r2"), ("q3", "r3"))]},
          {"@context": "https://schema.org", "@type": "Event", "name": "Grand Theft Auto VI", "startDate": "2026-11-19", "eventStatus": "https://schema.org/EventScheduled",
           "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "location": {"@type": "VirtualLocation", "url": url}, "organizer": {"@type": "Organization", "name": "Rockstar Games", "url": "https://www.rockstargames.com/VI"},
           "description": t["intro"], "url": url}]
    write(f"sortie/{slug}.html", page(l, url, title, t["intro"], body, ld))
    URLS.append((url, l, "0.8"))

# ------------------------------------------------------------------ 2. questions longue traîne
Q = {"fr": [
 ("taille-gta-6", "Quelle est la taille de GTA 6 ?", "Environ 212 Go sur PS5 et Xbox Series X|S, d'après le préchargement ouvert le 10 novembre 2026. Pour comparaison, Red Dead Redemption 2 pesait environ 100 Go. Prévois un peu plus de place libre pour les mises à jour."),
 ("gta-6-pc", "GTA 6 sort-il sur PC ?", "Non, pas au lancement du 19 novembre 2026. GTA 6 sort d'abord sur PlayStation 5 et Xbox Series X|S. Rockstar n'a annoncé aucune date pour le PC. Pour GTA V, la version PC était arrivée 17 mois après les consoles."),
 ("gta-6-ps4", "GTA 6 sort-il sur PS4 et Xbox One ?", "Non. GTA 6 est annoncé uniquement sur PS5, PS5 Pro, Xbox Series X et Xbox Series S. Aucune version PS4, Xbox One ou Switch n'est prévue."),
 ("prix-gta-6", "Quel est le prix de GTA 6 ?", "En Europe, l'édition standard est à 79,99 € et l'édition Ultimate numérique à 99,99 €. Au Royaume-Uni, 69,99 £ et 89,99 £. L'édition Ultimate n'existe qu'en numérique."),
 ("precommande-gta-6", "Peut-on précommander GTA 6 ?", "Oui, les précommandes sont ouvertes sur le PlayStation Store, le Microsoft Store et chez les revendeurs (Amazon, Fnac, Leclerc, Micromania). Le préchargement numérique est ouvert depuis le 10 novembre 2026."),
 ("gta-6-online", "GTA 6 Online sort-il en même temps ?", "Rockstar n'a pas encore détaillé GTA Online pour GTA 6. Pour GTA V, le mode en ligne avait ouvert deux semaines après le jeu solo. Rien d'officiel pour l'instant."),
 ("heure-sortie-gta-6", "À quelle heure sort GTA 6 ?", "À minuit heure locale le jeudi 19 novembre 2026, comme l'a précisé Rockstar sur sa page d'aide le 3 novembre. En France, c'est 00 h 00 dans la nuit du mercredi 18 au jeudi 19. La Nouvelle-Zélande joue en premier."),
 ("gta-6-arabe", "GTA 6 sera-t-il traduit en arabe ?", "Non, l'arabe ne fait pas partie des 13 langues annoncées au lancement. Une campagne de joueurs, #GTA6Arabic, demande à Rockstar d'ajouter la langue. Ce site soutient la campagne."),
 ("carte-gta-6", "Quelle est la taille de la carte de GTA 6 ?", "Rockstar n'a donné aucun chiffre officiel. L'État de Leonida comprend au moins six régions montrées dans les trailers : Vice City, les Keys, Grassrivers, Port Gellhorn, Ambrosia et Mount Kalaga. Les comparaisons de taille qui circulent sont des estimations de fans."),
 ("gta-6-report", "GTA 6 va-t-il encore être reporté ?", "La date officielle est le 19 novembre 2026, après deux reports (automne 2025 puis 26 mai 2026). Take-Two a confirmé cette date dans ses résultats financiers. Aucun nouveau report n'a été annoncé."),
 ], "en": [
 ("gta-6-file-size", "How big is GTA 6?", "About 212 GB on PS5 and Xbox Series X|S, based on the preload that opened on November 10, 2026. For comparison, Red Dead Redemption 2 was about 100 GB. Keep some extra free space for updates."),
 ("gta-6-pc", "Is GTA 6 coming to PC?", "Not at the November 19, 2026 launch. GTA 6 arrives first on PlayStation 5 and Xbox Series X|S. Rockstar has not announced any PC date. GTA V reached PC 17 months after consoles."),
 ("gta-6-ps4", "Is GTA 6 on PS4 or Xbox One?", "No. GTA 6 is announced only for PS5, PS5 Pro, Xbox Series X and Xbox Series S. No PS4, Xbox One or Switch version is planned."),
 ("gta-6-price", "How much does GTA 6 cost?", "In Europe the standard edition is €79.99 and the digital Ultimate edition €99.99. In the UK, £69.99 and £89.99. Rockstar has not published US dollar prices yet. The Ultimate edition is digital only."),
 ("gta-6-preorder", "Can I pre-order GTA 6?", "Yes, pre-orders are open on the PlayStation Store, Microsoft Store and at retailers. Digital preload has been open since November 10, 2026."),
 ("gta-6-online", "Does GTA 6 Online launch on the same day?", "Rockstar has not detailed GTA Online for GTA 6 yet. For GTA V, online mode opened two weeks after the single-player game. Nothing official so far."),
 ("gta-6-release-time", "What time does GTA 6 unlock?", "At midnight local time on Thursday, November 19, 2026, as Rockstar stated on its support page on November 3. New Zealand plays first; in the UK it is 00:00 GMT."),
 ("gta-6-arabic", "Will GTA 6 be in Arabic?", "No, Arabic is not among the 13 launch languages. A player campaign, #GTA6Arabic, is asking Rockstar to add it. This site supports the campaign."),
 ("gta-6-map-size", "How big is the GTA 6 map?", "Rockstar has given no official figure. The state of Leonida includes at least six regions shown in the trailers: Vice City, the Keys, Grassrivers, Port Gellhorn, Ambrosia and Mount Kalaga. Size comparisons online are fan estimates."),
 ("gta-6-delay", "Will GTA 6 be delayed again?", "The official date is November 19, 2026, after two delays (fall 2025, then May 26, 2026). Take-Two confirmed the date in its financial results. No new delay has been announced."),
 ]}
QT = {"fr": ("Question", "Réponse courte, vérifiée, avec la source. Mise à jour dès que Rockstar parle.", "Toutes les questions", "Faits vérifiés le"),
      "en": ("Question", "Short, verified answer with its source. Updated as soon as Rockstar speaks.", "All questions", "Facts checked on")}
for l, qs in Q.items():
    for slug, q, r in qs:
        url = f"{BASE}{'' if l == 'fr' else l + '/'}q/{slug}.html"
        autres = "".join(f'<li><a href="q/{s}.html">{e(qq)}</a></li>' for s, qq, _ in qs if s != slug)
        body = f"""
  <header class="tete-page rose"><div class="wrap"><span class="kicker">{e(QT[l][0])} · GTA 6</span><h1>{e(q)}</h1><p>{e(QT[l][1])}</p></div></header>
  <section class="papier"><div class="wrap">
    <p class="serif" style="font-size:clamp(1.3rem,2.4vw,1.9rem);max-width:60ch;line-height:1.35">{e(r)}</p>
    <p class="verifie" style="margin-top:28px">{e(QT[l][3])} <span data-verif></span> · <a href="https://www.rockstargames.com/VI" target="_blank" rel="noopener">Rockstar Games</a></p>
    <div class="boutons"><a class="btn" href="faq.html">FAQ</a><a class="btn clair" href="sortie.html">{e(T[l]['tz'])}</a></div>
  </div></section>
  <section><div class="wrap"><div class="rubrique rv"><span class="num">+</span><h2>{e(QT[l][2])}</h2></div><ul class="liste-q">{autres}</ul><div class="partage"></div></div></section>
"""
        ld = [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": l, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}}]},
              {"@context": "https://schema.org", "@type": "Article", "headline": q, "inLanguage": l, "dateModified": TODAY.isoformat(), "author": {"@type": "Organization", "name": "Rédaction GTAVIFRANCE"}, "publisher": {"@type": "Organization", "name": "GTAVIFRANCE"}, "mainEntityOfPage": url}]
        write(("" if l == "fr" else l + "/") + f"q/{slug}.html", page(l, url, q + " | GTAVIFRANCE", r[:155], body, ld, img=BASE + f"assets/og/{l}/faq.jpg", page_shell="faq"))
        URLS.append((url, l, "0.7"))

# ------------------------------------------------------------------ 3. comparateur de prix
PRIX = {"fr": dict(t="Prix de GTA 6 : où l'acheter au meilleur prix", i="Les prix officiels par édition et les boutiques. Liens affiliés, même prix pour toi.",
                   rows=[("Édition standard", "79,99 €", "PS5, Xbox Series, boîte ou numérique"), ("Édition Ultimate", "99,99 €", "Numérique uniquement, PS5 et Xbox Series"), ("Coffret collector Vice City Collection", "399,99 €", "Sans le jeu : figurine, lunettes, casquette, sac, pin's, carte. Rockstar Store, un par personne, expédié à partir du 19 novembre")],
                   shops=[("Amazon.fr", "https://www.amazon.fr/s?k=GTA+6+PS5&tag=okalamstudio-21"), ("PlayStation Store", "https://store.playstation.com/fr-fr/search/grand%20theft%20auto%20vi"), ("Xbox Store", "https://www.xbox.com/fr-FR/search?q=grand%20theft%20auto%20vi"), ("Fnac", "https://www.fnac.com/SearchResult/ResultList.aspx?Search=gta+6"), ("Micromania", "https://www.micromania.fr/c/grand-theft-auto-vi"), ("Leclerc", "https://www.e.leclerc/recherche?q=gta+6")],
                   note="Prix annoncés par Rockstar pour l'Europe. Les revendeurs peuvent proposer des remises ; cette page est mise à jour automatiquement."),
        "en": dict(t="GTA 6 price: where to buy it cheapest", i="Official prices per edition and the stores. Affiliate links, same price for you.",
                   rows=[("Standard edition", "€79.99 / £69.99", "PS5, Xbox Series, disc or digital"), ("Ultimate edition", "€99.99 / £89.99", "Digital only, PS5 and Xbox Series"), ("Vice City Collection collector box", "$399.99 / €399.99", "No game included: figure, sunglasses, cap, bag, pins, map. Rockstar Store, one per person, ships from November 19")],
                   shops=[("Amazon", "https://www.amazon.com/s?k=GTA+6+PS5&tag=okalamstudio-21"), ("PlayStation Store", "https://store.playstation.com/en-us/search/grand%20theft%20auto%20vi"), ("Xbox Store", "https://www.xbox.com/en-US/search?q=grand%20theft%20auto%20vi"), ("Best Buy", "https://www.bestbuy.com/site/searchpage.jsp?st=gta+6"), ("GAME (UK)", "https://www.game.co.uk/search?q=gta+6"), ("JB Hi-Fi (AU)", "https://www.jbhifi.com.au/search?query=gta+6")],
                   note="Prices announced by Rockstar. Retailers may discount; this page is updated automatically.")}
for l, p in PRIX.items():
    url = f"{BASE}{'' if l == 'fr' else l + '/'}prix.html"
    rows = "".join(f"<tr><td>{e(a)}</td><td><b>{e(b)}</b></td><td>{e(c)}</td></tr>" for a, b, c in p["rows"])
    shops = "".join(f'<a class="btn clair" href="{u}" target="_blank" rel="noopener sponsored">{e(n)}</a>' for n, u in p["shops"])
    body = f"""
  <header class="tete-page or"><div class="wrap"><span class="kicker">GTA 6 · 19.11.2026</span><h1>{e(p['t'])}</h1><p>{e(p['i'])}</p></div></header>
  <section class="papier"><div class="wrap">
    <div class="scroll-x rv"><table class="tableau"><tbody>{rows}</tbody></table></div>
    <div class="boutons">{shops}</div>
    <p class="verifie" style="margin-top:28px">{e(p['note'])} · <span data-verif></span></p>
    <div class="partage"></div>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": "Grand Theft Auto VI", "brand": {"@type": "Brand", "name": "Rockstar Games"},
           "offers": [{"@type": "Offer", "name": "Standard", "priceCurrency": "EUR", "price": "79.99", "availability": "https://schema.org/PreOrder", "url": url},
                      {"@type": "Offer", "name": "Ultimate", "priceCurrency": "EUR", "price": "99.99", "availability": "https://schema.org/PreOrder", "url": url}]}]
    write(("" if l == "fr" else l + "/") + "prix.html", page(l, url, p["t"] + " | GTAVIFRANCE", p["i"], body, ld, img=BASE + f"assets/og/{l}/acheter.jpg", page_shell="acheter"))
    URLS.append((url, l, "0.8"))

# ------------------------------------------------------------------ 4. article du jour J-n
def news(l, n=6):
    try: return json.load(open(f"data/news_{l}.json", encoding="utf-8"))[:n]
    except Exception: return []
if J >= 0:
    _AJ_FR = (f"J-{J} avant GTA 6 : le point du jour", f"Ce qui s'est passé aujourd'hui autour de GTA 6, à {J} jours de la sortie, et ce qui est confirmé.")
    _AJ_EN = (f"{J} days until GTA 6: today's briefing", f"What happened around GTA 6 today, {J} days before launch, and what is confirmed.")
else:  # après la sortie : pas de compte à rebours négatif (bug J--37)
    _AJ_FR = ("GTA 6 : le point du jour", "Ce qui s'est passé aujourd'hui autour de GTA 6, et ce qui est confirmé.")
    _AJ_EN = ("GTA 6: today's briefing", "What happened around GTA 6 today, and what is confirmed.")
AJ = {"fr": ("aujourdhui", _AJ_FR[0], _AJ_FR[1], "Dans la presse aujourd'hui", "Ce qui est sûr"),
      "en": ("today", _AJ_EN[0], _AJ_EN[1], "In the press today", "What is certain")}
AJ2 = {"fr": ("Ce que dit la communauté", "Nouveautés merch et collectors", "Le saviez-vous"), "en": ("What the community says", "New merch and collectors", "Did you know")}
FAITS = json.load(open("data/faits.json", encoding="utf-8"))
def liste(f, n=8):
    try: lst = json.load(open(f, encoding="utf-8"))[:n]
    except Exception: return ""
    return "".join(f'<li><span class="kicker">{e(a.get("s", ""))} · {e(a.get("d", ""))}</span><br><a href="{e(a["u"])}" target="_blank" rel="noopener">{e(a["t"])}</a></li>' for a in lst)
for l, (slug, t, i, h2, h3) in AJ.items():
    url = f"{BASE}{'' if l == 'fr' else l + '/'}{slug}.html"
    items = "".join(f'<li><span class="kicker">{e(a.get("src", ""))} · {e(a.get("d", ""))}</span><br><a href="{e(a["u"])}" target="_blank" rel="noopener">{e(a["t"])}</a></li>' for a in news(l))
    faits = T[l]
    body = f"""
  <header class="tete-page image"><img src="assets/jn{'-fr' if l == 'fr' else ''}.jpg" alt="J-{J}" width="1200" height="630"><div class="wrap"><span class="kicker">{e(TODAY.isoformat())}</span><h1>{e(t)}</h1><p>{e(i)}</p></div></header>
  <section class="papier"><div class="wrap"><div class="rubrique rv"><span class="num">01</span><h2>{e(h2)}</h2></div><ul class="liste-q">{items}</ul></div></section>
  <section><div class="wrap"><div class="rubrique rv"><span class="num">02</span><h2>{e(h3)}</h2></div>
    <div class="scroll-x rv"><table class="tableau"><tbody><tr><td>{e(faits['pre'])}</td><td>{e(faits['pre_v'])}</td></tr><tr><td>{e(faits['plat'])}</td><td>{e(faits['plat_v'])}</td></tr></tbody></table></div>
    <div class="boutons"><a class="btn" href="sortie.html">{e(faits['tz'])}</a><a class="btn clair" href="actus.html">Actus</a></div></div></section>
  <section class="papier"><div class="wrap"><div class="rubrique rv"><span class="num">03</span><h2>{e(AJ2[l][0])}</h2></div><ul class="liste-q">{liste("data/communaute.json")}</ul></div></section>
  <section><div class="wrap"><div class="rubrique rv"><span class="num">04</span><h2>{e(AJ2[l][1])}</h2></div><ul class="liste-q">{liste(f"data/merch_{l}.json")}</ul>
    <p class="fait" style="margin-top:36px"><span class="kicker">{e(AJ2[l][2])}</span>{e(FAITS[l][TODAY.toordinal() % len(FAITS[l])])}</p><div class="partage"></div></div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": t, "description": i, "inLanguage": l, "datePublished": TODAY.isoformat() + "T06:00:00+01:00", "dateModified": datetime.datetime.now().isoformat(timespec="seconds"),
           "image": [BASE + f"assets/jn{'-fr' if l == 'fr' else ''}.jpg"], "author": {"@type": "Organization", "name": "Rédaction GTAVIFRANCE"}, "publisher": {"@type": "Organization", "name": "GTAVIFRANCE", "logo": {"@type": "ImageObject", "url": BASE + "assets/icon-512.png"}}, "mainEntityOfPage": url}]
    write(("" if l == "fr" else l + "/") + f"{slug}.html", page(l, url, t + " | GTAVIFRANCE", i, body, ld, img=BASE + f"assets/jn{'-fr' if l == 'fr' else ''}.jpg", page_shell="actus"))
    URLS.append((url, l, "0.9"))


# ------------------------------------------------------------------ 4b. journal : articles rédigés (data/articles.json)
ARTS = json.load(open("data/articles.json", encoding="utf-8")) if os.path.exists("data/articles.json") else []
I18N = {l: json.load(open(f"tools/i18n/{l}.json", encoding="utf-8")) for l in T}
def tr(l, k): return I18N.get(l, {}).get(k) or I18N["en"].get(k) or I18N["fr"].get(k, k)
def art_cle(l): return "idn" if l == "id" else l  # "id" est déjà le champ identifiant de chaque article
# 22/10 : niveau de confirmation et catégorie (tools/categories.py, partagé avec prerender.py)
sys.path.insert(0, str(Path(__file__).resolve().parent)); from categories import statut, categorie
def badge(a, l):
    s = statut(a)
    return f'<span class="st st-{s}" title="{e(tr(l, "st_" + s + "_i"))}">{e(tr(l, "st_" + s))}</span>'

def art_lang(a, l): return art_cle(l) if isinstance(a.get(art_cle(l)), dict) else ("en" if isinstance(a.get("en"), dict) else "fr")
BANK = {}
try:
    for _i in json.load(open("data/images_rockstar.json", encoding="utf-8")):
        BANK[BASE + _i["f"]] = _i.get("credit") or "Rockstar Games"; BANK[_i["f"]] = BANK[BASE + _i["f"]]
except Exception: pass
def credit_img(u, l):
    c = BANK.get(u) or BANK.get(u.replace(BASE, ""))
    if not c and ("rockstargames" in u or "img.youtube.com" in u): c = "Rockstar Games"
    if not c: return ""
    if c == "Rockstar Games": return tr(l, "jr_photo")
    if c.startswith("Fan art"): return c if l == "fr" else c.replace("Fan art : ", "Fan art: ")
    return ("Image : " if l == "fr" else "Image: ") + c
CYB = {
 "fr": dict(titre="Cyberleek : tout savoir sur la fuite de GTA 6 (dossier mis à jour) | GTAVIFRANCE", kick="Dossier · fuite GTA 6",
   h1="Cyberleek : tout savoir sur la fuite de GTA 6", lien="Dossier Cyberleek : tout ce qu'on sait sur la fuite de GTA 6 →",
   intro="Qui est Cyberleek, ce qu'il a publié selon la presse, son jeton, la réaction de Rockstar : le point complet, mis à jour à chaque nouvel épisode. Sans aucun contenu fuité.",
   chrono="Tous nos articles sur Cyberleek", note="Ce dossier ne montre et ne relaie aucune image ni vidéo fuitée. Les informations viennent de médias reconnus (IGN, Polygon, Kotaku, Eurogamer…) et restent au conditionnel tant que Rockstar ne s'exprime pas.",
   faq=[("Qui est Cyberleek ?", "Cyberleek est le pseudonyme d'un leaker anonyme qui affirme détenir une version de développement de GTA 6. Depuis octobre 2026, il publie des extraits présentés comme du gameplay, selon plusieurs médias spécialisés. Son identité n'est pas connue."),
        ("Les fuites de Cyberleek sont-elles authentiques ?", "Rockstar Games et Take-Two n'ont rien confirmé. Plusieurs médias jugent les extraits crédibles, d'autres appellent à la prudence. GTAVIFRANCE ne relaie aucune image ni vidéo et traite chaque information au conditionnel."),
        ("C'est quoi le jeton Cyberleek ?", "Selon IGN et Kotaku, Cyberleek a lancé une cryptomonnaie et lié la publication de nouvelles fuites à des paliers de capitalisation, jusqu'à 30 millions de dollars. Le jeton s'est ensuite effondré. N'achetez rien : c'est un actif spéculatif lié à une fuite."),
        ("Est-ce que la fuite change la date de sortie de GTA 6 ?", "Non. GTA 6 sort toujours le jeudi 19 novembre 2026 sur PS5 et Xbox Series X|S, avec préchargement ouvert depuis le 10 novembre. Aucun report n'a été annoncé."),
        ("Où voir les vidéos de Cyberleek ?", "Nulle part ici. Les liens qui circulent mènent souvent à des arnaques (faux téléchargements, logiciels malveillants). Pour éviter les spoilers, mieux vaut couper les mots-clés « GTA 6 leak » et « Cyberleek » sur les réseaux.")]),
 "en": dict(titre="Cyberleek: everything about the GTA 6 leak (live updates) | GTAVIFRANCE", kick="Live file · GTA 6 leak",
   h1="Cyberleek: everything about the GTA 6 leak", lien="Cyberleek file: everything we know about the GTA 6 leak →",
   intro="Who Cyberleek is, what the press says was released, the token, Rockstar's response: the full picture, updated with every new episode. No leaked content.",
   chrono="All our Cyberleek stories", note="This page does not show or link any leaked image or video. Information comes from established outlets (IGN, Polygon, Kotaku, Eurogamer…) and stays unconfirmed until Rockstar speaks.",
   faq=[("Who is Cyberleek?", "Cyberleek is the alias of an anonymous leaker who claims to hold a development build of GTA 6. Since October 2026 they have posted clips presented as gameplay, according to several gaming outlets. Their identity is unknown."),
        ("Are the Cyberleek leaks real?", "Rockstar Games and Take-Two have confirmed nothing. Some outlets find the clips credible, others urge caution. GTAVIFRANCE shares no leaked image or video and reports everything as unconfirmed."),
        ("What is the Cyberleek token?", "According to IGN and Kotaku, Cyberleek launched a cryptocurrency and tied new leaks to market-cap milestones, up to 30 million dollars. The token then crashed. Do not buy it: it is a speculative asset tied to a leak."),
        ("Does the leak change the GTA 6 release date?", "No. GTA 6 still launches on Thursday, November 19, 2026 on PS5 and Xbox Series X|S, with preload open since November 10. No delay has been announced."),
        ("Where can I watch the Cyberleek videos?", "Not here. Links going around often lead to scams (fake downloads, malware). To avoid spoilers, mute the keywords “GTA 6 leak” and “Cyberleek” on social media.")]),
}
if os.path.exists("tools/i18n/cyberleek.json"):  # 15 autres langues (traduction relue : la marque « Cyberleek » est gardée telle quelle)
    CYB.update({k: dict(v, faq=[tuple(x) for x in v["faq"]]) for k, v in json.load(open("tools/i18n/cyberleek.json", encoding="utf-8")).items()})
def art_url(a, l): return f"{BASE}{'' if l == 'fr' else l + '/'}journal/{a['id']}.html"
def d_fmt(a, l):
    try: return fmt_local(datetime.datetime.fromisoformat(a["date"]), l)
    except Exception: return a.get("date", "")[:10]

# ---- rétention des pages articles (11/10/2026) : compte à rebours, à lire aussi, articles liés, à suivre, découvrir
RET_TXT = {
 "fr": ("À lire aussi", "Sur le même sujet", "Article suivant", "À découvrir sur le site", "GTA 6 sort dans {n} jours", "Quiz GTA 6", "Vice Bay Radio", "Le Mur des fans", "Prix par pays", "Dernières actus GTA 6"),
 "en": ("Read also", "On the same topic", "Next article", "More on the site", "GTA 6 releases in {n} days", "GTA 6 quiz", "Vice Bay Radio", "Fan wall", "Prices by country", "Latest GTA 6 news"),
 "es": ("Lee también", "Sobre el mismo tema", "Siguiente artículo", "Más en el sitio", "GTA 6 sale en {n} días", "Quiz GTA 6", "Vice Bay Radio", "Muro de fans", "Precios por país", "Últimas noticias de GTA 6"),
 "pt": ("Leia também", "Sobre o mesmo tema", "Próximo artigo", "Mais no site", "GTA 6 sai em {n} dias", "Quiz GTA 6", "Vice Bay Radio", "Mural dos fãs", "Preços por país", "Últimas notícias de GTA 6"),
 "de": ("Auch lesen", "Zum selben Thema", "Nächster Artikel", "Mehr auf der Seite", "GTA 6 erscheint in {n} Tagen", "GTA 6 Quiz", "Vice Bay Radio", "Fan-Wand", "Preise nach Land", "Neueste GTA 6 News"),
 "it": ("Leggi anche", "Sullo stesso tema", "Articolo successivo", "Altro sul sito", "GTA 6 esce tra {n} giorni", "Quiz GTA 6", "Vice Bay Radio", "Bacheca dei fan", "Prezzi per paese", "Ultime notizie su GTA 6"),
 "ja": ("あわせて読みたい", "同じテーマの記事", "次の記事", "サイトの他のコンテンツ", "GTA 6 発売まであと{n}日", "GTA 6 クイズ", "Vice Bay Radio", "ファンの掲示板", "国別価格", "GTA 6 最新ニュース"),
 "zh": ("延伸阅读", "相关文章", "下一篇", "网站更多内容", "GTA 6 还有 {n} 天发售", "GTA 6 测验", "Vice Bay Radio", "粉丝留言墙", "各国价格", "GTA 6 最新消息"),
 "tw": ("延伸閱讀", "相關文章", "下一篇", "網站更多內容", "GTA 6 還有 {n} 天發售", "GTA 6 測驗", "Vice Bay Radio", "粉絲留言牆", "各國價格", "GTA 6 最新消息"),
 "ar": ("اقرأ أيضًا", "في الموضوع نفسه", "المقال التالي", "المزيد على الموقع", "يصدر GTA 6 بعد {n} يومًا", "اختبار GTA 6", "Vice Bay Radio", "جدار المعجبين", "الأسعار حسب البلد", "آخر أخبار GTA 6"),
 "hi": ("यह भी पढ़ें", "इसी विषय पर", "अगला लेख", "साइट पर और", "GTA 6 {n} दिनों में आ रहा है", "GTA 6 क्विज़", "Vice Bay Radio", "फैन वॉल", "देश के अनुसार कीमतें", "GTA 6 की ताज़ा खबरें"),
 "ru": ("Читайте также", "По теме", "Следующая статья", "Ещё на сайте", "GTA 6 выйдет через {n} дн.", "Викторина GTA 6", "Vice Bay Radio", "Стена фанатов", "Цены по странам", "Последние новости GTA 6"),
 "ko": ("함께 읽기", "같은 주제", "다음 기사", "사이트 더 보기", "GTA 6 출시까지 {n}일", "GTA 6 퀴즈", "Vice Bay Radio", "팬 게시판", "국가별 가격", "GTA 6 최신 뉴스"),
 "tr": ("Bunu da okuyun", "Aynı konuda", "Sonraki makale", "Sitede daha fazlası", "GTA 6 {n} gün sonra çıkıyor", "GTA 6 testi", "Vice Bay Radio", "Hayran duvarı", "Ülkelere göre fiyatlar", "Son GTA 6 haberleri"),
 "id": ("Baca juga", "Topik yang sama", "Artikel berikutnya", "Lainnya di situs", "GTA 6 rilis dalam {n} hari", "Kuis GTA 6", "Vice Bay Radio", "Dinding penggemar", "Harga per negara", "Berita GTA 6 terbaru"),
 "pl": ("Przeczytaj też", "Na ten sam temat", "Następny artykuł", "Więcej na stronie", "GTA 6 wychodzi za {n} dni", "Quiz GTA 6", "Vice Bay Radio", "Ściana fanów", "Ceny według kraju", "Najnowsze wiadomości o GTA 6"),
 "vi": ("Đọc thêm", "Cùng chủ đề", "Bài tiếp theo", "Thêm trên trang", "GTA 6 ra mắt sau {n} ngày", "Đố vui GTA 6", "Vice Bay Radio", "Tường người hâm mộ", "Giá theo quốc gia", "Tin GTA 6 mới nhất"),
}
def ret_txt(l): return RET_TXT.get(l) or RET_TXT.get("id" if l in ("idn",) else "en")
def ret_lies(a, n=4):
    tg = {x.lower() for x in a.get("tags", [])}
    autres = [b for b in ARTS if b["id"] != a["id"]]
    sc = sorted(autres, key=lambda b: (-len(tg & {x.lower() for x in b.get("tags", [])}), bool(b.get("retro")), -ARTS.index(b) * 0), reverse=False)
    return sc[:n]
def ret_suivant(a):
    i = ARTS.index(a)
    return ARTS[i + 1] if i + 1 < len(ARTS) else (ARTS[0] if ARTS[0]["id"] != a["id"] else None)
def ret_carte(b, l):
    y = b[art_lang(b, l)]
    return f'<a class="jr-carte" href="journal/{b["id"]}.html" data-goatcounter-click="art-lie"><img src="{e(b.get("img") or BASE + "assets/jn.jpg")}" alt="" loading="lazy" width="640" height="360"><span class="k">{badge(b, l)} {e(d_fmt(b, l))}</span><b>{e(y["t"])}</b></a>'
def ret_blocs(a, l):
    R = ret_txt(l); lies = ret_lies(a); su = ret_suivant(a)
    jours = max(0, (datetime.date(2026, 11, 19) - datetime.date.today()).days)
    cd = f'<a class="jr-cd" href="sortie.html" data-goatcounter-click="art-cd"><b>J-{jours}</b> {e(R[4].format(n=jours))} <span>→</span></a>' if jours else ""
    aussi = ""
    if lies:
        b = lies[0]; aussi = f'<p class="jr-aussi"><b>{e(R[0])}</b> <a href="journal/{b["id"]}.html" data-goatcounter-click="art-aussi">{e(b[art_lang(b, l)]["t"])}</a></p>'
    fin = ""
    if su: fin += f'<a class="jr-suivant" href="journal/{su["id"]}.html" data-goatcounter-click="art-suivant"><span class="k">{e(R[2])}</span><b>{e(su[art_lang(su, l)]["t"])}</b></a>'
    _vus = {a["id"]} | {b["id"] for b in lies} | ({su["id"]} if su else set())
    _rec = [b for b in ARTS if b["id"] not in _vus and not b.get("retro")][:5]
    if _rec: fin += f'<h2 class="jr-lies-t">{e(R[9])}</h2><ul class="jr-recent">' + "".join(f'<li><a href="journal/{b["id"]}.html" data-goatcounter-click="art-recent"><span class="k">{e(d_fmt(b, l))}</span> {e(b[art_lang(b, l)]["t"])}</a></li>' for b in _rec) + '</ul><p class="jr-tout"><a href="actus.html" data-goatcounter-click="art-tout">' + e(tr(l, "jr_suite")) + ' →</a></p>'
    if lies: fin += f'<h2 class="jr-lies-t">{e(R[1])}</h2><div class="jr-lies">' + "".join(ret_carte(b, l) for b in lies) + "</div>"
    fin += (f'<h2 class="jr-lies-t">{e(R[3])}</h2><div class="jr-decouvrir">'
            f'<a href="quiz.html" data-goatcounter-click="art-quiz">{e(R[5])}</a><a href="radio.html" data-goatcounter-click="art-radio">{e(R[6])}</a>'
            f'<a href="communaute.html" data-goatcounter-click="art-mur">{e(R[7])}</a><a href="{"prix.html" if l in ("fr", "en") else BASE + "en/prix.html"}" data-goatcounter-click="art-prix">{e(R[8])}</a></div>')
    return cd, aussi, fin
# image d'article pas encore téléchargée (article publié entre deux passages de img_auto) : jamais d'image cassée
for a in ARTS:
    i = a.get("img") or ""
    if i.startswith(BASE + "assets/img/articles/") and not (Path(__file__).resolve().parent.parent / i[len(BASE):].split("?")[0]).exists():
        a["img"] = None
        for v in a.values():
            if isinstance(v, dict) and "h" in v:
                v["h"] = re.sub(r'<figure\b[^>]*>\s*<img[^>]*src="' + re.escape(i) + r'".*?</figure>', "", v["h"], flags=re.S)
for l in T:
    cartes = []
    for a in ARTS:
        al = art_lang(a, l); x = a[al]
        cartes.append(f'<a class="jr-carte" href="journal/{a["id"]}.html"><img src="{e(a.get("img") or BASE + "assets/jn.jpg")}" alt="" loading="lazy" width="640" height="360"><span class="k">{badge(a, l)} {e(d_fmt(a, l))}</span><b>{e(x["t"])}</b><p>{e(x["d"])}</p></a>')
        img = a.get("img") or BASE + "assets/jn.jpg"
        srcs = " · ".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(u.split("/")[2].replace("www.", ""))}</a>' for u in a.get("src", []))
        h = x["h"]
        # 18/10 : liens internes mal formés dans les textes (Search Console : 404) ; la page a <base href=".../<l>/">
        h = re.sub(r'href="(?:\.\./)?(?:(?:fr|en|es|pt|de|it|ja|zh|tw|ar|hi|ru|ko|tr|id|idn|pl|vi)/)+', 'href="', h)   # préfixe de langue en trop
        h = re.sub(r'href="(20[0-9]{2}-[0-9]{2}-[0-9]{2}-[^"/]+\.html)', r'href="journal/\1', h)                     # « journal/ » manquant
        if l not in ("fr", "en"): h = h.replace('href="prix.html', f'href="{BASE}en/prix.html')                     # prix.html : fr et en seulement
        if "trailer" in a["id"]:  # maillage vers la spéciale Trailer 3
            h = f'<p class="jr-dossier"><a href="trailer3.html" data-goatcounter-click="art-dossier-trailer3">{e(json.load(open("tools/i18n/trailer3.json", encoding="utf-8")).get(l, {}).get("lien", "Trailer 3 →"))}</a></p>' + h
        if "cyberleek" in a["id"]:  # maillage SEO vers le dossier Cyberleek
            h = f'<p class="jr-dossier"><a href="cyberleek.html" data-goatcounter-click="art-dossier-cyberleek">{e(CYB.get(l, CYB["en"])["lien"])}</a></p>' + h
        if "<figure" not in h and "<img" not in h:  # une photo dans le corps, après le premier paragraphe
            h = h.replace("</p>", f'</p><figure class="jr-fig"><img src="{e(img)}" alt="" loading="lazy"><figcaption>{e(credit_img(img, l))}</figcaption></figure>', 1)
        # crédit exact de chaque image de la banque (fan art, meme, anciens GTA, Rockstar)
        def _cap(m):
            c = credit_img(m.group(1), l)
            return m.group(0) if not c else re.sub(r"<figcaption>.*?</figcaption>", "<figcaption>" + e(c) + "</figcaption>", m.group(0), flags=re.S)
        h = re.sub(r'<figure[^>]*>\s*<img[^>]*src="([^"]+)"[^>]*>.*?</figure>', _cap, h, flags=re.S)
        # publicité : un bloc in-article après la photo (2e paragraphe), un bloc en fin de texte
        parts = h.split("</p>")
        if len(parts) > 3: h = "</p>".join(parts[:2]) + '</p><div class="pub jr" data-pub="jr-milieu"></div>' + "</p>".join(parts[2:])
        h += '<div class="pub jr" data-pub="jr-fin"></div>'
        _cd, _aussi, _fin = ret_blocs(a, l)
        _pp = h.split("</p>")
        if len(_pp) > 5 and _aussi: h = "</p>".join(_pp[:4]) + "</p>" + _aussi + "</p>".join(_pp[4:])
        try: _age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(a["date"]).astimezone(datetime.timezone.utc)).total_seconds() / 3600
        except Exception: _age = 9e9
        vlien = (' · <a href="verdict.html" data-goatcounter-click="art-verdict">' + e(tr(l, "rv_lien")) + '</a>') if statut(a) == "rum" else ""
        kick = ('<span class="direct"><i></i>' + e(tr(l, "direct")) + '</span>') if (_age < 48 and not a.get("retro")) else ('<span class="jr-kick">' + e(tr(l, "jr_journal")) + '</span>')
        body = f"""
  <header class="tete-page image jr-tete"><img src="{e(img)}" alt="" loading="eager"><div class="wrap"><span class="kicker">{kick} · {badge(a, l)} · {e(d_fmt(a, l))}</span><h1>{e(x["t"])}</h1>{'<span class="jr-retro">' + e(tr(l, "jr_retro")) + '</span>' if a.get("retro") else ''}<p class="serif">{e(x["d"])}</p>
    <p class="jr-sources haut jr-credit">{e(credit_img(img, l))}</p>
    <p class="jr-sources haut"><b>{e(tr(l, "jr_src"))}</b> {srcs}</p></div></header>
  <section class="papier"><div class="wrap jr-corps">{_cd}<div class="pub jr" data-pub="jr-haut"></div>{h}
    <p class="jr-sources"><b>{e(tr(l, "jr_src"))}</b> {srcs}</p>
    <p class="note jr-statut">{badge(a, l)} {e(tr(l, "st_" + statut(a) + "_i"))}{vlien}</p>
    <p class="note jr-signature">{e(tr(l, "jr_auteur").replace("Solange Rocheval", a.get("auteur") or "Solange Rocheval"))}</p><div class="partage"></div>
    <aside class="vb-encart"><img src="{BASE}assets/img/vb1.webp" alt="Vice Break" loading="lazy" width="570" height="1240"><div><b>{e(tr(l, "vb_encart_t"))}</b><p>{e(tr(l, "vb_encart"))}</p><a class="btn" href="https://apps.apple.com/app/id6815670909" target="_blank" rel="noopener" data-goatcounter-click="vb-precommande-article">{e(tr(l, "vb_pre"))}</a> <a class="btn clair" href="https://play.google.com/store/apps/details?id=com.okalam.vicebreak" target="_blank" rel="noopener" data-goatcounter-click="vb-android-article">Google Play</a> <a class="lien" href="vicebreak.html">Vice Break →</a></div></aside>
    <div class="boutons"><a class="btn" href="actus.html">{e(tr(l, "jr_suite"))}</a><a class="btn clair" href="https://www.instagram.com/vicebayradio/" target="_blank" rel="noopener">{e(tr(l, "ig_cta"))}</a></div>{_fin}</div></section>
"""
        ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": x["t"], "description": x["d"], "inLanguage": l, "datePublished": a["date"], "dateModified": a.get("maj", a["date"]), "image": [a.get("img") or BASE + "assets/jn.jpg"], "mainEntityOfPage": art_url(a, l),
               "author": {"@type": "Organization", "name": "Rédaction GTAVIFRANCE", "url": BASE + "apropos.html#redaction"}, "publisher": {"@type": "Organization", "name": "GTAVIFRANCE", "url": BASE, "logo": {"@type": "ImageObject", "url": BASE + "assets/icon-192.png"}}}]
        write(("" if l == "fr" else l + "/") + f"journal/{a['id']}.html", page(l, art_url(a, l), x["t"] + " | GTAVIFRANCE", x["d"], body, ld, img=a.get("img"), page_shell="actus",
              alts={k: art_url(a, k) for k in T if k == "fr" or isinstance(a.get(art_cle(k)), dict)}))
        URLS.append((art_url(a, l), l, "0.9"))
    url = f"{BASE}{'' if l == 'fr' else l + '/'}journal.html"
    body = f'<meta http-equiv="refresh" content="0; url=actus.html"><p style="padding:40px"><a href="actus.html">{e(tr(l, "nav_news"))}</a></p>'
    ld = []
    write(("" if l == "fr" else l + "/") + "journal.html", page(l, f"{BASE}{'' if l == 'fr' else l + '/'}actus.html", tr(l, "nav_news"), tr(l, "md_journal"), body, ld, page_shell="actus"))
    URLS.append((url, l, "0.9"))

# ------------------------------------------------------------------ 4b. dossier Cyberleek (page pilier SEO, 14/10/2026)
# Recherches visées : « Cyberleek », « Cyberleek GTA 6 », « fuite GTA 6 », « GTA 6 leak », « jeton Cyberleek ».
# Jamais de lien vers le contenu fuité ; faits rapportés par la presse, au conditionnel.
for l in T:
    c = CYB.get(l, CYB["en"]); px = "" if l == "fr" else l + "/"
    url = f"{BASE}{px}cyberleek.html"
    arts = [a for a in ARTS if "cyberleek" in a["id"]]
    liste = "".join(f'<li><a href="journal/{a["id"]}.html"><span class="k">{e(d_fmt(a, l))}</span> {e(a[art_lang(a, l)]["t"])}</a></li>' for a in arts)
    # 16/10 : l'article du 8/10 (page écrite à la main, hors articles.json) est le n°1 de Search Console : lien interne depuis le dossier
    _f = f"{px}journal/2026-10-08-cyberleek-extended-leek.html"
    if os.path.exists(_f):
        _m = re.search(r"<h1[^>]*>([^<]+)", open(_f, encoding="utf-8").read())
        if _m: liste += f'<li><a href="journal/2026-10-08-cyberleek-extended-leek.html"><span class="k">08/10/2026</span> {_m.group(1)}</a></li>'
    faq = "".join(f"<h2>{e(q)}</h2><p>{e(r)}</p>" for q, r in c["faq"])
    body = f"""
  <header class="tete-page"><div class="wrap"><span class="kicker">{e(c['kick'])}</span><h1>{e(c['h1'])}</h1><p>{e(c['intro'])}</p></div></header>
  <section class="papier"><div class="wrap jr-corps">
    <h2>{e(c['chrono'])}</h2><ul class="jr-recent">{liste}</ul>
    {faq}
    <p class="verifie">{e(c['note'])}</p>
    <p class="note jr-signature">✍ Solange Rocheval · Daniel Jasner · Lara Rivolet · Gabriel Janvier · {e(tr(l, "jr_redac"))}</p>
    <div class="boutons"><a class="btn" href="actus.html">{e(tr(l, "nav_news"))}</a></div>
    <div class="partage"></div>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in c["faq"]]},
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": c["h1"], "inLanguage": l, "url": url, "dateModified": (arts[0].get("maj", arts[0]["date"]) if arts else TODAY.isoformat()),
           "hasPart": [{"@type": "NewsArticle", "headline": a[art_lang(a, l)]["t"], "url": art_url(a, l), "datePublished": a["date"]} for a in arts[:20]]}]
    write(px + "cyberleek.html", page(l, url, c["titre"], c["intro"], body, ld, img=(arts[0].get("img") if arts else None), page_shell="actus",
                                      alts={k: f"{BASE}{'' if k == 'fr' else k + '/'}cyberleek.html" for k in T}))
    URLS.append((url, l, "0.9"))

# ------------------------------------------------------------------ 4c. spéciale Trailer 3 (trailer de lancement, 15/10/2026, demande de Gabriel)
# Recherches visées : « GTA 6 trailer 3 », « trailer de lancement GTA 6 », « Flower in a Hurricane », « Justice GTA 6 ».
TR3 = json.load(open("tools/i18n/trailer3.json", encoding="utf-8"))
VIDS3 = [("rz1B4B2yBZY", "t3", "15.10.2026", "1:30"), ("VQRLujxTm3c", "t2", "06.05.2025", "2:47"), ("QdBZY2fkU-0", "t1", "05.12.2023", "1:31"), ("tJbzMqJGH4k", "ext", "27.08.2026", "26:49")]
def film3(v, leg, date, duree, une=False):
    return (f'<div class="film" data-video="{v}" role="button" tabindex="0" aria-label="{e(leg)}"><div class="cadre"><span class="duree">{duree}</span>'
            f'<img src="https://img.youtube.com/vi/{v}/{"maxresdefault" if une else "hqdefault"}.jpg" alt="{e(leg)}" loading="lazy" width="1280" height="720"><span class="play"></span></div>'
            f'<div class="legende"><b>{e(leg)}</b><small>Rockstar Games · {date}</small></div></div>')
for l in T:
    c = TR3.get(l, TR3["en"]); px = "" if l == "fr" else l + "/"
    url = f"{BASE}{px}trailer3.html"
    arts = [a for a in ARTS if "trailer" in a["id"]]
    liste = "".join(f'<li><a href="journal/{a["id"]}.html"><span class="k">{e(d_fmt(a, l))}</span> {e(a[art_lang(a, l)]["t"])}</a></li>' for a in arts)
    faq = "".join(f"<h2>{e(q)}</h2><p>{e(r)}</p>" for q, r in c["faq"])
    points = "".join(f"<li>{e(x)}</li>" for x in c["points"])
    grille = "".join(film3(v, c[k], d, du) for v, k, d, du in VIDS3[1:])
    body = f"""
  <header class="tete-page"><div class="wrap"><span class="kicker">{e(c['kick'])}</span><h1>{e(c['h1'])}</h1><p>{e(c['intro'])}</p></div></header>
  <section class="papier"><div class="wrap jr-corps">
    {film3(*VIDS3[0][:1], c['t3'], *VIDS3[0][2:], une=True)}
    <p><a href="https://www.youtube.com/watch?v={VIDS3[0][0]}" target="_blank" rel="noopener" data-goatcounter-click="t3-youtube">{e(c['voir'])} ↗</a></p>
    <h2>{e(c['retenir'])}</h2><ul>{points}</ul>
    <h2>{e(c['trois'])}</h2><div class="t3-grille">{grille}</div>
    <h2>{e(c['chrono'])}</h2><ul class="jr-recent">{liste}</ul>
    {faq}
    <p class="verifie">{e(c['note'])}</p>
    <p class="note jr-signature">✍ Solange Rocheval · {e(tr(l, "jr_redac"))}</p>
    <div class="boutons"><a class="btn" href="actus.html">{e(tr(l, "nav_news"))}</a></div>
    <div class="partage"></div>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in c["faq"]]},
          {"@context": "https://schema.org", "@type": "VideoObject", "name": "Grand Theft Auto VI Launch Trailer", "description": c["intro"], "uploadDate": "2026-10-15T15:00:26+02:00", "duration": "PT1M30S",
           "thumbnailUrl": f"https://img.youtube.com/vi/{VIDS3[0][0]}/maxresdefault.jpg", "embedUrl": f"https://www.youtube.com/embed/{VIDS3[0][0]}", "inLanguage": l}]
    write(px + "trailer3.html", page(l, url, c["titre"], c["intro"], body, ld, img=f"https://img.youtube.com/vi/{VIDS3[0][0]}/maxresdefault.jpg", page_shell="actus",
                                     alts={k: f"{BASE}{'' if k == 'fr' else k + '/'}trailer3.html" for k in T}))
    URLS.append((url, l, "0.9"))

# ------------------------------------------------------------------ 5. sitemap, images, robots, feed
sm = open("sitemap.xml", encoding="utf-8").read()
ajout = "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>daily</changefreq><priority>{p}</priority></url>\n" for u, l, p in URLS)
sm = sm.replace("</urlset>", ajout + "</urlset>")
# 18/10 : lastmod d'un article = sa date (toutes les URL datées du jour : Google ignore alors le signal)
sm = re.sub(r"(journal/(20\d\d-\d\d-\d\d)-[^<]*</loc><lastmod>)[^<]*", r"\1\2", sm)
open("sitemap.xml", "w", encoding="utf-8").write(sm)

imgs = sorted(set(f"assets/og/{f.split('/')[-2]}/{f.split('/')[-1]}" for f in __import__("glob").glob("assets/og/*/*.jpg")))
sx = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
      f"  <url><loc>{BASE}</loc><image:image><image:loc>{BASE}assets/jn-fr.jpg</image:loc><image:caption>J-{J} GTA 6</image:caption></image:image><image:image><image:loc>{BASE}assets/jn.jpg</image:loc></image:image><image:image><image:loc>{BASE}assets/badge.png</image:loc></image:image></url>"]
for im in imgs:
    l, pg = im.split("/")[2], im.split("/")[3][:-4]
    sx.append(f"  <url><loc>{BASE}{'' if l == 'fr' else l + '/'}{'' if pg == 'index' else pg + '.html'}</loc><image:image><image:loc>{BASE}{im}</image:loc></image:image></url>")
open("sitemap-images.xml", "w", encoding="utf-8").write("\n".join(sx + ["</urlset>", ""]))
# Sitemap Google News : articles des 2 derniers jours, toutes langues (max 1000 URL).
_now = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Paris")); sn = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">']
for a in ARTS:
    if a.get("retro"): continue
    try: d = datetime.datetime.fromisoformat(a["date"])
    except Exception: continue
    if (_now - d).total_seconds() > 48 * 3600: continue   # Google News : 48 h max
    for l in T:
        k = "idn" if l == "id" else l; x = a.get(k)
        if not isinstance(x, dict) or not x.get("t"): continue
        sn.append(f'  <url><loc>{BASE}{"" if l == "fr" else l + "/"}journal/{a["id"]}.html</loc><news:news><news:publication><news:name>GTAVIFRANCE</news:name><news:language>{"zh-tw" if l == "tw" else l}</news:language></news:publication><news:publication_date>{a["date"]}</news:publication_date><news:title>{e(x["t"])}</news:title></news:news></url>')
        if len(sn) > 1000: break
open("sitemap-news.xml", "w", encoding="utf-8").write("\n".join(sn + ["</urlset>", ""]))
rb = open("robots.txt", encoding="utf-8").read()
if "sitemap-news.xml" not in rb: open("robots.txt", "a", encoding="utf-8").write(f"Sitemap: {BASE}sitemap-news.xml\n")
if "sitemap-images.xml" not in rb: open("robots.txt", "a", encoding="utf-8").write(f"Sitemap: {BASE}sitemap-images.xml\n")

fx = open("feed.xml", encoding="utf-8").read()
if 'rel="hub"' not in fx:
    fx = fx.replace("<channel>", '<channel>\n<atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>', 1)
    if 'xmlns:atom' not in fx: fx = fx.replace("<rss ", '<rss xmlns:atom="http://www.w3.org/2005/Atom" ', 1)
t_fr, i_fr = AJ["fr"][1], AJ["fr"][2]
item = f"<item><title>{e(t_fr)}</title><link>{BASE}aujourdhui.html</link><guid>{BASE}aujourdhui.html#{TODAY.isoformat()}</guid><pubDate>{datetime.datetime.now(datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate><description>{e(i_fr)}</description></item>\n"
fx = re.sub(r"<item>", item + "<item>", fx, count=1)
for a in reversed(ARTS[:10]):
    if a["id"] not in fx:
        x = a[art_lang(a, "fr")]
        try: pd = datetime.datetime.fromisoformat(a["date"]).astimezone(datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
        except Exception: pd = datetime.datetime.now(datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
        fx = re.sub(r"<item>", f"<item><title>{e(x['t'])}</title><link>{art_url(a, 'fr')}</link><guid>{art_url(a, 'fr')}</guid><pubDate>{pd}</pubDate><description>{e(x['d'])}</description></item>\n<item>", fx, count=1)
open("feed.xml", "w", encoding="utf-8").write(fx)

# ------------------------------------------------------------------ 4d. Le Verdict du 19 : suivi des rumeurs (22/10/2026, demande de Gabriel)
# data/rumeurs.json (id, statut attente/confirmee/dementie, date, article) ; textes : clés i18n rv_<id>_t / rv_<id>_v.
RUM = json.load(open("data/rumeurs.json", encoding="utf-8"))
_SORTIE = datetime.date(2026, 11, 19)
for l in T:
    px = "" if l == "fr" else l + "/"; url = f"{BASE}{px}verdict.html"
    n = {k: sum(1 for r in RUM if r["statut"] == k) for k in ("confirmee", "dementie", "attente")}; tot = len(RUM) or 1
    barre = "".join(f'<span class="vd-{k}" style="width:{100 * n[k] / tot:.1f}%"></span>' for k in ("confirmee", "dementie", "attente"))
    stats = "".join(f'<div class="vd-chiffre vd-{k}"><b>{round(100 * n[k] / tot)} %</b><span>{e(tr(l, "rv_" + k))} · {n[k]}</span></div>' for k in ("confirmee", "dementie", "attente"))
    filt = "".join(f'<button type="button" data-f="{k}"' + (' class="on"' if k == "tout" else "") + f'>{e(tr(l, "rv_toutes" if k == "tout" else "rv_" + k))}</button>' for k in ("tout", "attente", "confirmee", "dementie"))
    ordre = {"attente": 0, "confirmee": 1, "dementie": 2}
    fiches = "".join(
        f'<article class="vd-fiche" data-s="{r["statut"]}"><span class="vd-tag vd-{r["statut"]}">{e(tr(l, "rv_" + r["statut"]))}</span>'
        f'<h3>{e(tr(l, "rv_" + r["id"] + "_t"))}</h3><p>{e(tr(l, "rv_" + r["id"] + "_v"))}</p>'
        f'<p class="vd-meta">{e(tr(l, "rv_apparue"))} {".".join(reversed(r["date"].split("-")))} · <a href="journal/{r["article"]}.html" data-goatcounter-click="verdict-article">{e(tr(l, "rv_lire"))}</a></p></article>'
        for r in sorted(RUM, key=lambda r: (ordre[r["statut"]], r["date"]), reverse=False))
    j = max(0, (_SORTIE - TODAY).days)
    body = f"""
  <header class="tete-page"><div class="wrap"><span class="kicker">{e(tr(l, "rv_compte"))} {j} {e(tr(l, "rv_jours"))}</span><h1>{e(tr(l, "rv_h"))}</h1><p class="serif">{e(tr(l, "rv_i"))}</p></div></header>
  <section class="vd-nuit"><div class="wrap">
    <div class="vd-barre" aria-hidden="true">{barre}</div><div class="vd-chiffres">{stats}</div><p class="note">{len(RUM)} {e(tr(l, "rv_stat"))}</p>
    <div class="cat-filtres vd-filtres">{filt}</div>
    <div class="vd-grille">{fiches}</div>
    <script>document.addEventListener("click",function(e){{var b=e.target.closest(".vd-filtres button");if(!b)return;document.querySelectorAll(".vd-filtres button").forEach(function(x){{x.classList.toggle("on",x===b)}});var f=b.dataset.f;document.querySelectorAll(".vd-fiche").forEach(function(c){{c.hidden=!(f=="tout"||c.dataset.s==f)}})}});</script>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "ClaimReview", "url": url + "#" + r["id"], "claimReviewed": tr(l, "rv_" + r["id"] + "_t"), "datePublished": r["date"],
           "author": {"@type": "Organization", "name": "GTAVIFRANCE", "url": BASE},
           "reviewRating": {"@type": "Rating", "ratingValue": 5 if r["statut"] == "confirmee" else 1, "bestRating": 5, "worstRating": 1, "alternateName": tr(l, "rv_" + r["statut"])},
           "itemReviewed": {"@type": "Claim", "datePublished": r["date"], "appearance": {"@type": "CreativeWork", "url": f"{BASE}{px}journal/{r['article']}.html"}}}
          for r in RUM if r["statut"] != "attente"]
    write(px + "verdict.html", page(l, url, tr(l, "rv_t"), tr(l, "rv_md"), body, ld, page_shell="actus", alts={k: f"{BASE}{'' if k == 'fr' else k + '/'}verdict.html" for k in T}))
    URLS.append((url, l, "0.9"))

# ------------------------------------------------------------------ 4e. Bible GTA 6 : encyclopédie (27/10/2026, demande de Gabriel du 22/10 ; plan docs/BIBLE_GTA6.md)
# data/bible.json (id, rub perso/lieu/jeu/vehicule/arme/acheter/guide, img assets/img/rockstar/, st conf/rapp, date, src [[nom, url, date]], art [ids], liens [ids])
# textes : clés i18n bb_<id>_t (titre), _r (réponse directe), _c1.._cN (puces confirmées), _s1t/_s1p.. (sections du corps : titre, paragraphe) ; un segment par clé car Google Traduction écrase les sauts de ligne
BIB = json.load(open("data/bible.json", encoding="utf-8")) if os.path.exists("data/bible.json") else []
_RUBS = ("perso", "lieu", "jeu", "vehicule", "arme", "acheter", "guide")
_ART_ID = {a["id"]: a for a in ARTS}
def _bb_img(f): return f["img"] if "/" in f["img"] else f"assets/img/rockstar/{f['img']}"  # img : fichier de assets/img/rockstar/ ou chemin complet (image d'article)
def _bb_url(l, f=None): return f"{BASE}{'' if l == 'fr' else l + '/'}" + (f"bible/{f}.html" if f else "bible.html")
def _bb_date(d, l): return d if l in ("ja", "zh", "tw", "ko") else ".".join(reversed(d.split("-")))
for l in T:
    px = "" if l == "fr" else l + "/"; url = _bb_url(l)
    tag = lambda f: f'<span class="bb-tag bb-{f["st"]}">{e(tr(l, "bb_" + f["st"]))}</span>'
    carte = lambda f: (f'<a class="bb-carte" href="bible/{f["id"]}.html" data-goatcounter-click="bible-fiche"><img src="{_bb_img(f)}" alt="{e(tr(l, "bb_" + f["id"] + "_t"))}" loading="lazy" width="640" height="360">'
                       f'<span class="bb-carte-txt">{tag(f)}<strong>{e(tr(l, "bb_" + f["id"] + "_t"))}</strong><span>{e(tr(l, "bb_" + f["id"] + "_r"))}</span></span></a>')
    # --- sommaire
    rubs = "".join(f'<section class="bb-rub" id="{r}"><div class="rubrique rv"><span class="num">{i + 1:02d}</span><h2>{e(tr(l, "bb_rub_" + r))}</h2></div><div class="bb-grille">'
                   + "".join(carte(f) for f in BIB if f["rub"] == r) + "</section></div>" for i, r in enumerate(_RUBS) if any(f["rub"] == r for f in BIB))
    rubs = rubs.replace("</section></div>", "</div></section>")
    body = f"""
  <header class="tete-page image"><img src="assets/img/rockstar/mosaique.jpg" alt="Grand Theft Auto VI" width="1600" height="900"><div class="wrap"><span class="kicker">{e(tr(l, "bb_k"))} · {len(BIB)} {e(tr(l, "bb_fiches"))}</span><h1>{e(tr(l, "bb_h"))}</h1><p class="serif">{e(tr(l, "bb_i"))}</p></div></header>
  <section class="bb-nuit"><div class="wrap">
    <p class="note bb-regle">{e(tr(l, "bb_regle"))}</p>
    <nav class="cat-filtres bb-filtres">{"".join(f'<a href="#{r}">{e(tr(l, "bb_rub_" + r))}</a>' for r in _RUBS)}</nav>
    {rubs}
    <p class="verifie">{e(tr(l, "bb_maj"))} {_bb_date(max(f["date"] for f in BIB), l)} · <a href="guide.html">{e(tr(l, "nav_guide"))}</a> · <a href="verdict.html">{e(tr(l, "rv_h"))}</a></p>
  </div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": tr(l, "bb_t"), "url": url, "description": tr(l, "bb_md"), "inLanguage": LOC.get(l, l),
           "hasPart": [{"@type": "Article", "name": tr(l, "bb_" + f["id"] + "_t"), "url": _bb_url(l, f["id"])} for f in BIB]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "GTAVIFRANCE", "item": BASE + px}, {"@type": "ListItem", "position": 2, "name": tr(l, "bb_h"), "item": url}]}]
    write(px + "bible.html", page(l, url, tr(l, "bb_t"), tr(l, "bb_md"), body, ld, img=BASE + "assets/img/rockstar/mosaique.jpg", page_shell="actus", alts={k: _bb_url(k) for k in T}))
    URLS.append((url, l, "0.9"))
    # --- fiches
    for f in BIB:
        k = "bb_" + f["id"]; fu = _bb_url(l, f["id"]); img = _bb_img(f)
        conf = "".join(f"<li>{e(tr(l, k + '_c' + str(i)))}</li>" for i in range(1, 20) if (k + "_c" + str(i)) in I18N["fr"])
        corps = "".join((f"<h2>{e(tr(l, k + f'_s{i}t'))}</h2>" if (k + f"_s{i}t") in I18N["fr"] else "") + f"<p>{e(tr(l, k + f'_s{i}p'))}</p>" for i in range(1, 20) if (k + f"_s{i}p") in I18N["fr"])
        srcs = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a> · {_bb_date(d, l)}</li>' for n, u, d in f.get("src", []))
        arts = [_ART_ID[i] for i in f.get("art", []) if i in _ART_ID]
        arts_h = ("<h2>" + e(tr(l, "bb_art")) + "</h2><ul class=\"bb-liste\">" + "".join(f'<li><a href="journal/{a["id"]}.html" data-goatcounter-click="bible-article">{e(a[art_lang(a, l)]["t"])}</a></li>' for a in arts) + "</ul>") if arts else ""
        liens = [x for x in BIB if x["id"] in f.get("liens", [])]
        liens_h = ("<h2>" + e(tr(l, "bb_liens")) + "</h2><div class=\"bb-grille bb-mini\">" + "".join(carte(x) for x in liens) + "</div>") if liens else ""
        body = f"""
  <header class="tete-page image bb-tete"><img src="{img}" alt="{e(tr(l, k + "_t"))}" width="1600" height="900"><div class="wrap"><span class="kicker"><a href="bible.html">{e(tr(l, "bb_k"))}</a> · {e(tr(l, "bb_rub_" + f["rub"]))}</span><h1>{e(tr(l, k + "_t"))}</h1><p class="serif">{e(tr(l, k + "_r"))}</p></div></header>
  <section class="bb-nuit"><div class="wrap bb-fiche">
    <div class="bb-conf-box bb-{f["st"]}">{tag(f)}<h2>{e(tr(l, "bb_conf_t"))}</h2><ul>{conf}</ul></div>
    <div class="bb-corps">{corps}</div>
    <div class="bb-src"><h2>{e(tr(l, "bb_src"))}</h2><ul>{srcs}</ul><p class="verifie">{e(tr(l, "bb_maj"))} {_bb_date(f["date"], l)} · <span class="kicker">{e(tr(l, "bb_credit"))}</span></p></div>
    {arts_h}{liens_h}
    <p class="bb-retour"><a href="bible.html">← {e(tr(l, "bb_retour"))}</a></p>
  </div></section>
"""
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": tr(l, k + "_t"), "description": tr(l, k + "_r"), "url": fu, "image": BASE + img, "inLanguage": LOC.get(l, l),
               "datePublished": f["date"] + "T12:00:00+01:00", "dateModified": f["date"] + "T12:00:00+01:00", "isPartOf": {"@type": "CollectionPage", "name": tr(l, "bb_h"), "url": url},
               "author": {"@type": "Organization", "name": "GTAVIFRANCE", "url": BASE}, "publisher": {"@type": "Organization", "name": "GTAVIFRANCE", "url": BASE, "logo": {"@type": "ImageObject", "url": BASE + "assets/img/logo-vi.webp"}},
               "about": {"@type": "VideoGame", "name": "Grand Theft Auto VI", "publisher": {"@type": "Organization", "name": "Rockstar Games"}, "gamePlatform": ["PlayStation 5", "Xbox Series X|S"]},
               "citation": [{"@type": "CreativeWork", "name": n, "url": u, "datePublished": d} for n, u, d in f.get("src", [])]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "GTAVIFRANCE", "item": BASE + px}, {"@type": "ListItem", "position": 2, "name": tr(l, "bb_h"), "item": url}, {"@type": "ListItem", "position": 3, "name": tr(l, k + "_t"), "item": fu}]}]
        write(px + f"bible/{f['id']}.html", page(l, fu, tr(l, k + "_t") + " | " + tr(l, "bb_h"), tr(l, k + "_r"), body, ld, img=BASE + img, page_shell="actus", alts={x: _bb_url(x, f["id"]) for x in T}))
        URLS.append((fu, l, "0.8"))
print(f"bible: {len(BIB)} fiches × {len(T)} langues")

# ------------------------------------------------------------------ 4b2. soluce : une page par mission (20/11/2026, Gabriel)
try:
    _G6 = json.load(open("data/soluce/gta6.json", encoding="utf-8"))
    def _mk(t): return re.sub(r"[^a-zA-Z0-9]", "_", t).lower()
    def _ms(c, m): return f'{c["n"]}-' + re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", m["t"].lower())).strip("-")
    _ML = [(c, m) for c in _G6.get("chapitres", []) for m in c["missions"] if (m.get("w") or {}).get("fr")]
    def _mu(l, sl=None): return f"{BASE}{'' if l == 'fr' else l + '/'}" + (f"mission/{sl}.html" if sl else "missions.html")
    for l in T:
        px = "" if l == "fr" else l + "/"
        for i, (c, m) in enumerate(_ML):
            w = m["w"]; bk = f'mw_{c["n"]}_{_mk(m["t"])}'; sl = _ms(c, m); fu = _mu(l, sl)
            ch = tr(l, "sl_prologue") if c["n"] == 0 else f'{tr(l, "sl_chap")} {c["n"]}'
            et = "".join(f'<li>{e(tr(l, f"{bk}_{j}"))}</li>' for j in range(len(w["fr"])))
            ex = ""
            for suf, lab in (("a", "sl_w_astuce"), ("c", "sl_w_choix"), ("r", "sl_w_recomp")):
                if w.get(suf + "f") or (suf == "r" and w.get("r")): ex += f'<p class="ms-w-x"><b>{e(tr(l, lab))}</b> : {e(tr(l, f"{bk}_{suf}"))}</p>'
            if w.get("statut") == "partiel": ex += f'<p class="ms-w-x ko">{e(tr(l, "sl_w_partiel"))}</p>'
            tags = []
            if m.get("opt"): tags.append(tr(l, "sl_optionnelles"))
            if m.get("manquable"): tags.append(tr(l, "sl_manquable"))
            nav = ""
            if i > 0: nav += f'<a href="mission/{_ms(*_ML[i-1])}.html">← {e(_ML[i-1][1]["t"])}</a>'
            nav += f'<a href="missions.html">{e(tr(l, "sl_w_toutes"))}</a>'
            if i + 1 < len(_ML): nav += f'<a href="mission/{_ms(*_ML[i+1])}.html">{e(_ML[i+1][1]["t"])} →</a>'
            srcs = " · ".join(f'<a href="{e(u)}" target="_blank" rel="noopener nofollow">{e(u.split("/")[2].replace("www.", ""))}</a>' for u in w.get("sources", []))
            titre = f'{m["t"]} : {tr(l, "sl_w_titre")}'
            desc = f'GTA 6 · {ch} · {m["t"]} : ' + tr(l, f"{bk}_0")
            body = f"""
  <style>.ms-page{{max-width:820px}}.ms-pg-et{{display:grid;gap:10px;padding-inline-start:1.4em;font-size:1.05em;line-height:1.55}}.ms-w-x b{{color:#ffd23f}}.ms-w-x.ko{{opacity:.7;font-style:italic}}.ms-pg-nav{{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;margin:28px 0 10px}}.ms-pg-nav a{{padding:8px 14px;border:1px solid rgba(255,46,136,.4);border-radius:999px;text-decoration:none}}.ms-pg-carte{{margin:20px 0}}</style>
  <header class="tete-page"><div class="wrap"><span class="kicker"><a href="guide.html">{e(tr(l, "sl_w_k"))}</a> · <a href="missions.html">{e(tr(l, "sl_t_ms"))}</a> · {e(ch)}</span><h1>{e(m["t"])}</h1><p class="chapo">{e(ch)}{" · " + " · ".join(e(x) for x in tags) if tags else ""}</p></div></header>
  <section><div class="wrap ms-page">
    <h2>{e(tr(l, "sl_w_titre"))}</h2><ol class="ms-pg-et">{et}</ol>{ex}
    <p class="ms-pg-carte"><a class="bouton" href="carte.html">{e(tr(l, "sl_w_carte"))}</a></p>
    <p class="ct-etat">{e(tr(l, "sl_sources_t"))} : {srcs}</p>
    <nav class="ms-pg-nav">{nav}</nav>
  </div></section>
"""
            ld = [{"@context": "https://schema.org", "@type": "HowTo", "name": f'GTA 6 : {m["t"]}', "inLanguage": LOC.get(l, l), "url": fu,
                   "step": [{"@type": "HowToStep", "position": j + 1, "text": tr(l, f"{bk}_{j}")} for j in range(len(w["fr"]))]},
                  {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "GTAVIFRANCE", "item": BASE + px}, {"@type": "ListItem", "position": 2, "name": tr(l, "sl_t_ms"), "item": _mu(l)}, {"@type": "ListItem", "position": 3, "name": m["t"], "item": fu}]}]
            write(px + f"mission/{sl}.html", page(l, fu, f'GTA 6 {titre}', desc[:300], body, ld, page_shell="actus", alts={x: _mu(x, sl) for x in T}))
            URLS.append((fu, l, "0.7"))
    print(f"missions: {len(_ML)} pages × {len(T)} langues")
except Exception as _ex: print("missions pages:", _ex)
# sitemap : fiches bible et pages missions générées après l'étape 5 (oubli repéré le 20/11/2026)
try:
    _sm = open("sitemap.xml", encoding="utf-8").read()
    _aj = "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>weekly</changefreq><priority>{p}</priority></url>\n" for u, l, p in URLS if ("/bible/" in u or "/mission/" in u) and f"<loc>{u}</loc>" not in _sm)
    if _aj: open("sitemap.xml", "w", encoding="utf-8").write(_sm.replace("</urlset>", _aj + "</urlset>")); print("sitemap +", _aj.count("<url>"))
except Exception as _ex: print("sitemap missions:", _ex)

# ------------------------------------------------------------------ 4c. flash : derniers articles pour la barre Suivre
try:
    _fl = [{"id": a["id"], "date": a.get("date", ""), "t": {l: a[art_lang(a, l)]["t"] for l in T}} for a in ARTS[:5]]
    json.dump({"maj": datetime.datetime.now(datetime.timezone.utc).isoformat(), "art": _fl}, open("data/flash.json", "w", encoding="utf-8"), ensure_ascii=False)
except Exception as _ex: print("flash:", _ex)
print(f"pub: {len(URLS)} pages (J-{J})")

# ------------------------------------------------------------------ données structurées propres (Search Console 11/10/2026)
# On ne vend pas le jeu : pas de Product/Offer (fiches marchand en erreur), un VideoGame sans offre.
# uploadDate des vidéos : date ISO complète avec fuseau horaire.
def _ld_fix(o):
    if isinstance(o, list): return [_ld_fix(x) for x in o]
    if not isinstance(o, dict): return o
    o = {k: _ld_fix(v) for k, v in o.items()}
    if o.get("@type") == "Product":
        b = o.pop("brand", None); o.pop("offers", None); o.pop("sku", None)
        o["@type"] = "VideoGame"; o.setdefault("gamePlatform", ["PlayStation 5", "Xbox Series X|S"])
        if isinstance(b, dict): o.setdefault("publisher", {"@type": "Organization", "name": b.get("name", "Rockstar Games")})
    u = o.get("uploadDate")
    if isinstance(u, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", u): o["uploadDate"] = u + "T12:00:00+00:00"
    return o
def _ld_pass():
    n = 0
    for h in glob.glob("*.html") + glob.glob("*/*.html") + glob.glob("*/*/*.html"):
        s = open(h, encoding="utf-8").read()
        if "application/ld+json" not in s or ('"Product"' not in s and '"uploadDate"' not in s): continue
        def rep(m):
            try: return m.group(1) + json.dumps(_ld_fix(json.loads(m.group(2))), ensure_ascii=False) + m.group(3)
            except Exception: return m.group(0)
        t = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', rep, s, flags=re.S)
        if t != s: open(h, "w", encoding="utf-8").write(t); n += 1
    print(f"ld: {n} pages corrigées")
try: _ld_pass()
except Exception as _ex: print("ld:", _ex)
