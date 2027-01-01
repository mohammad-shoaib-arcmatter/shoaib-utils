from typing import TYPE_CHECKING

from common_functions import add_bank_date_amount

if TYPE_CHECKING:
    from write_excel import ExcelReport


def write_expense_details(report: 'ExcelReport') -> None:
    sheet = report.sheet
    for exp in report.data['expenses']:
        expAmt = float(exp['expAmt'])
        expDate = int(exp['expDate'])
        sheet.cell(report.rowNo, 1).value = expDate
        sheet.cell(report.rowNo, 2).value = exp['expName']
        sheet.cell(report.rowNo, 3).value = expAmt
        sheet.cell(report.rowNo, 4).value = exp['expBank']
        sheet.cell(report.rowNo, 5).value = 0
        sheet.cell(report.rowNo, 6).value = 0
        report.rowNo += 1

        report.totExp += expAmt
        bankName = exp['expBank']
        bankAmount = report.bankDet.get(bankName)
        if bankAmount is None:
            report.bankDet[bankName] = expAmt
        else:
            report.bankDet[bankName] = bankAmount + expAmt

        add_bank_date_amount(report.dateDet, expDate, bankName, expAmt)