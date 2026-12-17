"""English and Hinglish templates.

The LAST template of each (category, language) is held out: it is only used for the test split,
so test measures generalisation to unseen wording and not template memorisation.

Slots that set a label: {amt} {bal} {acct} {merchant} {person} {vpa} {employer} {lender} {biller} {date} {ref} {usd}
Distractor slots (label stays null): {lim} {due} {shortdate} {offer} {phone} {link} {otp} {time} {pct} {bank} {case}
"""
EN = {
"debit": [
 "{amt} debited from A/c {acct} on {date}. Avl Bal {bal}. Not you? Call {phone} -{bank}",
 "Dear Customer, your account {acct} has been debited by {amt} on {date} towards {merchant}. Available balance: {bal}. {bank}",
 "Acct {acct} debited with {amt} on {date}; {merchant} credited. Call {phone} for dispute. {bank}",
 "ALERT: You've spent {amt} from {bank} a/c {acct} at {merchant} on {shortdate}. Bal: {bal}",
 "{bank}: Withdrawal of {amt} from your savings account {acct} processed {date}. Closing balance {bal}."],
"credit": [
 "{amt} credited to A/c {acct} on {date}. Avl Bal {bal} -{bank}",
 "Dear Customer, salary of {amt} from {employer} has been credited to your a/c {acct} on {date}. Bal {bal}",
 "Your A/c {acct} is credited with {amt} on {date} by NEFT from {employer}. Ref No {ref}. {bank}",
 "{bank}: Cash deposit of {amt} received in account {acct}. Balance is now {bal}.",
 "Good news! {employer} deposited {amt} in your {bank} account {acct} dated {date}. Total available: {bal}"],
"upi_sent": [
 "Sent {amt} From {bank} A/C {acct} To {person} On {date} Ref {ref} Not You? Call {phone}",
 "Dear UPI user A/C {acct} debited by {amt} on date {date} trf to {merchant} Refno {ref}. If not u? call {phone}. -{bank}",
 "{amt} paid to {vpa} via UPI from a/c {acct}. UPI Ref: {ref}. {bank}",
 "UPI txn of {amt} to {merchant} successful. Ref {ref}, {date} {time}. Avl bal {bal}",
 "You transferred {amt} to {person} using UPI on {date}. Transaction ID {ref}. Debited from {acct} - {bank}"],
"upi_recv": [
 "{amt} received in A/c {acct} from {person} via UPI on {date}. UPI Ref {ref}. -{bank}",
 "Dear Customer, A/c {acct} credited by {amt} on {date} trf from {vpa} Ref No {ref} -{bank}",
 "{person} has sent you {amt} on UPI. Ref no. {ref}. Amount credited to {acct}.",
 "Received! {amt} from {person} in your {bank} account {acct}. Bal {bal}. UPI ref {ref}",
 "UPI credit alert: {person} paid {amt} into a/c {acct}, {date}. RRN {ref}. Updated bal {bal}"],
"card": [
 "{amt} spent on {bank} Card {acct} at {merchant} on {date}. Avl Lmt: {lim}. Not you? SMS BLOCK to {phone}",
 "Your {bank} Credit Card ending {acct} was used for {amt} at {merchant} on {date}. Available limit {lim}.",
 "Thank you for using {bank} Debit Card {acct} for {amt} at {merchant} on {date}. Avl bal {bal}",
 "{usd} spent on {bank} Card {acct} at {merchant} on {date}. Avl Lmt {lim}",
 "Transaction alert: {merchant} charged {amt} to your card {acct} ({date}). Remaining credit limit is {lim}. {bank}"],
"atm": [
 "{amt} withdrawn from ATM using card {acct} on {date}. Avl Bal {bal}. Not you? Call {phone} -{bank}",
 "Cash withdrawal of {amt} from a/c {acct} at {bank} ATM on {date} {time}. Bal {bal}",
 "ATM WDL {amt} A/c {acct} {date} Avl Bal {bal} {bank}",
 "You took out {amt} in cash at an ATM on {date} with {bank} card {acct}. Balance left: {bal}"],
"emi": [
 "EMI of {amt} for {lender} loan debited from A/c {acct} on {date}. Avl Bal {bal} -{bank}",
 "{amt} auto-debited from a/c {acct} on {date} towards {merchant} autopay. UMN active. {bank}",
 "Your NACH mandate for {lender} of {amt} was processed on {date} from account {acct}. -{bank}",
 "{bank}: Standing instruction executed. {lender} has collected {amt} from {acct} on {date}."],
"refund": [
 "Refund of {amt} from {merchant} credited to your card {acct} on {date}. -{bank}",
 "{amt} refunded by {merchant} to A/c {acct}. Ref {ref}. Avl bal {bal}",
 "Dear Customer, reversal of {amt} for txn at {merchant} is credited in a/c {acct} on {date}. {bank}",
 "{merchant} has returned {amt} to your {bank} account {acct} on {date}. Ref: {ref}."],
"failed": [
 "Your UPI payment of {amt} to {merchant} failed on {date}. If debited, amount will be refunded in 3 days. -{bank}",
 "Txn of {amt} at {merchant} on card {acct} declined due to insufficient funds. {bank}",
 "Transaction of {amt} from A/c {acct} could not be completed. Ref {ref}. Please retry. -{bank}",
 "Payment unsuccessful: {amt} to {person} on {date} did not go through. Any amount deducted is auto-reversed."],
"otp": [
 "{otp} is the OTP for txn of {amt} at {merchant} on your {bank} card {acct}. Valid for 5 mins. Do not share with anyone.",
 "OTP is {otp} for login to {bank} NetBanking. Never share OTP, PIN or CVV. Bank never calls for it.",
 "Use {otp} to authorise UPI registration for a/c {acct}. Do NOT share this code. -{bank}",
 "{otp} is your one time password to add beneficiary {person}. If not requested call {phone}. {bank}",
 "Your verification code: {otp}. Payment of {amt} to {merchant} is waiting for approval. Keep this code private. {bank}"],
"promo": [
 "Get {pct} cashback upto {offer} at {merchant} with {bank} Cards! Valid till {due}. T&C apply",
 "Upgrade to {bank} Platinum Credit Card. Lifetime free + {offer} voucher. Apply now on the {bank} app. T&C",
 "Festive offer! Flat {pct} off on {merchant} when you pay by UPI. Min order {offer}. Offer ends {due}.",
 "{bank} FD rates now {pct} p.a. Book online from {offer}. Visit nearest branch or app. TnC apply.",
 "Shop on {merchant} this weekend and save {pct} using your {bank} card. Max discount {offer}. Terms apply."],
"loan_offer": [
 "Pre-approved Personal Loan of {offer} at {pct} p.a. for you! Apply on the {bank} app. T&C apply",
 "Need funds? Get an instant loan upto {offer} from {bank}. No paperwork. Check eligibility in app. T&C",
 "Dear Customer, convert your card spends to EMI at {pct}. Loan of {offer} also available. {bank}",
 "You are eligible for a {bank} home loan top-up of {offer}. Interest from {pct}. Talk to your branch today."],
"other_balance": [
 "Available balance in A/c {acct} as on {date} is {bal}. -{bank}",
 "Your {bank} a/c {acct} balance is {bal} as of {date}. Dial {phone} for mini statement.",
 "{bank} balance enquiry: account {acct} holds {bal} on {date}."],
"other_notice": [
 "Your {bank} Credit Card {acct} statement is ready. Total due {offer}, pay by {due}. Ignore if paid.",
 "Reminder: EMI of {offer} is due on {due}. Please keep sufficient balance in A/c {acct}. -{bank}",
 "Dear Customer, KYC update is due for a/c {acct}. Please visit your nearest {bank} branch with ID proof. We never ask for details by link or call.",
 "Your cheque book for a/c {acct} has been dispatched. {bank}",
 "{bank} services will be unavailable on {due} from 1 AM to 4 AM due to maintenance. Regret inconvenience.",
 "Your electricity bill of {offer} from {biller} is due on {due}. Pay on the official app or at any counter.",
 "Debit card {acct} has been activated for online use as you requested in the app. -{bank}",
 "Your complaint no {case} is registered with {bank}. We will respond within 7 working days.",
 "Beware of fraud! {bank} never asks for OTP, PIN or KYC over call or links. Report fraud on 1930."],
"fake_kyc": [
 "Dear customer your {bank} KYC has expired. Update now {link} else account will be closed today",
 "{bank} ALERT: PAN card not updated in your account. Click {link} to update immediately",
 "Ur {bank} netbanking KYC pending!! Complete in 24hrs {link} or call {phone}",
 "Your e-KYC verification is incomplete. Submit Aadhaar and PAN at {link} before tonight to continue {bank} services"],
"account_block_threat": [
 "Your {bank} account {acct} will be BLOCKED today. Verify now: {link}",
 "Dear user, your debit card is suspended due to suspicious activity. Call {phone} to reactivate immediately",
 "URGENT: {bank} a/c frozen. Login {link} and confirm your password to unblock",
 "We noticed unusual login. Your {bank} account is on hold, restore access in 2 hours at {link}"],
"prize_or_lottery": [
 "Congratulations! You have won {offer} in KBC lucky draw. Call {phone} to claim your prize",
 "Your mobile number won {offer} lottery. Send bank details to claim {link}",
 "You are selected for a free iPhone by {merchant}! Pay {offer} delivery fee here {link}",
 "Winner alert!! Reward of {offer} reserved in your name. Pay small processing tax to release: {link}"],
"fake_refund": [
 "Your income tax refund of {offer} is approved. Submit account details at {link}",
 "You have a pending refund of {offer} from {merchant}. Enter UPI PIN to receive money {link}",
 "{offer} sent to you by mistake. Please return it to {phone} or accept the request and enter your PIN",
 "Refund dept: your {offer} could not be credited. Scan QR and enter PIN to get it now. Help {phone}"],
"digital_arrest": [
 "CBI notice: your Aadhaar is linked to money laundering case {case}. Call {phone} now or face arrest",
 "Your parcel contains illegal drugs. Customs case {case} filed. Join video call with officer {phone} immediately",
 "Mumbai Police: arrest warrant issued in your name. Pay {offer} as security to avoid arrest. {phone}",
 "Final warning from Cyber Cell. Case {case} against you. Stay on video call and do not tell anyone. Contact {phone}"],
"job_or_task": [
 "Earn {offer} daily from home! Just like YouTube videos. WhatsApp {phone}",
 "Part time job offer by {merchant}. Salary {offer}/day, no interview. Join Telegram {link}",
 "Complete simple rating tasks and get {offer} today. Register with small deposit {link}",
 "HR here. Your resume is shortlisted, {offer} per day for 1 hour phone work. Message {phone} on WhatsApp to start"],
"utility_disconnect": [
 "Dear consumer your electricity power will be disconnected tonight 9:30pm as last bill not updated. Call officer {phone}",
 "Your gas connection will be cut today. Pay pending {offer} now {link}",
 "Electricity dept: meter not verified, supply stops tonight. Download app {link} and pay Rs 10",
 "Notice: power supply to your house ends at 10 pm due to unpaid dues. Immediately contact {phone}"],
}
HI_LATN = {
"debit": [
 "Aapke {bank} A/c {acct} se {amt} {date} ko kat gaye hain. Bacha hua balance {bal}",
 "{amt} aapke khate {acct} se debit hue, {merchant} ko diye gaye. Date {date}. -{bank}",
 "Khata {acct}: {merchant} ke liye {amt} nikle {date} ko. Ab balance {bal} hai. {bank}"],
"credit": [
 "Aapke A/c {acct} me {amt} jama ho gaye hain {date} ko. Balance {bal} -{bank}",
 "Badhai ho, {employer} se salary {amt} aapke khate {acct} me aa gayi hai. Date {date}. {bank}",
 "{employer} ne {amt} aapke {bank} khate {acct} me dale hain, {date}. Kul balance {bal}"],
"upi_sent": [
 "Aapne {person} ko {amt} UPI se bheje. Ref {ref}. A/c {acct} {date} -{bank}",
 "{merchant} ko {amt} ka UPI payment safal raha. Ref no {ref}. Balance {bal}",
 "UPI se {amt} {person} ke paas chale gaye, {date}. Khata {acct}, ref {ref}. {bank}"],
"upi_recv": [
 "{person} ne aapko {amt} bheje hain UPI se. Ref {ref}. A/c {acct} me jama. -{bank}",
 "Aapko {amt} mile {person} se {date} ko. UPI ref {ref}. Balance {bal}",
 "Paisa aa gaya! {person} se {amt} khate {acct} me, {date}. Ref {ref}. {bank}"],
"card": [
 "Aapke {bank} card {acct} se {merchant} par {amt} kharch hue {date} ko. Limit baki {lim}",
 "{merchant} par {amt} ka card payment ho gaya. Card {acct}, {date}. {bank}",
 "Card {acct} use hua: {amt}, {merchant}, {date}. Bachi hui credit limit {lim}. {bank}"],
"atm": [
 "Aapne ATM se {amt} nikale {date} ko. A/c {acct}. Balance {bal} -{bank}",
 "{bank} ATM se {amt} cash nikala gaya card {acct} se, {date}. Aapne nahi kiya? {phone} par call karein",
 "Cash nikasi {amt}, khata {acct}, {date}. ATM ke baad balance {bal}. {bank}"],
"emi": [
 "{lender} loan ki EMI {amt} aapke A/c {acct} se {date} ko kat gayi. -{bank}",
 "{merchant} autopay ke {amt} khate {acct} se {date} ko kaat liye gaye. Balance {bal}",
 "Is mahine ki kist {amt} {lender} ko chali gayi, khata {acct}, {date}. {bank}"],
"refund": [
 "{merchant} ka refund {amt} aapke A/c {acct} me aa gaya hai {date} ko. -{bank}",
 "Aapka {amt} wapas aa gaya hai {merchant} se. Ref {ref}. Balance {bal}",
 "{merchant} ne {amt} lauta diye, khata {acct}, {date}. Ref {ref}"],
"failed": [
 "{merchant} ko {amt} ka payment fail ho gaya {date} ko. Paisa kata ho to 3 din me wapas aayega. -{bank}",
 "Aapka {amt} ka UPI transaction safal nahi hua. Ref {ref}. Dobara koshish karein.",
 "{person} ko {amt} nahi bheje ja sake, {date}. Kata hua paisa wapas mil jayega. {bank}"],
"otp": [
 "{merchant} par {amt} ke payment ke liye OTP {otp} hai. Kisi ko na batayein. -{bank}",
 "Aapka {bank} login OTP {otp} hai. Bank kabhi OTP nahi mangta, kisi se share na karein.",
 "{otp} daal kar {amt} ka {merchant} payment confirm karein. Card {acct}. Code kisi ko mat dein. {bank}"],
"promo": [
 "{merchant} par paiye {pct} cashback {bank} card se! {offer} tak ki bachat. Offer {due} tak. T&C",
 "{bank} ka naya credit card, bilkul free! Saath me {offer} ka voucher. App par apply karein.",
 "Is weekend {merchant} par {pct} ki chhoot, {bank} UPI se pay karein. Max {offer}. Shartein lagu."],
"loan_offer": [
 "Aapke liye {offer} ka personal loan pre-approved hai, sirf {pct} byaj par. {bank} app kholein. T&C",
 "Paise ki zarurat? {bank} se {offer} tak ka loan turant. App me eligibility dekhein. T&C",
 "{offer} tak ka home loan ab {pct} par. Apni {bank} branch se aaj hi baat karein."],
"other_balance": [
 "Aapke A/c {acct} ka balance {date} ko {bal} hai. -{bank}",
 "{date} tak khata {acct} me {bal} uplabdh hain. {bank}"],
"other_notice": [
 "Aapki EMI {offer} {due} ko kategi. A/c {acct} me balance rakhein. -{bank}",
 "Card {acct} ka bill {offer} ban gaya hai. {due} tak bhar dein. {bank}",
 "KYC update ke liye apni nazdiki {bank} branch jayein, ID saath layein. Hum kabhi link ya call par details nahi mangte.",
 "Aapki complaint {case} darj ho gayi hai. 7 din me jawab milega. {bank}",
 "{biller} ka bijli bill {offer} hai, aakhri tareekh {due}. Official app se bharein.",
 "Savdhan! {bank} kabhi OTP ya PIN nahi mangta. Dhokha ho to 1930 par call karein."],
"fake_kyc": [
 "Aapka {bank} KYC khatam ho gaya hai. Abhi update karein {link} warna khata band ho jayega",
 "{bank} user, PAN card link nahi hai. Turant is link par jaye {link}",
 "KYC adhoora hai sir, aaj raat tak Aadhaar aur PAN yahan daalein {link} nahi to {bank} service band"],
"account_block_threat": [
 "Aapka {bank} khata aaj block ho jayega. Turant verify karein {link}",
 "Aapka ATM card band kar diya gaya hai. Chalu karne ke liye {phone} par call karein",
 "Khate me gadbad mili hai, {bank} account hold par hai. 2 ghante me {link} par password daalein"],
"prize_or_lottery": [
 "Badhai ho! Aapne KBC me {offer} jeete hain. Inaam lene ke liye {phone} par call karein",
 "Aapka number lucky draw me chuna gaya hai, {offer} ka inaam. Yahan claim karein {link}",
 "Aap vijeta hain! {offer} aapke naam. Thoda sa tax bhar kar paisa lein {link}"],
"fake_refund": [
 "Aapka {offer} ka refund ruka hua hai. Paisa pane ke liye UPI PIN daalein {link}",
 "Galti se {offer} aapke khate me chale gaye. Please {phone} par wapas bhej dein",
 "{merchant} refund {offer} lene ke liye QR scan karke PIN daalein. Madad {phone}"],
"digital_arrest": [
 "CBI se suchna: aapke Aadhaar par money laundering case {case} hai. {phone} par call karein warna giraftari hogi",
 "Aapke parcel me drugs mile hain. Police case {case}. Turant video call par aayein {phone}",
 "Giraftari warrant jari hua hai, case {case}. Kisi ko mat batana, {phone} par officer se baat karo"],
"job_or_task": [
 "Ghar baithe roz {offer} kamayein! Sirf video like karein. WhatsApp {phone}",
 "Part time kaam, {offer} roz, koi interview nahi. Telegram join karein {link}",
 "Mobile se 1 ghanta kaam aur {offer} pakka. Pehle chhota deposit karke register karo {link}"],
"utility_disconnect": [
 "Aaj raat 9:30 baje aapki bijli kat jayegi, pichla bill update nahi hai. Officer ko call karein {phone}",
 "Aapka gas connection aaj band hoga. Baki {offer} abhi bharein {link}",
 "Bijli vibhag: bill bakaya hai, aaj raat supply band. App download karke pay karein {link}"],
}
