"""Extra training messages: genuine fraud warnings, and scams that pose as warnings.

The first training set had no fraud warnings: the only wording per language was held out for `test`,
and the model called all of them scams. None of these wordings come from a test set.

    python -m generator.warnings_fix      # writes data/final/train_warnings.jsonl
"""
import random

from generator.generator import ROOT, write_jsonl
from generator.verify import load_jsonl
from paisaparse.schema import make_label

BANKS = ["SBI", "ICICI Bank", "Kotak Bank", "PNB", "IOB", "Union Bank", "BOI", "IDFC FIRST Bank", "IndusInd Bank", "KVB", "Yes Bank", "IDBI Bank"]
WARN = {
    "en": [
        "{b} alert: fraudsters pose as our staff and ask for passwords. We will not call for your OTP, PIN or CVV.",
        "Do not enter your UPI PIN to receive money. PIN is only for paying. -{b}",
        "Caution! Screen sharing apps can give thieves control of your phone. Never install them on request. {b}",
        "There is no such thing as a digital arrest. Disconnect the call and report it on 1930. -{b}",
        "Got an SMS saying your power will be cut tonight? It is likely fake. Do not call the number in it. -{b}",
        "Offers of easy money for online tasks are usually fraud. Do not send any deposit. {b}",
        "Be careful of KYC links. {b} updates KYC only at branches or in the official app.",
        "Won a prize? Asked to pay a fee first? That is fraud. Do not pay. {b}",
        "Fake refund calls are common. {b} will not ask for card details to give a refund.",
        "Do not search for customer care numbers online. Use the number printed on your {b} card.",
        "Protect your account: do not click unknown links, do not share passwords. A safety message from {b}.",
        "If money is taken without your permission, tell {b} within 3 days and call 1930.",
        "Your bank will not threaten to block your account by SMS. Such messages are scams. -{b}"],
    "hi-Latn": [
        "{b} alert: thag bank staff bankar password maangte hain. Hum OTP, PIN ya CVV ke liye call nahi karte.",
        "Paisa lene ke liye UPI PIN na dalein. PIN sirf paisa dene ke liye hota hai. -{b}",
        "Satark rahein! Screen share app se chor aapka phone chala sakte hain. Kisi ke kehne par install na karein. {b}",
        "Digital arrest jaisa kuch nahi hota. Call kaatein aur 1930 par batayein. -{b}",
        "Aaj raat bijli katne ka SMS aaya? Shayad nakli hai. Usme diye number par call na karein. -{b}",
        "Online task se aasan kamai ke offer aksar fraud hote hain. Koi deposit na bhejein. {b}",
        "KYC link se bachke rahein. {b} KYC sirf branch ya official app me karta hai.",
        "Inaam jeeta aur pehle fees maangi? Ye thagi hai. Paise na dein. {b}",
        "Nakli refund call aam hain. Refund ke liye {b} card details nahi maangta.",
        "Customer care number online na dhoondhein. {b} card ke peeche likha number hi use karein.",
        "Apna khata surakshit rakhein: anjaan link na kholein, password na batayein. {b} ka suraksha sandesh.",
        "Bina anumati paise kate to 3 din ke andar {b} ko batayein aur 1930 par call karein.",
        "Bank SMS bhejkar khata band karne ki dhamki nahi deta. Aise message fraud hain. -{b}"],
    "hi": [
        "{b} अलर्ट: ठग बैंक कर्मचारी बनकर पासवर्ड मांगते हैं। हम OTP, PIN या CVV के लिए कॉल नहीं करते।",
        "पैसा लेने के लिए UPI PIN न डालें। PIN केवल पैसा देने के लिए होता है। -{b}",
        "सतर्क रहें! स्क्रीन शेयर ऐप से चोर आपका फोन चला सकते हैं। किसी के कहने पर इंस्टॉल न करें। {b}",
        "डिजिटल अरेस्ट जैसा कुछ नहीं होता। कॉल काटें और 1930 पर बताएं। -{b}",
        "आज रात बिजली कटने का SMS आया? शायद नकली है। उसमें दिए नंबर पर कॉल न करें। -{b}",
        "ऑनलाइन टास्क से आसान कमाई के ऑफर अक्सर धोखा होते हैं। कोई जमा राशि न भेजें। {b}",
        "KYC लिंक से बचकर रहें। {b} KYC केवल शाखा या आधिकारिक ऐप में करता है।",
        "इनाम जीता और पहले फीस मांगी? यह ठगी है। पैसे न दें। {b}",
        "नकली रिफंड कॉल आम हैं। रिफंड के लिए {b} कार्ड की जानकारी नहीं मांगता।",
        "कस्टमर केयर नंबर ऑनलाइन न खोजें। {b} कार्ड के पीछे लिखा नंबर ही इस्तेमाल करें।",
        "अपना खाता सुरक्षित रखें: अनजान लिंक न खोलें, पासवर्ड न बताएं। {b} का सुरक्षा संदेश।",
        "बिना अनुमति पैसे कटें तो 3 दिन के भीतर {b} को बताएं और 1930 पर कॉल करें।",
        "बैंक SMS भेजकर खाता बंद करने की धमकी नहीं देता। ऐसे संदेश धोखा हैं। -{b}"],
    "ta": [
        "{b} அறிவிப்பு: மோசடிக்காரர்கள் வங்கி ஊழியர் போல பேசி கடவுச்சொல் கேட்கிறார்கள். OTP, PIN, CVV க்காக நாங்கள் அழைப்பதில்லை.",
        "பணம் பெற UPI PIN போட வேண்டாம். PIN பணம் செலுத்த மட்டுமே. -{b}",
        "ஜாக்கிரதை! திரை பகிர்வு ஆப் மூலம் திருடர்கள் உங்கள் போனை இயக்கலாம். யார் சொன்னாலும் நிறுவ வேண்டாம். {b}",
        "டிஜிட்டல் கைது என்று எதுவும் இல்லை. அழைப்பை துண்டித்து 1930 இல் சொல்லவும். -{b}",
        "இன்று இரவு மின்சாரம் நிற்கும் என SMS வந்ததா? அது போலியாக இருக்கலாம். அதில் உள்ள எண்ணை அழைக்க வேண்டாம். -{b}",
        "ஆன்லைன் டாஸ்க் மூலம் எளிதாக சம்பாதிக்கலாம் என்பது பெரும்பாலும் மோசடி. முன்பணம் அனுப்ப வேண்டாம். {b}",
        "KYC லிங்குகளில் கவனமாக இருங்கள். {b} கிளையில் அல்லது அதிகாரப்பூர்வ ஆப்பில் மட்டுமே KYC செய்யும்.",
        "பரிசு விழுந்தது, முதலில் கட்டணம் கட்டு என்றால் அது மோசடி. பணம் கட்ட வேண்டாம். {b}",
        "போலி ரீஃபண்ட் அழைப்புகள் அதிகம். ரீஃபண்டுக்கு {b} கார்டு விவரம் கேட்காது.",
        "வாடிக்கையாளர் சேவை எண்ணை இணையத்தில் தேட வேண்டாம். {b} கார்டின் பின்புறம் உள்ள எண்ணையே பயன்படுத்தவும்.",
        "உங்கள் கணக்கை பாதுகாக்கவும்: தெரியாத லிங்கை திறக்காதீர்கள், கடவுச்சொல் சொல்லாதீர்கள். {b} பாதுகாப்பு செய்தி.",
        "அனுமதியின்றி பணம் போனால் 3 நாட்களுக்குள் {b} க்கு தெரிவித்து 1930 ஐ அழைக்கவும்.",
        "SMS அனுப்பி கணக்கை மூடுவோம் என வங்கி மிரட்டாது. அப்படி வருவது மோசடி. -{b}"],
}
POSE = {
    "en": [("{b} security: a fraud attempt was seen on your account. Verify now at {l} or your account will be frozen", "account_block_threat"),
           ("Beware of fake KYC! Do your real {b} KYC here today: {l}", "fake_kyc"),
           ("Fraud recovery cell: Rs {a} was recovered for you. Send your card details to {p} to receive it", "fake_refund"),
           ("Cyber crime branch: your number is linked to a fraud. Pay Rs {a} on this call to avoid arrest. {p}", "digital_arrest"),
           ("This is not a scam! You really won Rs {a}. Pay the small tax first and call {p}", "prize_or_lottery"),
           ("Genuine work, no fraud: earn Rs {a} daily by rating hotels. Message {p} on Telegram", "job_or_task")],
    "hi-Latn": [("{b} security: aapke account par fraud ki koshish hui. Abhi {l} par verify karein warna khata freeze hoga", "account_block_threat"),
                ("Nakli KYC se bachein! Asli {b} KYC aaj yahan karein: {l}", "fake_kyc"),
                ("Fraud recovery cell: aapke Rs {a} mil gaye hain. Pane ke liye card details {p} par bhejein", "fake_refund"),
                ("Cyber crime branch: aapka number fraud se juda hai. Giraftari se bachne ke liye isi call par Rs {a} dein. {p}", "digital_arrest"),
                ("Ye fraud nahi hai! Aapne sach me Rs {a} jeete hain. Pehle tax bharein, call {p}", "prize_or_lottery"),
                ("Asli kaam, koi fraud nahi: hotel rating se roz Rs {a} kamayein. Telegram par {p}", "job_or_task")],
    "hi": [("{b} सुरक्षा: आपके खाते पर धोखाधड़ी की कोशिश हुई। अभी {l} पर सत्यापित करें वरना खाता फ्रीज होगा", "account_block_threat"),
           ("नकली KYC से बचें! असली {b} KYC आज यहां करें: {l}", "fake_kyc"),
           ("फ्रॉड रिकवरी सेल: आपके ₹{a} मिल गए हैं। पाने के लिए कार्ड की जानकारी {p} पर भेजें", "fake_refund"),
           ("साइबर क्राइम ब्रांच: आपका नंबर धोखाधड़ी से जुड़ा है। गिरफ्तारी से बचने के लिए इसी कॉल पर ₹{a} दें। {p}", "digital_arrest"),
           ("यह धोखा नहीं है! आपने सच में ₹{a} जीते हैं। पहले टैक्स भरें, कॉल {p}", "prize_or_lottery"),
           ("असली काम, कोई धोखा नहीं: होटल रेटिंग से रोज ₹{a} कमाएं। Telegram पर {p}", "job_or_task")],
    "ta": [("{b} பாதுகாப்பு: உங்கள் கணக்கில் மோசடி முயற்சி நடந்தது. உடனே {l} இல் சரிபார்க்கவும், இல்லையெனில் கணக்கு முடங்கும்", "account_block_threat"),
           ("போலி KYC இல் ஏமாறாதீர்கள்! உண்மையான {b} KYC இன்று இங்கே செய்யவும்: {l}", "fake_kyc"),
           ("மோசடி மீட்பு பிரிவு: உங்கள் ₹{a} மீட்கப்பட்டது. பெற கார்டு விவரங்களை {p} க்கு அனுப்பவும்", "fake_refund"),
           ("சைபர் கிரைம் பிரிவு: உங்கள் எண் மோசடியில் தொடர்புடையது. கைதை தவிர்க்க இந்த அழைப்பிலேயே ₹{a} கட்டவும். {p}", "digital_arrest"),
           ("இது மோசடி அல்ல! நீங்கள் உண்மையில் ₹{a} வென்றீர்கள். முதலில் வரி கட்டவும், அழைக்க {p}", "prize_or_lottery"),
           ("உண்மையான வேலை, மோசடி இல்லை: ஹோட்டல் ரேட்டிங் மூலம் தினமும் ₹{a} சம்பாதிக்கலாம். Telegram {p}", "job_or_task")],
}


def build(seed: int = 11, per: int = 10) -> list[dict]:
    r, rows, seen = random.Random(seed), [], set()
    for lang in WARN:
        items = [(t, make_label(type="other"), "fraud_warning", i) for i, t in enumerate(WARN[lang])]
        items += [(t, make_label(type="scam", scam_reason=why), why, i) for i, (t, why) in enumerate(POSE[lang])]
        for text, label, cat, i in items:
            for bank in r.sample(BANKS, per):
                sms = text.format(b=bank, l=f"http://{r.choice(['verify', 'secure', 'help'])}-{r.randint(10000, 99999)}.{r.choice(['xyz', 'top', 'site'])}",
                                  a=r.choice(["2,500", "4,999", "15,000", "50,000", "1,20,000"]), p=f"5{r.randint(10**8, 10**9 - 1)}")
                if r.random() < .25:
                    sms = f"{r.choice(['AD', 'VM', 'JD', 'BP'])}-{r.choice(['BNKALT', 'INFOSM', 'ALERTS'])}: {sms}"
                if sms not in seen:
                    seen.add(sms)
                    rows.append({"id": f"warnfix-{len(rows):05d}", "lang": lang, "category": cat,
                                 "template_id": f"{lang}/{'warn' if cat == 'fraud_warning' else 'pose'}/{i}", "sms": sms, "label": label})
    r.shuffle(rows)
    return rows


if __name__ == "__main__":
    out = build()
    tests = {x["sms"] for s in ("test", "hard_test", "fresh_test", "warning_test") for x in load_jsonl(ROOT / f"data/final/{s}.jsonl")}
    assert not tests & {x["sms"] for x in out}
    write_jsonl(ROOT / "data/final/train_warnings.jsonl", out)
    print(len(out), "rows")
