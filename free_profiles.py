"""Shared complaint taxonomies for the key-free classifier. Seven themes plus Other."""
ACCESS=('Access & login','login, log in, sign in, password, otp, locked, verify, verification, account blocked, sign up, suspended, banned, phone number, authentication, cannot access, logged out, account recovery')
MONEY=('Payments & refunds','payment, refund, charged, deducted, transaction, money back, billing, charged twice, double payment, cashback, autopay, cancel subscription, money lost, lost money, payment failed')
COST=('Pricing & plans','price, expensive, premium, subscription, fees, cost, paywall, free trial, overpriced, paid plan, membership, upgrade, pricing, costly, pay to use, free version')
BUG=('Stability & speed','crash, glitch, slow, loading, freeze, hangs, not working, not opening, lag, stuck, error, bug, buffering, keeps stopping, unresponsive, cannot open, app update, blank screen, login, otp, not loading, app closes, not available at')
ADS=('Ads & interruptions','ad, advertisement, advert, ad break, pop up, notifications, commercial, forced ads, promotion, spam, popups')
DESIGN=('Design & features','feature, interface, layout, design, search, option, button, settings, ui, navigation, missing feature, new update, latest update, difficult to use')
HELP=('Customer support','support, customer service, chatbot, bot, customer care, no response, no reply, helpline, no help, chat, no resolution, customer support, not responding, customer executive, poor service, no assistance, rude, refused')
RETURNS=('Returns & refunds','refund, refused to refund, money back, return, replacement, replace, exchange, deducted, cashback, double payment, refund denied, no refund, charged twice, refund not received, refund pending, order cancellation, payment failed')
DELAY=('Delivery delays','delay, late, late delivery, taking too long, waiting, not on time, delivery time, never arrived, not delivered, hours late, delivery late, still waiting, slow delivery, delayed delivery, duration minutes, duration hour')
ITEM=('Wrong or missing items','missing, wrong product, wrong item, wrong order, wrong quantity, wrong size, wrong brand, different product, different item, incomplete, not received, less quantity, missing item, different brand, short quantity, item not delivered')
QUALITY=('Product quality','defective, damaged, broken, spoiled, rotten, stale, expired, leaking, faulty, torn, poor quality, bad quality, used item, already used, second hand, seal, fake product, fungus, expiry, smell, quality, dirty, bad packing')
FEES=('Extra fees','fee, charges, charged extra, handling, platform fee, surge, hidden cost, extra cost, free delivery, delivery cost, delivery charge, extra money, extra charge, packing cost, hidden charges, packaging charge, charge, high price, hidden fee')
CANCEL=('Cancellations','cancel, cancellation, cancelled, rejected, no show, refused, auto cancelled, cancelled without, cancel order')
LOCATION=('Maps & routes','gps, route, map, location, address, wrong location, distance, navigation, pickup point, drop point, tracking, pin code, pincode')
PRIVACY=('Privacy & safety','privacy, unsafe, harassment, data leak, permissions, tracking, stalker, scam, fraud, abuse, unsolicited, personal data, security, hacked')
BASE=[ACCESS,MONEY,COST,BUG,ADS,DESIGN,HELP]
# Genre IDs are weak hints. A concrete use case in the listing can override them.
PROFILES={'All apps':BASE}
HINTS={}
def add(name,genre,signals,*lines):
    PROFILES[name]=list(lines)
    HINTS[name]=(genre,signals)

add('Quick commerce','', 'grocery|groceries|vegetables|milk|fruits|rotten|expired items|quick commerce|daily essentials|supermarket|instant delivery',
    ITEM,('Cancellations & refunds',RETURNS[1]),QUALITY,('Delivery time & area',DELAY[1]),
    ('Pricing & offers',FEES[1]),('Checkout & app issues',BUG[1]),HELP)
add('Food delivery','FOOD_AND_DRINK','food delivery|order food|restaurants?|dining|meals?|pizza|biryani|food|dishes|takeaway|dinner|lunch',
    ITEM,RETURNS,('Food quality','cold food, quality, stale, uncooked, smell, rotten, tasteless, taste, spoiled, unhygienic, packaging, spillage, leaked, undercooked, burnt, hair in, food poisoning'),DELAY,FEES,CANCEL,HELP)
add('Online shopping','SHOPPING','shopping|shop online|seller|cart|coupon|ecommerce|parcel|shipment|courier|marketplace|online store',
    ITEM,RETURNS,QUALITY,DELAY,('Prices & discounts','coupon, price, discount, fee, charged, offer, promo, cashback, expensive, voucher, deal, fake discount'),CANCEL,HELP)
add('Ride booking','','rides?|rider|drivers?|taxi|cab|pickup|fares?|trip|rickshaw|dropoff|book a ride|ride sharing',
    ('Pickup & delays','pickup, pick up, waiting, delay, late, eta, wait time, no drivers, no cabs, driver unavailable, never arrived, not available, no ride'),
    ('Driver conduct','rude, behavior, behaviour, harassment, safety, unsafe, misbehaved, drunk, rash driving, abusive, driver refused, driver demanded'),CANCEL,
    ('Fares & fees','fare, price, surge, extra, charged, expensive, overcharged, toll, extra money, extra cash, higher amount, cancellation fee'),LOCATION,MONEY,HELP)
add('Payments & banking','FINANCE','banking|bank|upi|debit|credit card|loans?|transfers?|wallet|ifsc|kyc|money transfer|transaction',
    ACCESS,('Failed transfers','failed, pending, transfer, transaction, wallet, payment failed, money stuck, server down, declined, qr code, bank server, cannot pay'),
    ('Refunds & disputes','refund, money back, reversal, deducted, dispute, debited, charged twice, money lost, lost money, not credited, money deducted'),
    ('Fees & limits','limit, fee, charge, interest, penalty, loan, processing fee, convenience fee, annual fee'),PRIVACY,BUG,HELP)
add('Music streaming','MUSIC_AND_AUDIO','song|songs|playlist|playlists|podcasts?|music|shuffle|artists?|lyrics|album',
    ('Ads & paywalls','ad, advertisement, advert, commercial, paywall, premium, free version, forced ads, pay to listen, subscription required'),
    ('Playback restrictions','skip, shuffle, replay, repeat, playback, stop, pause, background, play song, audio, sound, next song, cannot play, play music, play in background, stops playing'),
    ('Billing & subscriptions',MONEY[1]+', subscription, plan'),
    ('Crashes & stability','crash, bug, glitch, hang, stuck, error, slow, not working, freeze, lag, keeps closing, force close, app closes'),
    ('Loading & offline access','load, loading, buffer, buffering, network, offline, download, internet, connection, wifi'),
    ('Playlists & queue','playlist, queue, library, add songs, liked songs, song missing, favorite songs, saved songs'),
    ('Discovery & interface','recommend, recommendation, update, search, interface, suggestion, ui, layout, home screen, algorithm, lyrics, design, suggestions'))
add('Video streaming','ENTERTAINMENT','movies?|watch|watching|streaming|series|episodes?|video|subtitles?|tv shows|television|films?',
    ('Playback & quality','playback, play, black screen, sound, audio, quality, resolution, cannot watch, not working, video quality, hd, picture, no video, no sound, screen goes black'),
    ('Buffering & network','buffering, network, internet, loading, connection, streaming, wifi, buffer, slow internet, data usage'),
    ADS,('Login & subscription','login, log in, sign in, password, otp, verify, account, logged out, premium, membership, payment, subscription, plan, paid, billing, pay, refund, household, expensive, subscribe, price, paywall, device limit'),
    ('Content availability','missing, removed, content, catalog, language, subtitles, dubbed, episode, not available, more movies, add movies, rent, rental, not showing, unavailable, no movies'),
    ('Casting & downloads','download, casting, cast, chromecast, mirroring, offline, smart tv, screen mirror, airplay'),
    ('Navigation & stability','update, interface, navigation, search, layout, ui, button, crash, bug, slow, glitch, lag, hangs, error, freeze, stuck'))
add('Gaming','GAME','games?|gameplay|gaming|fps|battle royale|battleground|multiplayer|cheaters?|hackers?|matchmaking|weapons?|skins',
    ('Performance & controls','lag, fps, frame, frame drops, stutter, ping, hang, freeze, slow, heating, overheating, graphics, crashing, optimization, optimisation, ms issue, latency, desync, hit registration, bullet registration, frame rate, rubber banding, jitter'),
    ('Device compatibility','low end, ram, incompatible, unsupported, compatibility, device support, gb ram, not supported, compatible, low spec, auto back, force close, device issue, low graphics, old device, low memory, android version, not compatible, keeps closing'),
    ('Servers & login','server, login, log in, connection, network, otp, not opening, disconnect, matchmaking, loading, internet, not working, network issue, net issue, lobby error, cannot join, lost connection, server down, timed out, time out, network problem'),
    ('Cheating & unfair play','hacker, hack, cheating, cheater, unfair, aimbot, teamers, pay to win, wallhack, hacks, aim bot, headshot hack, mod menu, teaming, script user, cheating player, speed hack, unfair match, ranked mismatch, aim assist'),
    ('Ads & purchases','ad, advertisement, promotion, diamonds, purchase, spend, money, top up, paid, expensive, recharge, diamond, cash, in app purchase, money grabbing, paywall, pay to play, loot box, microtransaction, battle pass, real money'),
    ('Account & progress loss','account, progress, lost id, ban, suspend, recover, recovery, lost account, id banned, device ban, reset, lost progress, id lost, id hacked, id suspend, id recovery, id blocked, data lost, lost my id, lost my rank, banned id'),
    ('Updates & game content','update, storage, size, resources, download failed, gb, mb, space, reinstall, new version, old version, old map, bring back, new map, remove map, old items, new character, new mode, missing map, character added, map removed, old gameplay'))
add('AI assistants','','ai|chatbot|prompts?|tokens?|llm|artificial intelligence|generative|generate|hallucinations?|answers?|responses?|ai assistant',
    ('Usage limits & paywalls','limit, quota, tokens, upgrade, free version, pay, usage, premium, subscription, paywall, expensive, free trial, rate limit, message cap, wait hours, price, cost, plan, subscribe, pay for, too many requests, free tier, message left'),
    ('Access & login','login, log in, sign in, password, otp, locked, verify, verification, account, access denied, sign up, banned, suspended, phone number, authentication, access to, age limit, under 18, age restriction, not supported in, id proof'),
    ('Payments & refunds','payment, refund, charged, deducted, transaction, money back, billing, charged twice, double payment, autopay, cancel subscription, money lost, lost money, payment failed, credit card, debit card, card declined'),
    ('Support failures','customer support, customer service, customer care, no response, no reply, support team, help desk, support ticket'),
    ('Accuracy & instructions','wrong, incorrect, accuracy, inaccurate, answer, mistake, false, lies, lying, hallucination, instructions, prompt, ignores, context, unreliable, misleading, makes up, forgets, misinformation, not follow, cannot speak, does not speak'),
    ('Feature changes','feature, removed, voice, image, upload, file, memory, model, worse, downgrade, previous version, bring back, missing, generate images, attachment, send photo, pdf, document, camera, project, gallery, old version, used to be better'),
    ('Interface & stability','interface, ui, layout, buttons, scroll, design, usability, keyboard, crash, glitch, slow, loading, freeze, hang, not working, lag, stuck, error, bug, cannot close, archive, chat history, send button, copy text, cannot send, not opening'))
add('Social media','SOCIAL','social media|followers?|reels?|timeline|social network|direct messages?|posts?|feed|group chat|messaging',
    ACCESS,('Feed & discovery','feed, recommendation, algorithm, explore, reels, posts, irrelevant, suggested, timeline'),('Messages & calls','message, call, chat, send, notification, voice note, video call, not delivered'),
    ('Content & moderation','moderation, report, removed, restriction, content, violation, appeal, shadow ban, community guidelines'),PRIVACY,ADS,BUG)
add('Travel','TRAVEL_AND_LOCAL','flights?|hotels?|train tickets?|airline|boarding|accommodation|itinerary|pnr|travel booking',
    ('Booking problems','booking, confirmation, reservation, ticket, seat, check in, availability, pnr, waitlist'),CANCEL,RETURNS,FEES,
    ('Service quality','hotel, room, dirty, hygiene, late, delay, denied entry, denied boarding, rude staff, service quality'),BUG,HELP)
add('Education','EDUCATION','courses?|lessons?|school|students?|homework|exams?|quiz|tutor|lectures?|learn languages?',
    ('Lesson quality','lesson, course, teacher, syllabus, outdated, explanation, content, incorrect answer, lecture, video quality'),
    ('Progress & grades','progress, grade, score, certificate, streak, exam, marks, quiz, test results, incorrect marking'),ACCESS,COST,ADS,BUG,HELP)
add('Fitness','HEALTH_AND_FITNESS','workout|exercise|fitness|step counter|calorie|gym|heart rate|step tracker|sleep tracking',
    ('Tracking accuracy','inaccurate, wrong, step count, tracking, distance, calorie, heart rate, sleep, missed steps'),
    ('Device sync','watch, bluetooth, pairing, sync, connect, wearable, device'),('Training plans','routine, workout, plan, exercise, coach, training, goals'),COST,ACCESS,BUG,HELP)
add('Dating','DATING','dating|swipe|dating profiles?|match with|singles|dating app',
    ('Matches & discovery','match, swipe, recommendation, distance, preferences, filter, location, nearby'),
    ('Fake profiles & scams','fake, bot, scam, fraud, catfish, spam, real people'),('Messaging','message, conversation, chat, reply, notification, send'),COST,ACCESS,PRIVACY,BUG)
add('Productivity','PRODUCTIVITY','documents?|spreadsheet|task manager|notes?|calendar|pdf|to do list|scanner|cloud storage|word processor',
    ('Data loss & sync','sync, lost, missing, deleted, not saved, backup, restore, disappeared, data loss'),('Files & sharing','file, export, import, pdf, sharing, download, upload, permission, attachment'),DESIGN,ACCESS,COST,BUG,HELP)


# Additional phrases only score reviews missed by the original rules.
# Group by category name to keep the mappings stable when categories move.
SECONDARY = {
    'Quick commerce': {
        'Wrong or missing items': 'less in quantity, missed one product, missed one item, forget to pack, forgot to pack, items missing, not recieved, glat product, गलत समान, गलत सामान भेजा, did not get all, sent the wrong, order not reached, delivered only half, received only half',
        'Cancellations & refunds': 'they cancel my order, they cancel the order, cannot able to cancel, no way to cancel, cannot cancel my order, cancel my order without, order cancel ho, order cancel nhi, order cancel nahi, option to cancel my order, option for cancel my order, no cancel option, no option to cancel, no option for cancel, no cancellation option, not able to cancel, could not cancel, cannot cancel, unable to cancel, do not cancel orders, कैंसल नहीं, कैंसिल नहीं, cancel karne, cancel nahi, cancel nhi, cancel orders without, cancelled my order without, order got cancelled, order was cancelled',
        'Product quality': 'damage product, product damage, received used product, received a used product, sent used product, used products delivered, damaged packaging, poor packaging, bad packaging, poor packing, leakage, fungal, fungus, leaking packet, broken seal, seal broken, fake items, duplicate product, dusty, open or used, already opened, spoiled food, food poisoning, out of dated',
        'Delivery time & area': 'location problem, location issue, wrong location, incorrect location, delivered to a different location, location wrong, location galt, location sahi nahi, location sahi nahin, wrong address, address wrong, address not serviceable, address not servicable, adress not servicable, not deliverable, not serviceable, not servicable, not delivering, stopped delivering, cannot deliver to, unable to deliver to, do not deliver to, do not deliver on time, does not deliver in, does not deliver to, delivery not available, unavailable at my location, not available in my area, not available in my location, not available for my location, delivery unavailable, no service in, deny doorstep, refuse doorstep, map does not work, map is very bad, not timely, delivery taking more time, delivery taking too much time, false time, delivery nahi karte, time to deliver keeps increasing, keeps changing delivery time',
        'Pricing & offers': 'price higher, prices higher, higher price, overpriced, over priced, too expensive, very expensive, more expensive, price is high, prices are high, price too high, prices too high, price is too high, high rate, rate high, rates are high, price jayada, price jyada, extra rupees, rupees extra, adding tip, hidden tip, billing mistake, coupon not available, coupon not working, discount not applied, fake discount, fake offer, misleading offer, false advertising, referral code not showing, refferal code not showing, offer not applied, discount not received',
        'Checkout & app issues': 'payment issue, payment problem, payment fails, payment failure, payment not going through, payment keeps failing, payment does not work, payment not working, cannot make payment, cannot pay, unable to pay, not able to pay, cash on delivery is not available, cash on delivery unavailable, cash on delivery not available, no cash on delivery, no option for cash on delivery, cod not available, no cod option, enable cash on delivery, need cash on delivery, add cash on delivery, cash system nahi, app is not open, app will not open, does not open, not able to open, slowly running, lagged, upload issue, cannot change address, cannot change my address, address not saved, address not updated, not user friendly, app keeps closing, app not opening',
        'Customer support': 'poor resolution, no proper help, no proper solution, no one responds, no one helps, no one is responding, no support, issue not solved, not resolved, problem not solved, problem solve nahi, no service after sale, bad after sales service, rude delivery, delivery agent refused, delivery agent rude, misbehaved, delivery agent bad behaviour, bad behaviour from the delivery, rude behaviour from the delivery',
    },
    'Gaming': {
        'Performance & controls': 'glitchy, not optimised, not optimized, cannot control, cannot able to control, control not working, controls not working, not smooth, not smuth, character stuck, character is stuck, performance issue, poor performance, low frame rate',
        'Device compatibility': 'low device, low end device, does not run on, not running on, unsupported device',
        'Updates & game content': 'old peak, old map, purana vala map, map purana, old version wapas, old version return, return old map, bring old map, old peak is gone, copying other game',
    },
    'AI assistants': {
        'Access & login': 'government id, identity check, confirm my identity, underage, under age, proof of age, asks for too much proof, ban people, confirmação de identidade',
        'Accuracy & instructions': 'not correct details, not correct information, not accurate, goes in circles, going in circles, incorrect map, illegal map, not what i asked, not what i wanted, not as requested, did not make things according to, did not do as requested, did not do what, makes things up, made up facts, incorrect details',
        'Feature changes': 'horrible update, terrible update, bad update, worse after update',
        'Interface & stability': 'dark mode, black background, app keeps stopping, glitchy, does not open',
    },
    'Music streaming': {
        'Ads & paywalls': 'iklan, horror story add, adds after, adds between, many adds, forced adds, too much adds, adds every',
        'Playback restrictions': 'autoplay, auto play, impossible to cast, cannot cast, cannot fullscreen, only plays while, only plays when, stops when',
        'Billing & subscriptions': 'too expensive, overpriced, too costly',
        'Crashes & stability': 'buggy, glitchy, nothing works, keeps stopping',
        'Loading & offline access': 'not available in my region, not available in my country',
        'Discovery & interface': 'speed dial, play button, thumbs down, same songs, filter out ai generated, cannot find songs',
    },
    'Video streaming': {
        'Playback & quality': 'brightness control, adjust brightness, too dark, skips ahead, skips back',
        'Ads & interruptions': 'too many adds, lots of advertising, too much advertising, forced advertising, many advertisements',
        'Login & subscription': 'require a phone number, requires a phone number, add a phone number, give my phone number, asks for my phone number, pide el teléfono, cannot sign in',
        'Content availability': 'more variety, same movies, limited season, add more movies, add more shows, add more series, not every movie, bring back good shows, shows removed, removing shows, removing movies, movies are really old, no new movies, no new shows, not always available, missing season, missing movie, only one season, not available in my country, varies from country, varie from country, movies missing',
        'Navigation & stability': 'uncomfortable to navigate, difficult to navigate, hard to navigate, bulky, glitchy, does not open, keeps stopping, cannot install, cannot delete this app',
    },
}

# Additional evidence for the eleven profiles evaluated in the second benchmark.
# A direct symptom takes precedence over a passing reference to an app feature.
CONTEXT = {
'Access & login': 'cannot login, cannot sign up, unable to sign up, logging me out, signs me out, logged me out, kicked me out, keeps logging out, cannot access, locked out, locked account, suspend my account, account suspended, account disabled, disabled my account, disable my account, banned my account, account banned, blocked account, account closed, account deleted, cannot register, verification failed, cannot verify, age verification, cannot activate, wallet is closed, kyc, captcha, password reset, otp not received, not receiving otp',
'Pricing & plans': 'pay, paying, paid, paywall, premium, subscription, subscribe, subscriptions, trial, price, expensive, charge, charges, charged, payment, costs, monthly, yearly, too costly, money grab, money hungry, want money, demands money, ask for money, out of energy, energy system, not free, no longer free, used to be free, without paying, have to pay, pay to, locked behind, even with premium, cannot afford, free version, auto renewal, auto renew, paid version, free features, pay walls, premium plan, cuesta, pagar, dinero',
'Stability & speed': 'crash, bug, glitch, glitchy, glithes, buggy, hang, hanging, slow, lag, freezing, freeze, lagged, slowest, not working, not opening, does not open, will not open, never works, keeps closing, keeps stopping, stopped working, stops working, technical issue, technical problem, not functioning, poor performance, technical difficulties, performance issue, server problem, not working properly, not opening properly, does not load, stuck, black screen, blank screen, not loading, takes forever, unusable, hardly usable, unresponsive, loading screen, fails to load, not responding, stopped responding, not running, khulta nhi, khul nahi, nahi khulta, nahi chal, nhi chal, on nahi ho raha, chal nahi raha, not able to use, not able to install, install nahi, नहीं खुल रहा, नहीं चल रहा, no funciona',
'Customer support': 'customer care, customer service, customer support, customer executive, support team, help desk, helpline, no support, poor support, no one responds, nobody responds, no reply, no resolution, no way to contact, no one helps, no agent, no help, no customer support, no customer care, refused to help, no proper response, did not resolve, not resolved, worst service, bad service, poor service, service is not good, service is very bad, service is bad, terrible service, customer representative, service very bad, customer services, خدمة العملاء, خدمه عملاء, servicio al cliente',
'Ads & interruptions': 'ad, advertisement, advert, pop up, popup, too many ads, full screen ads, too many adds, advertising, commercial, forced ad, ads everywhere, ads after, too many notifications, spam notifications, annoying notifications, keeps sending notifications, constantly sends notifications, notification spam, unwanted notifications, intrusive, publicidad, anuncios, iklan, werbung, reklame',
'Design & features': 'widget, dark mode, redesign, user experience, usability, customize, customisation, customization, navigation, navigate, menu, toolbar, font, formatting, format, editing, editor, edit, cursor, icon, page layout, margin, pages, table, spacing, alignment, text box, landscape, portrait, print, undo, copy and paste, copy paste, keyboard, autocorrect, spell check, zoom, scroll, screen size, desktop version, mobile version, word count, user friendly, clunky, complicated, cannot change, cannot select, please add, bring back, hard to use, difficult to use, inaccurate, incorrect, not accurate, accuracy, wrong information, wrong data',
'Delivery delays': 'delivery delay, late, waiting, delay, late delivery, waited, slow delivery, bad delivery, poor delivery, delivery is very poor, dilivery slow, delivery slow, does not deliver, never got my order, keeps getting delayed, assign delivery agent, delayed delivery, missed delivery, delivery partner not assigned, delivery date changed, first delivery attempt, delivery attempt failed, delivery attempted, order delayed, deliver hi nahi, deliver nhi, not delivered on time, arrived late, not delivered, not yet delivered, never delivered, never arrived, did not deliver, do not deliver, not delivering, not on time, delivery date, promised date, delivery time, estimated time, keeps getting postponed, postponed, rescheduled, takes too long, taking more time, every time late, too much time, more and more time, on time delivery, delivery deni nahin, delivery nahi, deliver nahi, der se, delivery boy not coming, still not received, not received my order, order not received, order has not arrived, entrega, retraso',
'Wrong or missing items': 'wrong item, wrong product, missing item, items missing, incomplete order, sent wrong, delivered wrong, received wrong, not what i ordered, did not get what i ordered, ordered veg, sent non veg, delivered non veg, not given item, not given my order, mess up the order, package is missing, wrong order, missing product, received something else, parts missing, item was missing, order was incomplete, wrong food, quantity missing, wrong size, wrong color, wrong colour, different product, galat product',
'Returns & refunds': 'refund, refunds, refunding, refunded, refund pending, money back, no refund, refused to refund, refund denied, money deducted, return request, return rejected, return pickup, replacement, exchange, not returning, no return, cannot return, return policy, not credited, paise wapas, पैसे वापस',
'Cancellations': 'cancel, cancellation, automatically cancel, cancel my order, cancel the order, order cancel, cancelled my ticket, cancelled my booking, automatically cancelled, cancelled without, forced to cancel, cancel my ride, driver cancelled, driver cancel, cancelled the ride',
'Extra fees': 'fees, charges, charged, cancellation charge, extra charge, extra money, overpriced, expensive, too costly, price hike, high price, price too high, price increase, more expensive, price changed, price change, prices are high, hidden, overcharged, high charges, delivery fees, platform charges, convenience charges, packing charges, inflated, service charges, handling charges',
'Food quality': 'stale, rotten, cold food, cold pizza, unhygienic, food poisoning, food quality, spoiled, packing not good, poor packing, bad taste, bad packaging, leaked, spillage, hair in, insect',
'Product quality': 'damage, defective, broke, fake product, counterfeit, used product, not original, poor packaging, damaged, duplicate product, stopped working, poor quality',
'Pickup & delays': 'waited, wait, delay, taking too long, too much time, takes forever, never arrived, never showed up, did not arrive, not coming, never came, no driver, not getting rides, no ride, no cars, cannot find a driver, no one accepts, not accepting, nobody accepts, no riders, not available, unable to book, cannot book',
'Driver conduct': 'driver refused, driver asked, driver asking, driver demands, driver forced, drivers ask, asked for extra, ask for extra, demanded extra, asking for extra, driver denied, driver not ready, driver behaviour, driver behavior, rude driver, driver rude, rude, abusive, threatened, misbehave, misbehaved, misconduct, unsafe, not safe, drunk, rash driving, harassment, reckless, bad behaviour, rude behaviour, driver was rude, driver was very rude',
'Fares & fees': 'fare, pricing, costly, rate high, high rates, too much money, extra amount, extra cost, charged more, double fare, paid more, overcharge, more money, high charges, high price, hidden fee, too expensive, higher price, surge pricing, cancellation charges',
'Payments & refunds': 'refund, deducted, money back, charged twice, double payment, charged for a ride, ride i never took, charged me twice, already paid, payment failed, unauthorized charge, cobrancas, cobranças',
'Failed transfers': 'payment failed, payment not received, failed payment, pending payment, payment pending, payment under process, payment processing, cannot send, cannot transfer, cannot pay, cannot make payment, not able to pay, unable to pay, unable to transfer, not sending money, payment decline, payment issue, payment problem, payment stuck, amount stuck, bank server, server issue, send money, not received money, recipient, beneficiary, transaction failed, payment nahi, payment nhi, payment fail, पेमेंट फेल, फेल्ड, पैसे नहीं',
'Refunds & disputes': 'refund, cashback, cash back, reward, scratch card, not credited, money deducted, money lost, money back, amount deducted, not refunded, पैसे कट',
'Fees & limits': 'charges, transfer limit, increase limit, convenience charges, recharge fee, extra amount, processing charges, service charge, extra charge, additional fee, fees, daily limit, चार्ज',
'Privacy & safety': 'not safe, unsafe, scam, fraud, froud, hacked, data share, data sharing, privacy, private information, sharing my data, spy, spying, stalker, harassment, predators, blackmail, personal information, keep women safe, security issue',
'Content & moderation': 'moderation, community guidelines, guidelines, violation, appeal, banned, suspension, restricted, disabled for no reason, reported, reports, inappropriate, explicit, harmful content, hate speech, offensive, adult content, ai slop, nudity, shadowban, censor, ai generated',
'Feed & discovery': 'reels, explore page, news feed, algorithm, irrelevant, recommended posts, same posts, my feed, stories, comment, recommendations',
'Messages & calls': 'cannot send, not sending, video calls, calls, not receiving messages, messages not, chat history, not delivered, group chat, direct message, texting',
'Booking problems': 'booking failed, booking error, cannot book, unable to book, wrong date, date change, confirmation not received, not confirmed, waitlisted, waiting list, booking not confirmed, double booking, seat selection, booking confirmation, seat not available',
'Service quality': 'dirty, unhygienic, horrible bus service, bad hotel, poor service, terrible service, unprofessional, rude, poor quality, not clean, denied entry, denied check in, denied boarding, refused check in, hotel refused, hotel denied, hotel was, no room, rooms were, dirty rooms, misleading, fake hotel, fake listing, delayed, bus late, bus operator, amenities',
'Lesson quality': 'teaching, faculty, pronunciation, translation, spelling, grammar, wrong answer, wrong translation, mistake, inaccurate, incorrect, explanation, exercises, learning material, wrong question, speaking practice, vocabulary, repetitive, difficult to understand, doubts, language course, pronunciation errors',
'Progress & grades': 'xp, leaderboard, streak, lost progress, reset progress, xp not updated, scores, marks, rank, result, test series, points',
'Tracking accuracy': 'gps, gps signal, drops gps, miles, mileage, pace, elevation, steps, inaccurate, wrong distance, distance, calorie count, counting, recording, record activity, does not record, not recording, missing activity, lost activity, tracking, stats, barcode scanner, inaccurate data, speed is wrong',
'Device sync': 'sync, not syncing, bluetooth, pairing, will not connect, cannot connect, connecting to, wearable, fitness tracker',
'Fake profiles & scams': 'fake, scammer, bots, catfish, scammers, fake accounts, fake profiles, fake likes, fake account, fake profile, only bots, fake people, not real, spam accounts',
'Matches & discovery': 'no matches, not getting matches, no likes, zero matches, no match, no one likes, nobody likes, not a single match, no one nearby, out of profiles, same profiles, preferences, irrelevant matches, distance filter',
'Messaging': 'cannot message, cannot chat, conversation, cannot send, no replies, not sending messages, talking to, cannot reply',
'Data loss & sync': 'lost, missing changes, corrupted, corrupt, deleted, erased, disappeared, lost my work, does not save, cannot save, will not save, did not save, not saving, not saved, save changes, changes lost, changes are lost, autosave, auto save, saved changes, failed to save, sync, upload changes, data loss, lost all, recover, unsaved, keeps deleting, previous version',
'Files & sharing': 'cannot open my document, cannot open document, cannot open file, sharing, unable to open file, cannot share, send it to my email, cannot download, cannot upload, file format, share a document, share files, not opening files, cannot attach',
}
WEAK_TERMS = set('booking book ticket room hotel reservation seat pickup driver course lesson lecture teacher device file pdf update option app plan match location charge notification account support post exercise service watch workout video contact flight address'.split())


# Travel narratives often mention the booking, hotel and help desk as background.
DOMAIN_EVIDENCE = {
    'Travel': {
        'Extra fees': 'price, pricing, fare, fares, price variation, price difference, fare difference, price hike, rate increase, discount, coupon, taxes, hidden cost, extra amount, surge, convenience fee, amount increased, misleading prices, price jumps',
        'Returns & refunds': 'deducted, refund amount, refund process, waiting for my refund, waiting for refund, not refund, refund not received, refund not given, double payment, full refund, refund status, partial refund, no money back, amount not refunded, amount deducted, did not refund, not received refund, not received my refund, not get my refund, still waiting for refund, no refund, refund issue, have not received, yet to receive the refund',
    },
    'Dating': {'Pricing & plans':'pay to win, pay to see, likes behind, see who liked, to see likes, pay for everything, wants money, money making, without premium, paid membership, expensive subscription'},
    'Ride booking': {'Driver conduct':'driver was abusive, misbehaving, driver is asking, driver is rude, driver demanded, asking more, asks for extra, extra money demanded, drivers are rude, they ask for extra, rude drivers, drivers demand'},
    'Social media': {'Ads & interruptions':'notification, notifications, too many alerts, unwanted alerts, constant alerts, constant notifications'},
}
