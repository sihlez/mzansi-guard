# MZANSI GUARD v1.3 - Built by YOU
# (c) 2026 Mzansi Guard - Protecting Mzansi from scams
# Do not copy without permission

import re

# Words that are NOT scams - Kasi protection
SAFE_WORDS = ["howzit", "sharp", "yebo", "eish", "mzansi", "chommie",
              "bakkie", "awe", "bae", "sbari", "mngani", "ubuntu"]

# Layer 1: Scam words
SCAM_WORDS = ["verify", "blocked", "suspended", "pin", "otp", "password",
              "click here", "claim", "prize", "winner", "inheritance",
              "double your money", "investment", "crypto", "won"]

# Layer 2: Panic words - scammers rush you
PANIC_WORDS = ["urgent", "immediately", "now", "today only",
               "last chance", "act now", "24 hours"]

# Layer 3: SA specific tricks - YOUR list
SA_TRICKS = ["sassa", "grant", "nsfas", "sars", "capitec",
             "fnb", "standard bank", "absa", "nedbank",
             "uif", "raf", "compensation fund", "road accident fund",
             "hollywoodbets", "betway", "supabets", "lottostar",
             "vodacom", "mtn", "telkom", "cell c"]

# Real official domains - ONLY these are trusted
OFFICIAL_DOMAINS = ["sassa.gov.za", "sars.gov.za", "uif.gov.za",
                    "raf.co.za", "compensationfund.org.za",
                    "capitecbank.co.za", "fnb.co.za", "standardbank.co.za",
                    "vodacom.co.za", "mtn.co.za", "telkom.co.za",
                    "hollywoodbets.net", "betway.co.za"]

# Brand keywords to check for impersonation
BRANDS = ["sassa", "sars", "uif", "raf", "capitec", "fnb",
          "vodacom", "mtn", "telkom", "hollywoodbets", "betway"]

# NEW V1.3: Betting + Lottery brands - "You won" is always a lie if you didn't play
BETTING_BRANDS = ["hollywoodbets", "betway", "supabets", "lottostar", "lotto", "powerball"]

# NEW V1.3: Gov payout brands - they never pay via SMS link
PAYOUT_BRANDS = ["uif", "raf", "compensation fund", "sassa", "nsfas", "sars"]

def check_message(text):
    text_low = text.lower()
    score = 0
    reasons = []

    # 1. Find links
    links = re.findall(r'http[s]?://\S+|bit\.ly/\S+|tinyurl\S+|www\.\S+', text_low)
    if links:
        score += 30
        reasons.append(f"Has suspicious link: {links[0]}")

        # NEW V1.3: Hidden link - bit.ly / tinyurl hides the real site
        if "bit.ly" in links[0] or "tinyurl" in links[0] or "t.co" in links[0]:
            score += 20
            reasons.append("Hidden link (bit.ly / tinyurl) - real companies don't hide their link!")

        # 2. IMPERSONATION DETECTION
        for link in links:
            domain = link.replace("http://", "").replace("https://", "").replace("www.", "").split("/")[0].split("?")[0]
            for brand in BRANDS:
                if brand in domain:
                    is_official = any(domain == official or domain.endswith("." + official) for official in OFFICIAL_DOMAINS)
                    if not is_official:
                        score += 40
                        reasons.append(f"IMPERSONATION: '{domain}' pretends to be {brand.upper()} but is NOT the real domain!")
                        break

    # 3. Scam words
    for w in SCAM_WORDS:
        if w in text_low:
            score += 20
            reasons.append(f"Scam word: '{w}'")

    # 4. Panic words
    for w in PANIC_WORDS:
        if w in text_low:
            score += 15
            reasons.append(f"Panic word: '{w}'")

    # 5. SA tricks + asking for PIN/OTP = very high risk
    for w in SA_TRICKS:
        if w in text_low and ("pin" in text_low or "otp" in text_low or "verify" in text_low):
            score += 40
            reasons.append(f"SA trick: '{w}' + asking for PIN/OTP")
            break

    # 6. Double money = stokvel scam
    if "double your money" in text_low:
        score += 40
        reasons.append("Stokvel / double money scam pattern")

    # 7. Emoji count
    if text.count("🎉") + text.count("💰") + text.count("⚠️") >= 2:
        score += 10
        reasons.append("Too many emojis (scammer style)")

    # 8. NEW V1.3: "YOU WON" + Betting = SCAM even WITHOUT a link
    # You can't win if you didn't play!
    won_words = ["you won", "you have won", "congratulations", "winner", "you are a winner"]
    has_won = any(w in text_low for w in won_words)
    has_betting = any(b in text_low for b in BETTING_BRANDS)
    if has_won and has_betting:
        score += 50
        reasons.append("YOU WON + Betting trick: You can't win if you didn't play! Fake win scam.")

    # 9. NEW V1.3: Gov payout + link / PIN = SCAM
    # Real UIF/RAF/SASSA never pay you via SMS link
    has_payout = any(b in text_low for b in PAYOUT_BRANDS)
    if has_payout and (links or "pin" in text_low or "otp" in text_low or "verify" in text_low):
        score += 30
        reasons.append("Gov payout trick: Real UIF/RAF/SASSA never send payout via SMS link or ask for PIN.")

    # 10. Kasi protection
    safe_found = [w for w in SAFE_WORDS if w in text_low]
    if safe_found and score < 30:
        score = 0
        reasons = [f"Safe kasi talk: {safe_found} - NOT a scam"]

    # FIX: Don't go over 100
    if score > 100:
        score = 100

    # Final verdict
    if score >= 60:
        verdict = "🔴 SCAM - DO NOT CLICK / DO NOT REPLY"
    elif score >= 30:
        verdict = "🟡 CAREFUL - Ask someone before you click"
    else:
        verdict = "🟢 SAFE - Looks okay"

    return verdict, score, reasons

print("=== MZANSI GUARD v1.3 ===")
print("Protecting Mzansi from scams")
print("Type a message, or type 'quit' to stop\n")

try:
    while True:
        msg = input("Paste message here > ")
        if msg.lower() in ["quit", "exit", "q"]:
            print("Sharp sharp! Stay safe")
            break
        verdict, score, reasons = check_message(msg)
        print(f"\n{verdict} | Score: {score}/100")
        for r in reasons:
            print(f" - {r}")
        print()
except KeyboardInterrupt:
    print("\nSharp sharp! Stay safe")
