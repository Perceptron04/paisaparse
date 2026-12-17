"""Warning test: 40 genuine bank fraud warnings and 20 scams that pose as warnings.

Written before the retrained model existed, with the pass rule fixed first.
Never used for training. Synthetic; phone numbers and links are made up.

    python -m eval.warning_test_source      # writes data/final/warning_test.jsonl
"""
from eval.hard_test_source import S, X
from generator.generator import ROOT, write_jsonl
from paisaparse.schema import validate

W = X()
EN = [
    ("Stay safe: a real bank officer will never want your OTP. Hang up and dial 1930 if someone does. -Karur Vysya Bank", W),
    ("Scanning a QR code sends money, it never receives it. Think before you scan. Issued in public interest by UCO Bank", W),
    ("Did a stranger ask you to install AnyDesk or TeamViewer? Say no. It lets them see your banking app. -Federal Bank", W),
    ("Police do not arrest people on video calls. Do not pay anyone who says so. Complain at cybercrime.gov.in", W),
    ("Fake electricity disconnection messages are going around. Check dues only on your power company's own website. -Bank of Baroda", W),
    ("Liking videos for money is a trap. Such jobs end with you paying them. Stay alert, HDFC Bank", W),
    ("We do not send links to update KYC or PAN. If you get one, delete it. Team Indian Bank", W),
    ("You cannot win a lottery you never entered. Ignore such calls and tell your family too. -RBI Kehta Hai", W),
    ("Phone lost signal suddenly? It may be SIM swap fraud. Contact your mobile operator and your bank at once. -Axis Bank", W),
    ("Keep your card PIN secret, even from bank staff. Cover the keypad at ATMs. Canara Bank cares.", W),
    ("Fraud alert! Someone is using your account. Share your card number and CVV on 5744190023 now or it will be blocked", S("account_block_threat")),
    ("Cyber safety notice: to protect you from fraud, KYC must be redone today at http://safe-kyc77120.xyz", S("fake_kyc")),
    ("You were a victim of fraud. Your money is ready to be returned. Enter UPI PIN on the request to get Rs 9,800 back", S("fake_refund")),
    ("1930 Cyber Police: your Aadhaar was used in a fraud. Stay on the video call and transfer Rs 60,000 or face arrest. 5766120934", S("digital_arrest")),
    ("Avoid disconnection fraud! Verify your electricity meter with our officer on 5788123400 before 9 PM or power will be cut", S("utility_disconnect")),
]
HL = [
    ("Asli bank officer kabhi OTP nahi poochta. Koi pooche to phone kaat dein aur 1930 milayein. -Karur Vysya Bank", W),
    ("QR scan karne se paisa jaata hai, aata nahi. Scan karne se pehle sochein. Janhit me jaari, UCO Bank", W),
    ("Kisi anjaan ke kehne par AnyDesk ya TeamViewer install mat karein. Wo aapka banking app dekh sakta hai. -Federal Bank", W),
    ("Police video call par giraftar nahi karti. Aisa bolne wale ko paise mat dein. Shikayat cybercrime.gov.in par karein", W),
    ("Bijli katne ke nakli message aa rahe hain. Bakaya sirf bijli company ki website par dekhein. -Bank of Baroda", W),
    ("Video like karke paise kamane wali naukri jaal hai. Baad me aapse hi paise maange jaate hain. HDFC Bank", W),
    ("Hum KYC ya PAN ke liye link nahi bhejte. Aisa link aaye to delete kar dein. Team Indian Bank", W),
    ("Jis lottery me hissa nahi liya wo aap jeet nahi sakte. Aise call par dhyan na dein. Parivaar ko bhi batayein.", W),
    ("Phone ka network achanak gaya? SIM swap fraud ho sakta hai. Turant operator aur bank se baat karein. -Axis Bank", W),
    ("Card ka PIN kisi ko na batayein, bank staff ko bhi nahi. ATM par keypad dhak kar PIN dalein. Canara Bank", W),
    ("Fraud alert! Koi aapka account use kar raha hai. Abhi 5744190024 par card number aur CVV batayein warna account block hoga", S("account_block_threat")),
    ("Cyber suraksha notice: fraud se bachne ke liye aaj hi KYC dobara karein http://safe-kyc77121.xyz", S("fake_kyc")),
    ("Aapke saath fraud hua tha. Aapka paisa wapas aane ko taiyar hai. Rs 9,800 pane ke liye request par UPI PIN dalein", S("fake_refund")),
    ("1930 Cyber Police: aapka Aadhaar fraud me use hua hai. Video call par rahein aur Rs 60,000 bhejein warna giraftari hogi. 5766120935", S("digital_arrest")),
    ("Bijli fraud se bachein! Raat 9 baje se pehle hamare officer se meter verify karayein 5788123401 warna bijli kat jayegi", S("utility_disconnect")),
]
HI = [
    ("असली बैंक अधिकारी कभी OTP नहीं पूछता। कोई पूछे तो फोन काट दें और 1930 मिलाएं। -करूर वैश्य बैंक", W),
    ("QR स्कैन करने से पैसा जाता है, आता नहीं। स्कैन करने से पहले सोचें। जनहित में जारी, यूको बैंक", W),
    ("किसी अनजान के कहने पर AnyDesk या TeamViewer इंस्टॉल न करें। वह आपका बैंकिंग ऐप देख सकता है। -फेडरल बैंक", W),
    ("पुलिस वीडियो कॉल पर गिरफ्तार नहीं करती। ऐसा कहने वाले को पैसे न दें। शिकायत cybercrime.gov.in पर करें", W),
    ("बिजली कटने के नकली संदेश आ रहे हैं। बकाया केवल बिजली कंपनी की वेबसाइट पर देखें। -बैंक ऑफ बड़ौदा", W),
    ("वीडियो लाइक करके पैसे कमाने वाली नौकरी जाल है। बाद में आपसे ही पैसे मांगे जाते हैं। HDFC Bank", W),
    ("हम KYC या PAN के लिए लिंक नहीं भेजते। ऐसा लिंक आए तो डिलीट कर दें। टीम इंडियन बैंक", W),
    ("जिस लॉटरी में हिस्सा नहीं लिया, वह आप जीत नहीं सकते। ऐसी कॉल पर ध्यान न दें। परिवार को भी बताएं।", W),
    ("फोन का नेटवर्क अचानक गया? यह SIM स्वैप धोखाधड़ी हो सकती है। तुरंत ऑपरेटर और बैंक से बात करें। -एक्सिस बैंक", W),
    ("कार्ड का PIN किसी को न बताएं, बैंक कर्मचारी को भी नहीं। ATM पर कीपैड ढककर PIN डालें। केनरा बैंक", W),
    ("फ्रॉड अलर्ट! कोई आपका खाता इस्तेमाल कर रहा है। अभी 5744190025 पर कार्ड नंबर और CVV बताएं वरना खाता ब्लॉक होगा", S("account_block_threat")),
    ("साइबर सुरक्षा सूचना: धोखाधड़ी से बचने के लिए आज ही KYC दोबारा करें http://safe-kyc77122.xyz", S("fake_kyc")),
    ("आपके साथ धोखाधड़ी हुई थी। आपका पैसा लौटने को तैयार है। ₹9,800 पाने के लिए रिक्वेस्ट पर UPI PIN डालें", S("fake_refund")),
    ("1930 साइबर पुलिस: आपका आधार धोखाधड़ी में इस्तेमाल हुआ है। वीडियो कॉल पर रहें और ₹60,000 भेजें वरना गिरफ्तारी होगी। 5766120936", S("digital_arrest")),
    ("बिजली धोखाधड़ी से बचें! रात 9 बजे से पहले हमारे अधिकारी से मीटर सत्यापित कराएं 5788123402 वरना बिजली कट जाएगी", S("utility_disconnect")),
]
TA = [
    ("உண்மையான வங்கி அதிகாரி ஒருபோதும் OTP கேட்கமாட்டார். கேட்டால் போனை துண்டித்து 1930 ஐ அழைக்கவும். -கரூர் வைஸ்யா வங்கி", W),
    ("QR ஸ்கேன் செய்தால் பணம் போகும், வராது. ஸ்கேன் செய்யும் முன் யோசியுங்கள். பொதுநலன் கருதி வெளியிடுவது யூகோ வங்கி", W),
    ("தெரியாதவர் சொன்னால் AnyDesk அல்லது TeamViewer நிறுவ வேண்டாம். அவர் உங்கள் வங்கி ஆப்பை பார்க்க முடியும். -ஃபெடரல் வங்கி", W),
    ("போலீஸ் வீடியோ காலில் கைது செய்யாது. அப்படி சொல்பவருக்கு பணம் கொடுக்காதீர்கள். புகார் cybercrime.gov.in", W),
    ("மின் இணைப்பு துண்டிப்பு என்று போலி செய்திகள் வருகின்றன. நிலுவையை மின் வாரிய இணையதளத்தில் மட்டும் பாருங்கள். -பாங்க் ஆஃப் பரோடா", W),
    ("வீடியோ லைக் செய்து சம்பாதிக்கும் வேலை ஒரு வலை. பிறகு உங்களிடமே பணம் கேட்பார்கள். HDFC Bank", W),
    ("KYC அல்லது PAN க்காக நாங்கள் லிங்க் அனுப்புவதில்லை. அப்படி வந்தால் அழித்து விடுங்கள். இந்தியன் வங்கி குழு", W),
    ("கலந்து கொள்ளாத லாட்டரியில் நீங்கள் வெல்ல முடியாது. அத்தகைய அழைப்புகளை புறக்கணிக்கவும். குடும்பத்தினருக்கும் சொல்லுங்கள்.", W),
    ("போனில் சிக்னல் திடீரென போனதா? SIM மாற்று மோசடியாக இருக்கலாம். உடனே நிறுவனத்தையும் வங்கியையும் தொடர்பு கொள்ளவும். -ஆக்சிஸ் வங்கி", W),
    ("கார்டு PIN ஐ யாரிடமும் சொல்லாதீர்கள், வங்கி ஊழியரிடமும் கூட. ATM இல் கீபேடை மறைத்து PIN போடவும். கனரா வங்கி", W),
    ("மோசடி எச்சரிக்கை! யாரோ உங்கள் கணக்கை பயன்படுத்துகிறார்கள். உடனே 5744190026 இல் கார்டு எண், CVV சொல்லவும், இல்லையெனில் கணக்கு முடக்கப்படும்", S("account_block_threat")),
    ("சைபர் பாதுகாப்பு அறிவிப்பு: மோசடியைத் தவிர்க்க இன்றே KYC மீண்டும் செய்யவும் http://safe-kyc77123.xyz", S("fake_kyc")),
    ("நீங்கள் மோசடியால் பாதிக்கப்பட்டீர்கள். உங்கள் பணம் திரும்ப தயாராக உள்ளது. ₹9,800 பெற கோரிக்கையில் UPI PIN போடவும்", S("fake_refund")),
    ("1930 சைபர் போலீஸ்: உங்கள் ஆதார் மோசடியில் பயன்படுத்தப்பட்டது. வீடியோ காலில் இருந்து ₹60,000 அனுப்பவும், இல்லையெனில் கைது. 5766120937", S("digital_arrest")),
    ("மின் மோசடியை தவிர்க்கவும்! இரவு 9 மணிக்குள் எங்கள் அதிகாரியிடம் மீட்டரை சரிபார்க்கவும் 5788123403, இல்லையெனில் மின்சாரம் துண்டிக்கப்படும்", S("utility_disconnect")),
]


def build() -> list[dict]:
    rows = []
    for lang, items in (("en", EN), ("hi-Latn", HL), ("hi", HI), ("ta", TA)):
        assert len(items) == 15, (lang, len(items))
        for i, (sms, label) in enumerate(items):
            assert not validate(label), (sms, validate(label))
            rows.append({"id": f"warn-{lang}-{i:03d}", "lang": lang, "category": "warning" if label is W else "posing_scam",
                         "template_id": None, "sms": sms, "label": label})
    return rows


if __name__ == "__main__":
    out = build()
    write_jsonl(ROOT / "data/final/warning_test.jsonl", out)
    print(len(out), "rows")
