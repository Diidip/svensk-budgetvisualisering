class Col:
    YEAR = "Year"
    OUTCOME = "Outcome"
    MAJOR = "MajorCategory"
    DETAIL = "DetailCategory"
    DATASET = "Dataset"
    SOURCE = "__source_file__"


EXPENSE_SUMMARY_ROWS = {
    "Utgiftstak",
    "Marginal till utgiftstaket",
    "Kassamässig korrigering",
    "Riksgäldskontorets nettoutlåning",
    # Pension disbursements are in expenses but pension contributions are netted out
    # on the income side — including this row inflates the deficit by ~366 mdkr/year.
    "Ålderspensionssystemet vid sidan av statens budget",
}
