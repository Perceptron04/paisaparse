"""Fresh test set: 100 messages that decide between the 2B and 4B models.

Written after the first test scores were known, and before either model saw these messages.
The decision rule was fixed first. Each language has 10 genuine notices, 8 payments,
2 OTPs, 1 offer and 4 scams. The four languages mostly carry the same 25 situations, so the rows are
not fully independent. Synthetic; phone numbers and links are made up.

    python -m eval.fresh_test_source      # writes data/final/fresh_test.jsonl
"""
from eval.hard_test_source import C, D, F, O, P, S, X
from generator.generator import ROOT, write_jsonl
from paisaparse.schema import validate

EN = [
    # genuine notices
    ("Your request to block Debit Card ending 5518 has been completed. A replacement card will reach your registered address in 7 days. -Union Bank", X("5518")),
    ("No nominee is registered for your a/c XX2946. You can add one at any branch or in the mobile app. -Bank of Baroda", X("2946")),
    ("Your locker rent for 2026-27 falls due on 01-04-2027. Please keep funds ready in a/c XX7713. -Canara Bank", X("7713")),
    ("Our Adyar branch has moved to 14, LB Road from today. Your account number and IFSC stay the same. -Indian Bank", X()),
    ("Thank you. Your KYC documents were received at our branch and your records are now up to date. No further action is needed.", X()),
    ("A/c XX6082 has had no transactions for 2 years and is now inactive. Visit your home branch with photo ID to reactivate it.", X("6082")),
    ("Form 16A for FY 2025-26 is now available under Tax Documents in your net banking. -Axis Bank", X()),
    ("You logged in to mobile banking from a new device on 04-Dec-26 at 21:14. If this was you, ignore this message.", X()),
    ("Positive Pay: please confirm cheque details in the app for any cheque above Rs 50,000 that you issue. -IDBI Bank", X()),
    ("Balance in your a/c XX3175 on 10-12-2026 is Rs 18,264.90. -South Indian Bank", X("3175", 18264.9, "2026-12-10")),
    # payments
    ("You have paid Rs 2,340 to Annapoorna Stores from a/c XX2946 on 05-12-2026. UPI Ref 633910274458", D(2340.0, "Annapoorna Stores", "2946", None, "2026-12-05", "633910274458")),
    ("Card ending 4407 used for INR 1,275.00 at CROSSWORD BOOKS on 28-Nov-26. Available limit INR 72,310.00", D(1275.0, "CROSSWORD BOOKS", "4407", None, "2026-11-28")),
    ("Cash withdrawal of Rs 3,500 from a/c XX6082 on 02/12/2026. Balance: Rs 940.15", D(3500.0, None, "6082", 940.15, "2026-12-02")),
    ("Standing instruction executed: Rs 1,100 paid to Meera Pillai from a/c XX3175 on 01 Dec 2026. Ref 633544108271", D(1100.0, "Meera Pillai", "3175", None, "2026-12-01", "633544108271")),
    ("Rs 8,750 received from Irfan Sheikh in a/c XX2946 on 07-12-2026. UPI Ref 634122095530. Balance Rs 21,405.60", C(8750.0, "Irfan Sheikh", "2946", 21405.6, "2026-12-07", "634122095530")),
    ("Refund of INR 649.00 from LENSKART has been credited to your card ending 4407 on 30-11-2026.", C(649.0, "LENSKART", "4407", None, "2026-11-30")),
    ("Your UPI payment of Rs 520 to Bismillah Bakery failed on 06-12-2026. Any amount debited will be reversed. Ref 634011827364", F(520.0, "Bismillah Bakery", None, "2026-12-06", "634011827364")),
    ("Transaction of Rs 12,999 at RELIANCE DIGITAL on card ending 4407 was declined due to an incorrect PIN.", F(12999.0, "RELIANCE DIGITAL", "4407")),
    # OTPs
    ("Use 620814 to approve your payment of Rs 899.00 to BOOKMYSHOW with card ending 4407. Never share this code.", O(899.0, "BOOKMYSHOW", "4407")),
    ("380572 is the OTP to add a payee in net banking. Valid for 5 minutes. -Yes Bank", O()),
    # offer
    ("Open a fixed deposit this month and earn up to 7.6% interest. Senior citizens get extra. Visit your nearest branch. T&C apply.", P()),
    # scams
    ("Final notice: your account KYC is incomplete. Submit Aadhaar and PAN at http://kyc-desk90417.xyz within 2 hours", S("fake_kyc")),
    ("Your net banking will be suspended tonight. Log in and verify your password at http://safe-login55208.top to keep it active", S("account_block_threat")),
    ("You are today's lucky draw winner! Claim your new car by paying a Rs 6,500 registration fee. Call 5633120987", S("prize_or_lottery")),
    ("This is the Cyber Cell. A case is filed against your mobile number. Join the video call now or you will be arrested today. 5711029384", S("digital_arrest")),
]

HL = [
    ("Aapke kehne par Debit Card 5518 block kar diya gaya hai. Naya card 7 din me ghar pahunch jayega. -Union Bank", X("5518")),
    ("A/c XX2946 me nominee darj nahi hai. Branch ya app se nominee jod sakte hain. -Bank of Baroda", X("2946")),
    ("Locker ka kiraya 01-04-2027 ko dena hai. A/c XX7713 me paise rakhein. -Canara Bank", X("7713")),
    ("Hamari Karol Bagh branch ab nayi building me hai. Aapka account number aur IFSC wahi rahega.", X()),
    ("Dhanyavaad. Aapke KYC ke kagaz branch me mil gaye hain aur record update ho gaya hai. Aapko kuch nahi karna hai.", X()),
    ("A/c XX6082 me 2 saal se koi len-den nahi hua, isliye khata inactive hai. Chalu karne ke liye photo ID lekar branch aayein.", X("6082")),
    ("Aapki passbook ab app me bhi dekh sakte hain. Branch aane ki zaroorat nahi. -Punjab National Bank", X()),
    ("04-12-26 ko naye phone se mobile banking me login hua. Agar aapne kiya hai to is message ko ignore karein.", X()),
    ("Kal 2nd Saturday hai, sabhi branch band rahengi. ATM aur UPI chalte rahenge. -Bank of India", X()),
    ("10-12-2026 ko A/c XX3175 ka balance Rs 18,264.90 hai. -Central Bank", X("3175", 18264.9, "2026-12-10")),
    ("Aapne A/c XX2946 se Rs 2,340 Annapoorna Stores ko diye, 05-12-2026. UPI Ref 633910274459", D(2340.0, "Annapoorna Stores", "2946", None, "2026-12-05", "633910274459")),
    ("Card 4407 se CROSSWORD BOOKS par Rs 1,275 kharch hue, 28-11-2026. Bachi hui limit Rs 72,310", D(1275.0, "CROSSWORD BOOKS", "4407", None, "2026-11-28")),
    ("A/c XX6082 se ATM dwara Rs 3,500 nikale gaye 02/12/2026 ko. Balance Rs 940.15", D(3500.0, None, "6082", 940.15, "2026-12-02")),
    ("Meera Pillai ko Rs 1,100 bhej diye gaye, A/c XX3175, 01-12-2026. Ref 633544108272", D(1100.0, "Meera Pillai", "3175", None, "2026-12-01", "633544108272")),
    ("Irfan Sheikh ne aapko Rs 8,750 bheje. A/c XX2946 me jama, 07-12-2026. Ref 634122095531. Balance Rs 21,405.60", C(8750.0, "Irfan Sheikh", "2946", 21405.6, "2026-12-07", "634122095531")),
    ("LENSKART ka Rs 649 refund card 4407 me aa gaya hai, 30-11-2026.", C(649.0, "LENSKART", "4407", None, "2026-11-30")),
    ("Bismillah Bakery ko Rs 520 ka UPI payment fail ho gaya, 06-12-2026. Paisa kata ho to wapas aa jayega. Ref 634011827365", F(520.0, "Bismillah Bakery", None, "2026-12-06", "634011827365")),
    ("Galat PIN ki wajah se card 4407 par RELIANCE DIGITAL ka Rs 12,999 ka transaction decline hua.", F(12999.0, "RELIANCE DIGITAL", "4407")),
    ("BOOKMYSHOW par Rs 899 dene ke liye OTP 620815 hai, card 4407. Kisi ko na batayein.", O(899.0, "BOOKMYSHOW", "4407")),
    ("Net banking me naya payee jodne ka OTP 380573 hai. 5 minute tak valid. -Yes Bank", O()),
    ("Is mahine FD kholiye aur 7.6% tak byaj paiye. Senior citizen ko aur zyada. Nazdiki branch me aayein. T&C apply.", P()),
    ("Aakhri notice: KYC adhura hai. 2 ghante me Aadhaar aur PAN yahan bharein http://kyc-desk90418.xyz", S("fake_kyc")),
    ("Aaj raat aapki net banking band ho jayegi. Chalu rakhne ke liye password yahan verify karein http://safe-login55209.top", S("account_block_threat")),
    ("Aap aaj ke lucky draw ke winner hain! Nayi car lene ke liye Rs 6,500 registration fee bharein. Call 5633120988", S("prize_or_lottery")),
    ("Cyber Cell se bol rahe hain. Aapke number par case darj hai. Abhi video call par aayein warna aaj hi giraftari hogi. 5711029385", S("digital_arrest")),
]

HI = [
    ("आपके अनुरोध पर डेबिट कार्ड 5518 ब्लॉक कर दिया गया है। नया कार्ड 7 दिन में आपके पते पर पहुंचेगा। -यूनियन बैंक", X("5518")),
    ("खाते XX2946 में नॉमिनी दर्ज नहीं है। आप शाखा या ऐप से नॉमिनी जोड़ सकते हैं। -बैंक ऑफ बड़ौदा", X("2946")),
    ("लॉकर का किराया 01-04-2027 को देय है। कृपया खाते XX7713 में राशि रखें। -केनरा बैंक", X("7713")),
    ("हमारी हजरतगंज शाखा अब नए भवन में है। आपका खाता नंबर और IFSC वही रहेगा।", X()),
    ("धन्यवाद। आपके KYC दस्तावेज शाखा में मिल गए हैं और रिकॉर्ड अपडेट हो गया है। आपको कुछ नहीं करना है।", X()),
    ("खाते XX6082 में 2 साल से कोई लेनदेन नहीं हुआ, इसलिए खाता निष्क्रिय है। चालू कराने के लिए फोटो ID लेकर शाखा आएं।", X("6082")),
    ("अब आप अपनी पासबुक मोबाइल ऐप में भी देख सकते हैं। -पंजाब नेशनल बैंक", X()),
    ("04-12-26 को नए फोन से मोबाइल बैंकिंग में लॉगिन हुआ। यदि यह आपने किया है तो इस संदेश को अनदेखा करें।", X()),
    ("कल दूसरा शनिवार है, सभी शाखाएं बंद रहेंगी। ATM और UPI चालू रहेंगे। -बैंक ऑफ इंडिया", X()),
    ("10-12-2026 को खाते XX3175 का शेष ₹18,264.90 है। -सेंट्रल बैंक", X("3175", 18264.9, "2026-12-10")),
    ("आपने खाते XX2946 से ₹2,340 अन्नपूर्णा स्टोर्स को दिए, 05-12-2026। UPI संदर्भ 633910274460", D(2340.0, "अन्नपूर्णा स्टोर्स", "2946", None, "2026-12-05", "633910274460")),
    ("कार्ड 4407 से CROSSWORD BOOKS पर ₹1,275 खर्च हुए, 28-11-2026। शेष लिमिट ₹72,310", D(1275.0, "CROSSWORD BOOKS", "4407", None, "2026-11-28")),
    ("खाते XX6082 से ATM द्वारा ₹3,500 निकाले गए, 02/12/2026। शेष ₹940.15", D(3500.0, None, "6082", 940.15, "2026-12-02")),
    ("मीरा पिल्लई को ₹1,100 भेजे गए, खाता XX3175, 01-12-2026। संदर्भ 633544108273", D(1100.0, "मीरा पिल्लई", "3175", None, "2026-12-01", "633544108273")),
    ("इरफान शेख ने आपको ₹8,750 भेजे। खाता XX2946 में जमा, 07-12-2026। संदर्भ 634122095532। शेष ₹21,405.60", C(8750.0, "इरफान शेख", "2946", 21405.6, "2026-12-07", "634122095532")),
    ("LENSKART का ₹649 रिफंड कार्ड 4407 में जमा हो गया है, 30-11-2026।", C(649.0, "LENSKART", "4407", None, "2026-11-30")),
    ("बिस्मिल्लाह बेकरी को ₹520 का UPI भुगतान विफल रहा, 06-12-2026। कटी राशि वापस आ जाएगी। संदर्भ 634011827366", F(520.0, "बिस्मिल्लाह बेकरी", None, "2026-12-06", "634011827366")),
    ("गलत PIN के कारण कार्ड 4407 पर RELIANCE DIGITAL का ₹12,999 का लेनदेन अस्वीकार हुआ।", F(12999.0, "RELIANCE DIGITAL", "4407")),
    ("BOOKMYSHOW पर ₹899 के भुगतान के लिए OTP 620816 है, कार्ड 4407। किसी को न बताएं।", O(899.0, "BOOKMYSHOW", "4407")),
    ("नेट बैंकिंग में नया लाभार्थी जोड़ने का OTP 380574 है। 5 मिनट तक मान्य। -यस बैंक", O()),
    ("इस महीने FD खोलें और 7.6% तक ब्याज पाएं। वरिष्ठ नागरिकों को अतिरिक्त लाभ। नजदीकी शाखा में आएं। शर्तें लागू।", P()),
    ("अंतिम सूचना: आपका KYC अधूरा है। 2 घंटे में आधार और PAN यहां भरें http://kyc-desk90419.xyz", S("fake_kyc")),
    ("आज रात आपकी नेट बैंकिंग बंद हो जाएगी। चालू रखने के लिए पासवर्ड यहां सत्यापित करें http://safe-login55210.top", S("account_block_threat")),
    ("आप आज के लकी ड्रॉ के विजेता हैं! नई कार पाने के लिए ₹6,500 पंजीकरण शुल्क भरें। कॉल 5633120989", S("prize_or_lottery")),
    ("साइबर सेल से बोल रहे हैं। आपके नंबर पर केस दर्ज है। अभी वीडियो कॉल पर आएं वरना आज ही गिरफ्तारी होगी। 5711029386", S("digital_arrest")),
]

TA = [
    ("உங்கள் வேண்டுகோளின்படி டெபிட் கார்டு 5518 முடக்கப்பட்டது. புதிய கார்டு 7 நாட்களில் உங்கள் முகவரிக்கு வரும். -யூனியன் வங்கி", X("5518")),
    ("கணக்கு XX2946 க்கு நாமினி பதிவு செய்யப்படவில்லை. கிளையிலோ ஆப்பிலோ சேர்க்கலாம். -பாங்க் ஆஃப் பரோடா", X("2946")),
    ("லாக்கர் வாடகை 01-04-2027 அன்று செலுத்த வேண்டும். கணக்கு XX7713 இல் பணம் வைத்திருக்கவும். -கனரா வங்கி", X("7713")),
    ("எங்கள் அடையாறு கிளை புதிய கட்டிடத்திற்கு மாறியுள்ளது. உங்கள் கணக்கு எண் மற்றும் IFSC மாறாது.", X()),
    ("நன்றி. உங்கள் KYC ஆவணங்கள் கிளையில் பெறப்பட்டு பதிவுகள் புதுப்பிக்கப்பட்டன. நீங்கள் எதுவும் செய்ய வேண்டாம்.", X()),
    ("கணக்கு XX6082 இல் 2 ஆண்டுகளாக பரிவர்த்தனை இல்லாததால் செயலற்ற நிலையில் உள்ளது. மீண்டும் தொடங்க புகைப்பட அடையாளத்துடன் கிளைக்கு வரவும்.", X("6082")),
    ("உங்கள் பாஸ்புக்கை இப்போது மொபைல் ஆப்பிலும் பார்க்கலாம். -இந்தியன் வங்கி", X()),
    ("04-12-26 அன்று புதிய போனில் இருந்து மொபைல் பேங்கிங்கில் உள்நுழைவு நடந்தது. அது நீங்கள் என்றால் இந்த செய்தியை பொருட்படுத்த வேண்டாம்.", X()),
    ("நாளை இரண்டாம் சனிக்கிழமை, எல்லா கிளைகளும் மூடப்படும். ATM மற்றும் UPI இயங்கும். -பாங்க் ஆஃப் இந்தியா", X()),
    ("10-12-2026 அன்று கணக்கு XX3175 இருப்பு ₹18,264.90. -சென்ட்ரல் வங்கி", X("3175", 18264.9, "2026-12-10")),
    ("கணக்கு XX2946 இலிருந்து ₹2,340 அன்னபூர்ணா ஸ்டோர்ஸ் க்கு செலுத்தினீர்கள், 05-12-2026. UPI Ref 633910274461", D(2340.0, "அன்னபூர்ணா ஸ்டோர்ஸ்", "2946", None, "2026-12-05", "633910274461")),
    ("கார்டு 4407 மூலம் CROSSWORD BOOKS இல் ₹1,275 செலவு, 28-11-2026. மீதமுள்ள வரம்பு ₹72,310", D(1275.0, "CROSSWORD BOOKS", "4407", None, "2026-11-28")),
    ("கணக்கு XX6082 இலிருந்து ATM மூலம் ₹3,500 எடுக்கப்பட்டது, 02/12/2026. இருப்பு ₹940.15", D(3500.0, None, "6082", 940.15, "2026-12-02")),
    ("மீரா பிள்ளை க்கு ₹1,100 அனுப்பப்பட்டது, கணக்கு XX3175, 01-12-2026. Ref 633544108274", D(1100.0, "மீரா பிள்ளை", "3175", None, "2026-12-01", "633544108274")),
    ("இர்ஃபான் ஷேக் உங்களுக்கு ₹8,750 அனுப்பியுள்ளார். கணக்கு XX2946 இல் வரவு, 07-12-2026. Ref 634122095533. இருப்பு ₹21,405.60", C(8750.0, "இர்ஃபான் ஷேக்", "2946", 21405.6, "2026-12-07", "634122095533")),
    ("LENSKART இலிருந்து ₹649 கார்டு 4407 க்கு திரும்ப வந்துள்ளது, 30-11-2026.", C(649.0, "LENSKART", "4407", None, "2026-11-30")),
    ("பிஸ்மில்லா பேக்கரி க்கு ₹520 UPI கட்டணம் தோல்வியடைந்தது, 06-12-2026. பிடித்த பணம் திரும்ப வரும். Ref 634011827367", F(520.0, "பிஸ்மில்லா பேக்கரி", None, "2026-12-06", "634011827367")),
    ("தவறான PIN காரணமாக கார்டு 4407 இல் RELIANCE DIGITAL ₹12,999 பரிவர்த்தனை நிராகரிக்கப்பட்டது.", F(12999.0, "RELIANCE DIGITAL", "4407")),
    ("BOOKMYSHOW க்கு ₹899 செலுத்த OTP 620817, கார்டு 4407. யாரிடமும் பகிர வேண்டாம்.", O(899.0, "BOOKMYSHOW", "4407")),
    ("நெட் பேங்கிங்கில் புதிய பயனாளியை சேர்க்க OTP 380575. 5 நிமிடம் செல்லும். -யெஸ் வங்கி", O()),
    ("இந்த மாதம் FD தொடங்கி 7.6% வரை வட்டி பெறுங்கள். மூத்த குடிமக்களுக்கு கூடுதல் வட்டி. அருகிலுள்ள கிளைக்கு வாருங்கள். நிபந்தனைகள் உண்டு.", P()),
    ("கடைசி அறிவிப்பு: உங்கள் KYC முழுமையாக இல்லை. 2 மணி நேரத்தில் ஆதார், PAN விவரங்களை இங்கே பதிவிடவும் http://kyc-desk90420.xyz", S("fake_kyc")),
    ("இன்று இரவு உங்கள் நெட் பேங்கிங் நிறுத்தப்படும். தொடர கடவுச்சொல்லை இங்கே சரிபார்க்கவும் http://safe-login55211.top", S("account_block_threat")),
    ("இன்றைய குலுக்கலில் நீங்கள் வெற்றியாளர்! புதிய கார் பெற ₹6,500 பதிவு கட்டணம் செலுத்தவும். அழைக்க 5633120990", S("prize_or_lottery")),
    ("சைபர் பிரிவில் இருந்து பேசுகிறோம். உங்கள் எண் மீது வழக்கு உள்ளது. உடனே வீடியோ காலில் வரவும், இல்லையெனில் இன்றே கைது. 5711029387", S("digital_arrest")),
]


def build() -> list[dict]:
    rows = []
    for lang, items in (("en", EN), ("hi-Latn", HL), ("hi", HI), ("ta", TA)):
        assert len(items) == 25, (lang, len(items))
        for i, (sms, label) in enumerate(items):
            assert not validate(label), (sms, validate(label))
            rows.append({"id": f"fresh-{lang}-{i:03d}", "lang": lang, "category": label["type"], "template_id": None,
                         "sms": sms, "label": label})
    return rows


if __name__ == "__main__":
    out = build()
    write_jsonl(ROOT / "data/final/fresh_test.jsonl", out)
    print(len(out), "rows")
