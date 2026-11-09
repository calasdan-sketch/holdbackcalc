"""The rules — every constant here was verified against an official source.

We deliberately encode NOTHING we could not verify: see UNVERIFIED for the
holes (Alberta's statutory holdback percentage and release clock chief among
them). A calculator that invents a legal deadline is worse than no calculator.
"""

# --- Alberta (Prompt Payment and Construction Lien Act / Prompt Payment and
# Adjudication Regulation, Alta Reg 23/2022). Sources:
# https://www.alberta.ca/prompt-payment-rules-for-construction-industry
# https://open.alberta.ca/publications/2022_023
AB_INVOICE_PAYMENT_DAYS = 28          # payer pays a proper invoice within 28 calendar days
AB_DISPUTE_NOTICE_DAYS = 14           # owner must give notice of dispute within 14 calendar days
AB_SUB_PAYMENT_DAYS = 7               # contractor pays the sub within 7 days of receiving the owner's payment

# --- Ontario (Construction Act, consolidated to Jan 1, 2026). Sources:
# https://www.ontario.ca/laws/statute/90c30
# https://cassels.com/insights/the-construction-act-whats-new-in-the-new-year/
ON_LIEN_PRESERVE_DAYS = 60            # preserve a lien within 60 days of the trigger event
ON_LIEN_PERFECT_DAYS = 90             # commence the action within 90 days after the preservation period
ON_HOLDBACK_RATE = 0.10               # statutory holdback is 10%
ON_OWNER_PAYMENT_AFTER_LIEN_DAYS = 14  # s. 26(8) para 1 (text read at ontario.ca 2026-11-08): owner pays "not later than 14 days after the liens have expired"
ON_PASS_DOWN_DAYS = 14                # contractor/sub passes holdback down within 14 days of receipt
ON_OWNER_PAYMENT_TOTAL_DAYS = ON_LIEN_PRESERVE_DAYS + ON_OWNER_PAYMENT_AFTER_LIEN_DAYS  # 74
ON_INVOICE_DEFICIENCY_DAYS = 7        # 2026: invoice deemed proper unless deficiency notice in 7 days
ON_ANNUAL_NOTICE_DAYS = 14            # 2026: publish annual-release notice within 14 days of anniversary
ON_ANNUAL_PAYMENT_MIN_DAYS = 60       # payment no earlier than 60 days after publication
ON_ANNUAL_PAYMENT_MAX_DAYS = 74       # ... and no later than 74 days after publication
ON_ADJUDICATION_DAYS = 90             # 2026: adjudication up to 90 days after completion/abandonment/termination

# --- Manitoba (The Builders' Liens Act, C.C.S.M. c. B91, as amended by
# S.M. 2023, c. 30 — prompt payment in force April 1, 2025). Source:
# https://web2.gov.mb.ca/laws/statutes/ccsm/b091.php
MB_PROMPT_PAYMENT_START = "2025-04-01"  # s. 80(1): contracts entered into on/after this date
MB_INVOICE_PAYMENT_DAYS = 28          # s. 90(1): owner pays within 28 days after proper invoice given
MB_NON_PAYMENT_NOTICE_DAYS = 14       # s. 90(2): owner's notice of non-payment within 14 days
MB_SUB_PAYMENT_DAYS = 7               # s. 92(1): contractor pays subs within 7 days of receiving payment
MB_SUB_FULL_PAYMENT_DAYS = 35         # s. 93(1): owner short-pays -> contractor pays subs in full within 35 days of invoice
MB_SUB_SUB_FULL_PAYMENT_DAYS = 42     # s. 98(1): contractor short-pays -> sub pays its subs within 42 days of invoice
MB_HOLDBACK_RATE = 0.075              # s. 24(1): 7.5% of each payment
MB_HOLDBACK_RETAIN_DAYS = 60          # s. 24(1): retained at least 60 days after substantial performance/completion/abandonment
MB_LIEN_REGISTER_DAYS = 60            # s. 43: register within 60 days after substantial performance or abandonment
MB_LIEN_EXPIRY_YEARS = 2              # s. 49(2): registered lien lapses 2 years after registration unless action + pending litigation order

# --- Saskatchewan (The Builders' Lien Act, SS 1984-85-86, c. B-7.1, Part I.1 "Prompt Payment",
# added by SS 2019, c. 2). Consolidated text retrieved 2026-11-07:
# https://pubsaskdev.blob.core.windows.net/pubsask-prod/445/B7-1.pdf
# s. 105.1(3): Parts I.1 and II.1 apply to contracts entered into on or after the day s. 6 of
# The Builders' Lien (Prompt Payment) Amendment Act, 2019 came into force (and their
# subcontracts); in force March 1, 2022 per the Government of Saskatchewan news release
# https://www.saskatchewan.ca/government/news-and-media/2022/march/01/legislation-to-protect-contractors-takes-effect-today
SK_PROMPT_PAYMENT_START = "2022-03-01"
SK_INVOICE_PAYMENT_DAYS = 28          # s. 5.4(1): owner pays "no later than 28 days after receiving the proper invoice"
SK_NON_PAYMENT_NOTICE_DAYS = 14       # s. 5.4(2): owner's notice of non-payment "no later than 14 days after receiving"
SK_SUB_PAYMENT_DAYS = 7               # s. 5.5(1)-(2), 5.6(1)-(2): pay down "no later than seven days after receiving payment"
SK_SUB_FULL_PAYMENT_DAYS = 35         # s. 5.5(4): owner short-pays -> contractor pays subs "no later than 35 days after giving the proper invoice"

# --- British Columbia (Builders Lien Act, SBC 1997, c. 45, current to 2026-11-03). Retrieved
# 2026-11-07: https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/97045_01
BC_HOLDBACK_RATE = 0.10               # s. 4(1): "retain a holdback equal to 10% of the greater of" value supplied / payment made
BC_HOLDBACK_PERIOD_DAYS = 55          # s. 8(1)-(2): holdback period "expires at the end of 55 days after" the certificate of
                                      # completion, or completion/abandonment/termination of the head contract
BC_LIEN_FILING_DAYS = 45              # s. 20(1)-(2): claim of lien "may be filed no later than 45 days after" the same events

# --- What we could NOT verify from official text (October 2026) and therefore
# do not compute. Configure these yourself only if you have the rule.
UNVERIFIED = [
    "AB: statutory holdback percentage and the post-substantial-performance release clock",
    "AB: substantial-performance payment deadline and base-building/partial-performance treatment",
    "AB: detailed adjudication filing deadlines",
    "ON: any 'first 90 days of contract' short lien period (not found in the current Act)",
    "ON: a general 45-day pleadings deadline (not found in the current Act)",
    "MB: adjudication referral and determination deadlines",
    "MB: lien periods for sub-trades whose own sub-contract ends earlier (s. 43(2)-(5) 'whichever first occurs' — "
    "we compute from substantial performance only)",
    "SK: lien periods and holdback percentage/release (not yet re-verified from the B-7.1 text)",
    "SK: adjudication referral and determination deadlines (Part II.1)",
    "SK: contractor's own notice of non-payment deadline (s. 5.5(7): 7 days after the owner's notice - "
    "depends on when that notice arrived)",
    "BC: Construction Prompt Payment Act, SBC 2025, c. 24 - assented Nov 27, 2025 but not in force "
    "(BC Laws, current to Nov 3, 2026); its consequential amendments to the Builders Lien Act may change "
    "the 55-day holdback period once in force",
    "BC: which trigger date applies to you (certificate of completion vs. completion, abandonment "
    "or termination - s. 8 and s. 20) - you choose the date you enter",
    "SK/BC: holiday extensions under their Interpretation Acts (deadlines are raw calendar days)",
    "AB/MB/ON holidays: Thanksgiving Day and any day fixed by proclamation (dates are not in statute "
    "text) - no 'may extend to' is shown for them, only a caution note when a date lands on the "
    "second Monday of October",
    "AB/MB/ON: extensions for days the filing office is closed (AB s. 22(2), MB s. 24(2), ON s. 89(2))",
    "ON: prompt-payment offsets (owner payment, notice of non-payment, pass-down) not encoded - "
    "on-invoice gives only the deficiency window",
    "BC: claim of lien lapse after filing not encoded",
    "MB: registered-lien lapse date not computed (no registration-date input)",
    "AB: lien registration periods not encoded",
    "All provinces: deemed service/receipt by mail or courier not handled - enter the date actually "
    "or deemed received",
    "ON sub-trade: own contract completion/abandonment can start the 60-day clock earlier",
]

SOURCES = {
    "AB overview": "https://www.alberta.ca/prompt-payment-rules-for-construction-industry",
    "AB regulation": "https://open.alberta.ca/publications/2022_023",
    "ON Act": "https://www.ontario.ca/laws/statute/90c30",
    "ON 2026 amendments summary": "https://cassels.com/insights/the-construction-act-whats-new-in-the-new-year/",
    "MB Act": "https://web2.gov.mb.ca/laws/statutes/ccsm/b091.php",
    "SK Act (Builders' Lien Act, B-7.1)": "https://pubsaskdev.blob.core.windows.net/pubsask-prod/445/B7-1.pdf",
    "SK prompt payment in force 2022-03-01": "https://www.saskatchewan.ca/government/news-and-media/2022/march/01/legislation-to-protect-contractors-takes-effect-today",
    "BC Builders Lien Act": "https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/97045_01",
    "BC Construction Prompt Payment Act (not in force)": "https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/25024",
    "ON holidays (Legislation Act, 2006 ss. 88-89)": "https://www.ontario.ca/laws/statute/06l21",
    "AB holidays (Interpretation Act ss. 22, 28)": "https://kings-printer.alberta.ca/documents/Acts/I08.pdf",
    "MB holidays (Interpretation Act ss. 23-24)": "https://web2.gov.mb.ca/laws/statutes/ccsm/i080.php",
}

RULES = {
    "ab_invoice_payment_days": AB_INVOICE_PAYMENT_DAYS,
    "ab_dispute_notice_days": AB_DISPUTE_NOTICE_DAYS,
    "ab_sub_payment_days": AB_SUB_PAYMENT_DAYS,
    "on_lien_preserve_days": ON_LIEN_PRESERVE_DAYS,
    "on_lien_perfect_days": ON_LIEN_PERFECT_DAYS,
    "on_holdback_rate": ON_HOLDBACK_RATE,
    "on_owner_payment_after_lien_days": ON_OWNER_PAYMENT_AFTER_LIEN_DAYS,
    "on_pass_down_days": ON_PASS_DOWN_DAYS,
    "on_invoice_deficiency_days": ON_INVOICE_DEFICIENCY_DAYS,
    "on_annual_notice_days": ON_ANNUAL_NOTICE_DAYS,
    "on_annual_payment_window_days": [ON_ANNUAL_PAYMENT_MIN_DAYS, ON_ANNUAL_PAYMENT_MAX_DAYS],
    "mb_prompt_payment_start": MB_PROMPT_PAYMENT_START,
    "mb_invoice_payment_days": MB_INVOICE_PAYMENT_DAYS,
    "mb_non_payment_notice_days": MB_NON_PAYMENT_NOTICE_DAYS,
    "mb_sub_payment_days": MB_SUB_PAYMENT_DAYS,
    "mb_sub_full_payment_days": MB_SUB_FULL_PAYMENT_DAYS,
    "mb_sub_sub_full_payment_days": MB_SUB_SUB_FULL_PAYMENT_DAYS,
    "mb_holdback_rate": MB_HOLDBACK_RATE,
    "mb_holdback_retain_days": MB_HOLDBACK_RETAIN_DAYS,
    "mb_lien_register_days": MB_LIEN_REGISTER_DAYS,
    "sk_prompt_payment_start": SK_PROMPT_PAYMENT_START,
    "sk_invoice_payment_days": SK_INVOICE_PAYMENT_DAYS,
    "sk_non_payment_notice_days": SK_NON_PAYMENT_NOTICE_DAYS,
    "sk_sub_payment_days": SK_SUB_PAYMENT_DAYS,
    "sk_sub_full_payment_days": SK_SUB_FULL_PAYMENT_DAYS,
    "bc_holdback_rate": BC_HOLDBACK_RATE,
    "bc_holdback_period_days": BC_HOLDBACK_PERIOD_DAYS,
    "bc_lien_filing_days": BC_LIEN_FILING_DAYS,
}
