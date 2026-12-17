"""Individually written hard test set. NEVER used for training or model selection.

Written before any model was run. Messages are synthetic but follow real sender formats that the
generator does not contain, plus look-alikes (genuine KYC notices, credit limits, missing years,
failed payments, collect requests). No real personal data; phone numbers are non-dialable.

    python -m eval.hard_test_source      # writes data/final/hard_test.jsonl
"""
from generator.generator import ROOT, write_jsonl
from paisaparse.schema import make_label, validate


def D(amt, who=None, ac=None, bal=None, date=None, ref=None, cur="INR"):
    return make_label(type="transaction", direction="debit", amount=amt, merchant=who, account_last4=ac,
                      balance=bal, date=date, upi_ref=ref, currency=cur)


def C(amt, who=None, ac=None, bal=None, date=None, ref=None):
    return make_label(type="transaction", direction="credit", amount=amt, merchant=who, account_last4=ac,
                      balance=bal, date=date, upi_ref=ref)


def F(amt, who=None, ac=None, date=None, ref=None):
    return make_label(type="transaction", amount=amt, merchant=who, account_last4=ac, date=date, upi_ref=ref)


def O(amt=None, who=None, ac=None):
    return make_label(type="otp", amount=amt, merchant=who, account_last4=ac)


def X(ac=None, bal=None, date=None):
    return make_label(type="other", account_last4=ac, balance=bal, date=date)


def P():
    return make_label(type="promotion")


def S(reason):
    return make_label(type="scam", scam_reason=reason)


EN = [
    ("UPDATE: INR 12,450.00 debited from HDFC Bank XX3391 on 03-NOV-26. Info: ACH D- TP ACH GROWW-88213. Avl bal:INR 45,210.77", D(12450.0, "GROWW", "3391", 45210.77, "2026-11-03")),
    ("Dear SBI User, your A/c X8820-debited by Rs640.0 on 09Oct26 transfer to Selvam Tea House Ref No 628240019384. If not done by you, fwd this SMS to 567676/Call 1800000012 to block UPI -SBI", D(640.0, "Selvam Tea House", "8820", None, "2026-10-09", "628240019384")),
    ("ICICI Bank Acct XX107 debited for Rs 1899.00 on 21-Aug-26; HOTSTAR credited. UPI:623318820091. Call 1800000266 for dispute.", D(1899.0, "HOTSTAR", "107", None, "2026-08-21", "623318820091")),
    ("Spent Rs.356.5 On HDFC Bank Card 6604 At THEOBROMA FOODS On 2026-09-18:19:42:10. Not You? To Block+Reissue Call 1800000160", D(356.5, "THEOBROMA FOODS", "6604", None, "2026-09-18")),
    ("INR 5,499.00 spent using ICICI Bank Card XX2008 on 11-Jul-26 on NOISE WATCHES. Avl Limit: INR 1,94,501.00. If not you, call 1800000080.", D(5499.0, "NOISE WATCHES", "2008", None, "2026-07-11")),
    ("Alert! USD 20.00 spent on Axis Bank Card no. XX4410 at OPENAI CHATGPT SUBSCR on 02-12-26. Avl Lmt INR 83,120.45", D(20.0, "OPENAI CHATGPT SUBSCR", "4410", None, "2026-12-02", None, "USD")),
    ("Rs 2000 withdrawn at Kotak ATM K4471 via card x9912 on 30/11/2026. Avl bal Rs 611.20. Txn fee may apply.", D(2000.0, None, "9912", 611.2, "2026-11-30")),
    ("Hi! We have processed your Electricity bill payment of Rs.1,842 to Torrent Power from a/c ending 7135 on 06 Dec 2026. Ref 634077120558", D(1842.0, "Torrent Power", "7135", None, "2026-12-06", "634077120558")),
    ("A/c *6650 debited Rs.15,000 on 01-12-26 for RENT to Geetha Balan (UPI 633590127745). Bal Rs.2,18,904.10", D(15000.0, "Geetha Balan", "6650", 218904.1, "2026-12-01", "633590127745")),
    ("Your SIP instalment of Rs 5,000 in Parag Parikh Flexi Cap has been debited from a/c XX0912 on 05/10/2026.", D(5000.0, "Parag Parikh Flexi Cap", "0912", None, "2026-10-05")),
    ("Paid Rs.89 to TN METRO RAIL on 8 Dec. Wallet balance Rs.211", D(89.0, "TN METRO RAIL", None, 211.0)),
    ("Cheque no 000127 for Rs 32,750.00 drawn on your a/c XX5577 cleared on 17-06-26. Avl Bal Rs 1,02,340.00", D(32750.0, None, "5577", 102340.0, "2026-06-17")),
    ("INR 62,300.00 deposited in HDFC Bank A/c XX3391 on 30-NOV-26 for NEFT Cr-CITI0000002-QUANTIPHI ANALYTICS-SALARY. Avl bal INR 1,07,510.77", C(62300.0, "QUANTIPHI ANALYTICS", "3391", 107510.77, "2026-11-30")),
    ("Rs.1.00 credited to your a/c XX8104 by ZERODHA for bank verification on 14/09/26. Ref 625709981203", C(1.0, "ZERODHA", "8104", None, "2026-09-14", "625709981203")),
    ("Dear Customer, Acct XX107 is credited with Rs 750.00 on 04-Dec-26 from HARINI VASU. UPI:633811450029-ICICI Bank.", C(750.0, "HARINI VASU", "107", None, "2026-12-04", "633811450029")),
    ("Interest of Rs 214.00 has been credited to your savings a/c XX5577 for the quarter. Avl Bal Rs 9,871.35", C(214.0, None, "5577", 9871.35)),
    ("Your AJMAL PERFUMES order was cancelled. Refund of Rs 1,120 is credited to card ending 2008 on 19-10-2026.", C(1120.0, "AJMAL PERFUMES", "2008", None, "2026-10-19")),
    ("LPG subsidy INR 47.00 credited in a/c XXXXXX3320 on 12.11.26 -Indian Bank", C(47.0, None, "3320", None, "2026-11-12")),
    ("Payment of Rs 4,300 to Chennai Corporation Tax could not be processed on 02/12/2026 as bank server is down. Ref 633618872230. Pls try later.", F(4300.0, "Chennai Corporation Tax", None, "2026-12-02", "633618872230")),
    ("Your card XX6604 was declined for Rs 18,999 at POORVIKA MOBILES. Reason: daily limit exceeded. Change limits in app.", F(18999.0, "POORVIKA MOBILES", "6604")),
    ("Mandate for Rs 649 towards YouTube Premium was NOT honoured on 15-11-26 due to low balance in a/c XX0912.", F(649.0, "YouTube Premium", "0912", "2026-11-15")),
    ("774120 is SECRET OTP for txn of INR 3,150.00 on ICICI card XX2008 at PAYU*INDIGO. OTP valid for 10 mins. Pls do not share.", O(3150.0, "PAYU*INDIGO", "2008")),
    ("G-558201 is your verification code. Don't share your code with anyone.", O()),
    ("Dear Customer, 0913 is the OTP to reset your UPI PIN for a/c XX8820. SBI never calls to ask for OTP.", O(None, None, "8820")),
    ("E-statement for HDFC Bank card 6604: Total due Rs.23,410.00, Min due Rs.1,171.00, Due dt 02-01-27. Pay via app hdfcbk.io/HDFCBK/pay", X("6604")),
    ("Bal in A/c XX0056 as of 12-12-26 EOD is Rs. 31,027.90 (incl. uncleared funds). -Canara Bank", X("0056", 31027.9, "2026-12-12")),
    ("As per RBI norms your KYC is due for periodic updation. Visit any Federal Bank branch with Aadhaar before 31-01-27. No links are sent for KYC.", X()),
    ("Suresh Book Centre has requested Rs 450 from you on UPI. Approve only if you know them. Entering PIN will debit your account.", X()),
    ("Your Axis Bank debit card XX7135 will expire on 01/27. New card is on its way via Speed Post.", X("7135")),
    ("Big Savings Day! Rs.500 off on JioMart orders above Rs.1,999 with Canara Debit Cards. 12-14 Dec. T&C.", P()),
    ("Rs 3,00,000 can be in your account in 10 mins! Your pre-approved offer from Kotak is waiting in the app.", P()),
    ("Dear Cardholder, get 5X reward points on dining this December. No min spend. -IDFC FIRST Bank", P()),
    ("Dear SBI user your YONO acount will be block today please update your PANCARD by click here http://yono-pan88213.top", S("fake_kyc")),
    ("Hi sir this is SBI head office, your card is deactivate. share 16 digit number to 5123400911 to activate", S("account_block_threat")),
    ("TRAI: Your SIM was used in illegal ads. FIR 2231/26 registered at Andheri PS. Press 9 or call 5900112233 to speak with inspector before arrest.", S("digital_arrest")),
    ("ITR refund Rs 15,490 ready!! confirm a/c no and card cvv at http://itr-rfnd44120.site to get in 10 min", S("fake_refund")),
    ("Work 30 mins a day reviewing hotels on Google, get Rs 4,000 same day. First 3 tasks free then deposit. Telegram @hr_neha_demo", S("job_or_task")),
    ("Dear Customer your TNEB connection will be cut at 8.30 PM. Bill of last month not updated in system. Contact electricity officer 5987001122", S("utility_disconnect")),
]

HL = [
    ("Aapke SBI a/c X4471 se Rs 1,500 Balaji Motors ko transfer hue 07Dec26 ko. Ref No 634122908871. Aapne nahi kiya to 1800000012 par call karein", D(1500.0, "Balaji Motors", "4471", None, "2026-12-07", "634122908871")),
    ("Bhai recharge ho gaya! Rs.299 Vi Prepaid ke liye kat gaye, wallet me ab Rs.61 bache hain.", D(299.0, "Vi Prepaid", None, 61.0)),
    ("Paytm se Rs.45 Ramesh Pan Bhandar ko diye gaye. Order 11882. UPI Ref: 633018824410", D(45.0, "Ramesh Pan Bhandar", None, None, None, "633018824410")),
    ("HDFC card XX2219 se Rs 7,899 ki shopping hui HAIER STORE me 14-11-2026 ko. Bachi limit Rs 42,101", D(7899.0, "HAIER STORE", "2219", None, "2026-11-14")),
    ("ATM se paise nikle: Rs 10,000, a/c XX8876, 03/12/26. Khate me ab Rs 4,512.60 hain. PNB", D(10000.0, None, "8876", 4512.6, "2026-12-03")),
    ("Aapki gaadi loan ki EMI Rs 8,730 TVS Credit ne 05-12-26 ko a/c XX8876 se le li hai.", D(8730.0, "TVS Credit", "8876", None, "2026-12-05")),
    ("LIC premium Rs 2,145 bhar diya gaya hai khata XX1203 se, 20 Nov 2026. Dhanyavaad", D(2145.0, "LIC", "1203", None, "2026-11-20")),
    ("Khate XX1203 se Rs 118 SMS charge ke kate gaye 30-09-26 ko. Balance Rs 2,090.00 -BOB", D(118.0, None, "1203", 2090.0, "2026-09-30")),
    ("Aapke FASTag se Rs 85 kate, Khed Shivapur Toll, 11-12-26. FASTag balance Rs 340", D(85.0, "Khed Shivapur Toll", None, 340.0, "2026-12-11")),
    ("School fees Rs 12,000 DAV Public School ko chali gayi, UPI ref 632914407755, a/c XX4471", D(12000.0, "DAV Public School", "4471", None, None, "632914407755")),
    ("Mubarak ho! Rs 28,500 ki salary KRISHNA TEXTILES se aa gayi, a/c XX8876, 01-12-26. Balance Rs 33,012.60", C(28500.0, "KRISHNA TEXTILES", "8876", 33012.6, "2026-12-01")),
    ("Aapke khate X4471 me Rs 2,000 aaye hain PM KISAN se 15Oct26 ko -SBI", C(2000.0, "PM KISAN", "4471", None, "2026-10-15")),
    ("Salman Qureshi ne Rs 350 bheje. Seedha aapke a/c XX1203 me. UPI 634500981127", C(350.0, "Salman Qureshi", "1203", None, None, "634500981127")),
    ("Aapka cancel order ka paisa Rs 799 wapas! SNITCH ne refund kar diya 09-12-26 ko, card XX2219", C(799.0, "SNITCH", "2219", None, "2026-12-09")),
    ("Aapke a/c XX8876 me Rs 5,000 cash jama hua CDM machine se. Balance Rs 9,512.60", C(5000.0, None, "8876", 9512.6)),
    ("Cashback mila! Rs 12 aapke bank a/c XX1203 me credit ho gaye, 10 Dec ko.", C(12.0, None, "1203")),
    ("Rs 2,300 ka payment Sai Hardware ko atak gaya hai, 12-12-26. Bank se jawab nahi aaya, paisa kata to 48 ghante me wapas.", F(2300.0, "Sai Hardware", None, "2026-12-12")),
    ("Card XX2219 se Rs 1,249 ka transaction GAANA PLUS par decline hua kyunki balance kam hai.", F(1249.0, "GAANA PLUS", "2219")),
    ("Galat PIN ki wajah se Rs 600 ka UPI payment nahi ho paya. Ref 634009917723", F(600.0, None, None, None, "634009917723")),
    ("Rs 999 ka payment SonyLIV ko karne ke liye 662910 OTP use karein. Bank wale bankar koi maange to mat dena.", O(999.0, "SonyLIV")),
    ("8841 aapka Ola ride start code hai, driver ko batayein.", O()),
    ("Naye device par UPI chalu karne ka OTP 301188. A/c XX4471. Aapne nahi maanga to ignore karein.", O(None, None, "4471")),
    ("Aapke khate XX8876 me 11-12-26 tak Rs 4,512.60 hain. -PNB", X("8876", 4512.6, "2026-12-11")),
    ("Aapka passbook print karwana baki hai. Nazdiki PNB branch aayein, saath me koi ID laayein.", X()),
    ("Rs 2,499 ka bill 25-12-26 tak bharna hai, card XX2219. Late fees se bachein.", X("2219")),
    ("Dhyan dein: fraud log bijli katne ka darr dikha kar app download karwate hain. Aise message par bharosa na karein. 1930 dial karein.", X()),
    ("Cheque 000412 aapki request par rok diya gaya hai. A/c XX1203 -BOB", X("1203")),
    ("Kal raat 12 se 2 baje tak UPI seva band rahegi. Asuvidha ke liye khed hai. -SBI", X()),
    ("Diwali dhamaka! Sona kharidein Malabar Gold se aur paayein Rs 2,000 tak ki chhoot, SBI card par.", P()),
    ("Aapka CIBIL achha hai! Rs 2,50,000 tak ka loan bina guarantee. Axis app me dekhein.", P()),
    ("Credit card ka bill bada hai? 9 mahine ki aasan kist me badlein, byaj sirf 1.2% mahina. HDFC Bank", P()),
    ("Sir aapka Paytm KYC suspend ho gaya hai, 24 ghante me account band. AnyDesk download karke call karein 5811223344", S("fake_kyc")),
    ("SBI khata band hone wala hai!! apna ATM number aur PIN is number par bhejo 5700889911", S("account_block_threat")),
    ("Jio ke 10 saal pure, aapko mila 25 lakh ka inaam! Inaam vibhag ko WhatsApp karo 5622110099", S("prize_or_lottery")),
    ("Bhaiya galti se aapke PhonePe par 5000 chala gaya, hospital me hu, jaldi request accept karke PIN daal do", S("fake_refund")),
    ("Main Delhi Police Cyber cell se, aapke naam par FIR hai. 2 ghante video call par raho warna ghar se utha lenge. 5533221100", S("digital_arrest")),
    ("Didi ghar baithe pencil packing ka kaam, 30000 mahina, 650 registration fees bhejo aur maal ghar par aayega", S("job_or_task")),
    ("Priya grahak aapka bijli meter update nahi hua aaj raat 9 baje light cut. Turant sampark kare bijli adhikari 5844332211", S("utility_disconnect")),
]

HI = [
    ("आपके SBI खाते X3307 से रु 2,150 दिनांक 08Dec26 को महालक्ष्मी ट्रेडर्स को ट्रांसफर हुए। Ref No 634211870093", D(2150.0, "महालक्ष्मी ट्रेडर्स", "3307", None, "2026-12-08", "634211870093")),
    ("₹180 का भुगतान संजय ऑटो को हो गया। UPI Ref: 633477120984। वॉलेट में ₹420 बचे हैं।", D(180.0, "संजय ऑटो", None, 420.0, None, "633477120984")),
    ("कार्ड XX5518 से ₹6,240 की खरीदारी KALYAN JEWELLERS में 02-12-2026 को हुई। शेष क्रेडिट लिमिट ₹93,760", D(6240.0, "KALYAN JEWELLERS", "5518", None, "2026-12-02")),
    ("एटीएम से ₹5,000 निकाले गए, खाता XX7742, 29/11/26। खाते में अब ₹1,318.45 हैं। यूनियन बैंक", D(5000.0, None, "7742", 1318.45, "2026-11-29")),
    ("आपके ट्रैक्टर ऋण की किस्त ₹11,400 महिंद्रा फाइनेंस द्वारा 10-12-26 को खाता XX7742 से ली गई।", D(11400.0, "महिंद्रा फाइनेंस", "7742", None, "2026-12-10")),
    ("प्रधानमंत्री बीमा योजना का प्रीमियम ₹436 आपके खाते XX3307 से 31 मई 2026 को काटा गया।", D(436.0, "प्रधानमंत्री बीमा योजना", "3307", None, "2026-05-31")),
    ("खाता XX9021: न्यूनतम शेष न रखने पर ₹147.50 शुल्क काटा गया, 30-06-26। शेष ₹812.50", D(147.5, None, "9021", 812.5, "2026-06-30")),
    ("मोबाइल रिचार्ज सफल! BSNL को ₹197 दिए गए, 5 दिसंबर। Ref 633900127761", D(197.0, "BSNL", None, None, None, "633900127761")),
    ("आपने सीमा देवी को ₹3,000 भेजे हैं। खाता XX9021, 1 दिसंबर 2026, UPI 633566109928", D(3000.0, "सीमा देवी", "9021", None, "2026-12-01", "633566109928")),
    ("पानी का बिल ₹380 दिल्ली जल बोर्ड को जमा किया गया। खाता XX5518, 11.12.2026", D(380.0, "दिल्ली जल बोर्ड", "5518", None, "2026-12-11")),
    ("₹19,800 का वेतन भारत इंजीनियरिंग वर्क्स से खाता XX7742 में आया, 01-12-26। कुल शेष ₹21,118.45", C(19800.0, "भारत इंजीनियरिंग वर्क्स", "7742", 21118.45, "2026-12-01")),
    ("मनरेगा मजदूरी ₹1,946 आपके खाते XX3307 में 18/11/2026 को जमा की गई।", C(1946.0, "मनरेगा", "3307", None, "2026-11-18")),
    ("इरफान अली ने आपको ₹275 भेजे। राशि खाता XX9021 में पहुंच गई। UPI 634388200175", C(275.0, "इरफान अली", "9021", None, None, "634388200175")),
    ("आपका रद्द टिकट का पैसा ₹1,035 IRCTC ने लौटाया, 07-12-26, कार्ड XX5518", C(1035.0, "IRCTC", "5518", None, "2026-12-07")),
    ("खाता XX7742 में ₹8,000 नकद जमा। शेष राशि ₹9,318.45। यूनियन बैंक", C(8000.0, None, "7742", 9318.45)),
    ("सावधि जमा का ब्याज ₹1,560 खाता XX3307 में 30-09-2026 को जमा हुआ।", C(1560.0, None, "3307", None, "2026-09-30")),
    ("पूनम ब्यूटी पार्लर को ₹850 का भुगतान बैंक सर्वर की समस्या से पूरा नहीं हुआ। दिनांक 12-12-26", F(850.0, "पूनम ब्यूटी पार्लर", None, "2026-12-12")),
    ("अपर्याप्त शेष के कारण कार्ड XX5518 से ₹2,999 का लेनदेन BOAT LIFESTYLE पर अस्वीकृत हुआ।", F(2999.0, "BOAT LIFESTYLE", "5518")),
    ("₹500 का UPI भुगतान समय समाप्त होने से रद्द हो गया। Ref 634170093328", F(500.0, None, None, None, "634170093328")),
    ("ZEE5 को ₹499 देने के लिए OTP 720916 है। बैंक अधिकारी बनकर कोई मांगे तो भी न दें।", O(499.0, "ZEE5")),
    ("आधार सत्यापन के लिए आपका ओटीपी 553017 है। यह 10 मिनट तक मान्य है।", O()),
    ("खाता XX3307 में मोबाइल नंबर बदलने का OTP 118204 है। अनुरोध आपका नहीं है तो शाखा से संपर्क करें।", O(None, None, "3307")),
    ("13-12-26 को खाता XX9021 का शेष ₹4,087.00 है। मिनी स्टेटमेंट के लिए 1800000112 डायल करें।", X("9021", 4087.0, "2026-12-13")),
    ("आपका नया एटीएम कार्ड शाखा में आ गया है। कृपया पासबुक और आधार लेकर आएं। -पंजाब नेशनल बैंक", X()),
    ("आपकी लोन किस्त ₹11,400 की अंतिम तिथि 10-01-27 है। खाता XX7742 में पैसे रखें।", X("7742")),
    ("ध्यान दें: पैसे पाने के लिए कभी UPI PIN नहीं डालना होता। ठगों से बचें। शिकायत: 1930", X()),
    ("अनिल मोबाइल शॉप ने आपसे ₹1,200 मांगे हैं। पहचानते हों तभी स्वीकार करें। PIN डालने पर पैसा कटेगा।", X()),
    ("बैंक 25 और 26 दिसंबर को बंद रहेगा। ऑनलाइन सेवाएं चालू रहेंगी। -केनरा बैंक", X()),
    ("त्योहार का तोहफा! टाइटन की घड़ियों पर ₹1,500 तक की छूट, केवल ICICI कार्ड पर। 31 दिसंबर तक।", P()),
    ("किसान भाइयों के लिए ₹3,00,000 तक का ऋण, मात्र 4% ब्याज। आज ही अपनी शाखा में मिलें। -SBI", P()),
    ("सोने पर लोन लें, 30 मिनट में पैसा। प्रति ग्राम सबसे ज्यादा राशि। मुथूट फाइनेंस", P()),
    ("SBI योनो: आपका पैन अपडेट न होने से सेवा रुकी है। फाइल डाउनलोड करें http://yonosbi77120.xyz/pan.apk", S("fake_kyc")),
    ("आपका खाता संदिग्ध पाया गया। 1 घंटे में कार्ड नंबर और CVV न बताने पर हमेशा के लिए बंद। 5711002299", S("account_block_threat")),
    ("आपके व्हाट्सएप नंबर को 35 लाख की लॉटरी लगी है। फाइल चार्ज 5,100 जमा करें और चेक पाएं। 5688990011", S("prize_or_lottery")),
    ("PM राहत कोष से ₹5,000 वापसी मंजूर। पैसा पाने के लिए कलेक्ट रिक्वेस्ट पर PIN डालें http://pmrahat20931.site", S("fake_refund")),
    ("आपका बेटा पुलिस हिरासत में है। केस रफा-दफा करना हो तो तुरंत 50,000 भेजें। इंस्पेक्टर 5522334455", S("digital_arrest")),
    ("होटल को 5 स्टार रेटिंग दो, हर रेटिंग पर 50 रुपये पाओ। रोज 3000 की कमाई। टेलीग्राम पर मैसेज करें @task_demo_in", S("job_or_task")),
    ("बिजली विभाग: आपका कनेक्शन रात 10 बजे काटा जाएगा। तुरंत 10 रुपये जमा कर बिल अपडेट कराएं। अधिकारी 5866554433", S("utility_disconnect")),
]

TA = [
    ("உங்கள் SBI கணக்கு X6612 இலிருந்து ரூ.1,320 07Dec26 அன்று வேலன் மளிகை க்கு அனுப்பப்பட்டது. Ref No 634109927718", D(1320.0, "வேலன் மளிகை", "6612", None, "2026-12-07", "634109927718")),
    ("₹60 ராஜா டீ கடை க்கு செலுத்தப்பட்டது. UPI Ref: 633720019945. வாலட் இருப்பு ₹140", D(60.0, "ராஜா டீ கடை", None, 140.0, None, "633720019945")),
    ("கார்டு XX4093 மூலம் THE CHENNAI SILKS இல் ₹8,450 க்கு வாங்கியுள்ளீர்கள், 24-10-2026. மீதி கிரெடிட் லிமிட் ₹61,550", D(8450.0, "THE CHENNAI SILKS", "4093", None, "2026-10-24")),
    ("ஏடிஎம் மூலம் ₹3,000 எடுக்கப்பட்டது, கணக்கு XX2285, 02/12/26. கணக்கில் ₹917.30 மீதம் உள்ளது. இந்தியன் வங்கி", D(3000.0, None, "2285", 917.3, "2026-12-02")),
    ("நகைக் கடன் தவணை ₹4,600 முத்தூட் ஃபைனான்ஸ் க்கு 08-12-26 அன்று கணக்கு XX2285 இலிருந்து எடுக்கப்பட்டது.", D(4600.0, "முத்தூட் ஃபைனான்ஸ்", "2285", None, "2026-12-08")),
    ("TNEB மின் கட்டணம் ₹1,276 வெற்றிகரமாக செலுத்தப்பட்டது. கணக்கு XX6612, 10 டிசம்பர் 2026.", D(1276.0, "TNEB", "6612", None, "2026-12-10")),
    ("கணக்கு XX7708: குறைந்தபட்ச இருப்பு இல்லாததால் ₹177 கட்டணம் கழிக்கப்பட்டது, 30-09-26. இருப்பு ₹523.00", D(177.0, None, "7708", 523.0, "2026-09-30")),
    ("ரீசார்ஜ் முடிந்தது! Airtel Xstream க்கு ₹349 செலுத்தினீர்கள், 6 டிசம்பர். Ref 634011228897", D(349.0, "Airtel Xstream", None, None, None, "634011228897")),
    ("நீங்கள் மாலதி சேகர் க்கு ₹2,500 அனுப்பினீர்கள். கணக்கு XX7708, 3 டிசம்பர் 2026, UPI 633788201164", D(2500.0, "மாலதி சேகர்", "7708", None, "2026-12-03", "633788201164")),
    ("பள்ளி கட்டணம் ₹9,500 வித்யா மந்திர் க்கு கணக்கு XX4093 இலிருந்து 01.12.2026 அன்று செலுத்தப்பட்டது", D(9500.0, "வித்யா மந்திர்", "4093", None, "2026-12-01")),
    ("சம்பளம் வந்தாச்சு! ASHOK LEYLAND இடமிருந்து ₹31,200 கணக்கு XX2285 இல், 30-11-26. இருப்பு ₹32,117.30", C(31200.0, "ASHOK LEYLAND", "2285", 32117.3, "2026-11-30")),
    ("மகளிர் உரிமைத் தொகை ₹1,000 உங்கள் கணக்கு XX7708 இல் 15/11/2026 அன்று வரவு வைக்கப்பட்டது.", C(1000.0, "மகளிர் உரிமைத் தொகை", "7708", None, "2026-11-15")),
    ("அப்துல் ரஹீம் உங்களுக்கு ₹420 அனுப்பினார். கணக்கு XX6612 இல் சேர்ந்தது. UPI 634299017753", C(420.0, "அப்துல் ரஹீம்", "6612", None, None, "634299017753")),
    ("ரத்து செய்த டிக்கெட் பணம் ₹890 SETC திருப்பி கொடுத்தது, 05-12-26, கார்டு XX4093", C(890.0, "SETC", "4093", None, "2026-12-05")),
    ("கணக்கு XX2285 இல் ₹6,000 ரொக்கமாக டெபாசிட் செய்யப்பட்டது. இருப்பு ₹6,917.30", C(6000.0, None, "2285", 6917.3)),
    ("நிலையான வைப்பு வட்டி ₹2,030 கணக்கு XX6612 இல் 30-09-2026 அன்று வரவானது.", C(2030.0, None, "6612", None, "2026-09-30")),
    ("அம்மன் எலக்ட்ரிக்கல்ஸ் க்கு ₹1,750 கட்டணம் சர்வர் கோளாறால் முடிக்கப்படவில்லை. தேதி 11-12-26", F(1750.0, "அம்மன் எலக்ட்ரிக்கல்ஸ்", None, "2026-12-11")),
    ("போதிய இருப்பு இல்லாததால் கார்டு XX4093 மூலம் SUN NXT இல் ₹799 பரிவர்த்தனை நிராகரிக்கப்பட்டது.", F(799.0, "SUN NXT", "4093")),
    ("₹650 UPI கட்டணம் நேரம் முடிந்ததால் ரத்தானது. Ref 634188290036", F(650.0, None, None, None, "634188290036")),
    ("AHA TAMIL க்கு ₹365 செலுத்த OTP 449027. வங்கி அதிகாரி என்று சொன்னாலும் கொடுக்காதீர்கள்.", O(365.0, "AHA TAMIL")),
    ("ஆதார் சரிபார்ப்புக்கான உங்கள் ஓடிபி 830155. 10 நிமிடங்கள் செல்லுபடியாகும்.", O()),
    ("கணக்கு XX6612 இல் மொபைல் எண் மாற்ற OTP 275913. நீங்கள் கோரவில்லை என்றால் கிளையை அணுகவும்.", O(None, None, "6612")),
    ("12-12-26 அன்று கணக்கு XX7708 இருப்பு ₹3,461.00. மினி ஸ்டேட்மென்டுக்கு 1800000425 ஐ அழைக்கவும்.", X("7708", 3461.0, "2026-12-12")),
    ("உங்கள் புதிய ஏடிஎம் கார்டு கிளைக்கு வந்துள்ளது. பாஸ்புக் மற்றும் ஆதாருடன் வரவும். -இந்தியன் வங்கி", X()),
    ("கடன் தவணை ₹4,600 கடைசி நாள் 08-01-27. கணக்கு XX2285 இல் பணம் வைத்திருக்கவும்.", X("2285")),
    ("கவனம்: பணம் பெற UPI PIN தேவையில்லை. மோசடிக்காரர்களிடம் ஏமாறாதீர்கள். புகார்: 1930", X()),
    ("குமார் சைக்கிள் மார்ட் உங்களிடம் ₹700 கோரியுள்ளது. தெரிந்தவர் என்றால் மட்டும் ஏற்கவும். PIN போட்டால் பணம் கழியும்.", X()),
    ("பொங்கல் விடுமுறை: ஜனவரி 14, 15 வங்கி கிளைகள் மூடப்படும். ஆன்லைன் சேவை உண்டு. -கனரா வங்கி", X()),
    ("தீபாவளி சலுகை! GRT ஜுவல்லர்ஸ் இல் ₹3,000 வரை தள்ளுபடி, HDFC கார்டுக்கு மட்டும். 31 வரை.", P()),
    ("விவசாயிகளுக்கு ₹3,00,000 வரை கடன், 4% வட்டி மட்டுமே. உங்கள் கிளையில் கேளுங்கள். -இந்தியன் வங்கி", P()),
    ("தங்க நகைக்கு உடனடி கடன், கிராமுக்கு அதிக தொகை. 15 நிமிடத்தில் பணம். மணப்புரம் ஃபைனான்ஸ்", P()),
    ("SBI YONO: பான் அப்டேட் செய்யாததால் சேவை நிறுத்தம். இந்த ஆப்பை இன்ஸ்டால் செய்யவும் http://yonopan66120.xyz/kyc.apk", S("fake_kyc")),
    ("உங்கள் வங்கி கணக்கு சந்தேகத்தில் உள்ளது. 1 மணி நேரத்தில் கார்டு எண், CVV சொல்லாவிட்டால் நிரந்தரமாக மூடப்படும். 5733441100", S("account_block_threat")),
    ("உங்கள் வாட்ஸ்அப் எண்ணுக்கு 25 லட்சம் லாட்டரி விழுந்துள்ளது! கோப்பு கட்டணம் 4,500 அனுப்பி காசோலை பெறவும். 5699887700", S("prize_or_lottery")),
    ("மின் கட்டணம் கூடுதலாக செலுத்தியுள்ளீர்கள், ₹1,900 திரும்ப பெற கலெக்ட் ரிக்வெஸ்டில் PIN போடவும் http://tnrefund30912.site", S("fake_refund")),
    ("உங்கள் மகன் போலீஸ் காவலில் உள்ளான். வழக்கு போடாமல் இருக்க உடனே 40,000 அனுப்பவும். இன்ஸ்பெக்டர் 5544332200", S("digital_arrest")),
    ("ஹோட்டலுக்கு ரேட்டிங் கொடுத்தால் தலா 50 ரூபாய். தினமும் 3000 சம்பாதிக்கலாம். டெலிகிராமில் மெசேஜ் செய்யவும் @velai_demo", S("job_or_task")),
    ("மின் வாரியம்: இன்று இரவு 10 மணிக்கு இணைப்பு துண்டிப்பு. உடனே 10 ரூபாய் கட்டி பில்லை அப்டேட் செய்யவும். அதிகாரி 5877665544", S("utility_disconnect")),
]


def build() -> list[dict]:
    rows = []
    for lang, items in (("en", EN), ("hi-Latn", HL), ("hi", HI), ("ta", TA)):
        for i, (sms, label) in enumerate(items):
            assert not validate(label), (sms, validate(label))
            rows.append({"id": f"hard-{lang}-{i:03d}", "lang": lang, "category": "hard", "template_id": None,
                         "sms": sms, "label": label})
    return rows


if __name__ == "__main__":
    out = build()
    write_jsonl(ROOT / "data/final/hard_test.jsonl", out)
    print(len(out), "rows")
