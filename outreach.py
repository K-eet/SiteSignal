def first_outreach(company_name, company_number, outstanding):
    entity = f"{company_name} (company no. {company_number})"
    if outstanding is None:
        opening = f"I'm reaching out to {entity}."
    else:
        charges = "charge" if outstanding == 1 else "charges"
        opening = (
            f"In the Companies House snapshot I reviewed, {entity} has "
            f"{outstanding} outstanding {charges} registered."
        )

    subject = f"A site sourcing question for {company_name}"
    body = (
        f"Hi [name],\n\n{opening}\n\n"
        "Would you be open to a 15-minute call about how you track potential development sites?\n\n"
        "[signature]"
    )
    return subject, body
