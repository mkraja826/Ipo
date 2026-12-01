def factual_flags(financials: dict, issue: dict) -> dict[str, bool | None]:
    pat = financials.get("pat")
    cash = financials.get("operating_cashflow")
    return {
        "negative_pat": pat < 0 if pat is not None else None,
        "positive_pat_negative_cashflow": pat > 0 and cash < 0 if pat is not None and cash is not None else None,
        "auditor_qualification_reported": financials.get("auditor_qualification"),
        "sme_board": issue.get("board") == "sme" if issue.get("board") is not None else None,
    }
