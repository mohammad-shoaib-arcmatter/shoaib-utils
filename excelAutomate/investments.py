from typing import TYPE_CHECKING

from common_functions import add_bank_date_amount

if TYPE_CHECKING:
    from write_excel import ExcelReport


def write_invest_details(report: 'ExcelReport') -> None:
    sheet = report.sheet
    for invest in report.data['investments']:
        investAmt = float(invest['investAmt'])
        investDate = int(invest['investDate'])
        sheet.cell(report.rowNo, 1).value = investDate
        sheet.cell(report.rowNo, 2).value = invest['investName']
        sheet.cell(report.rowNo, 3).value = investAmt
        sheet.cell(report.rowNo, 4).value = invest['investBank']
        sheet.cell(report.rowNo, 5).value = 0
        sheet.cell(report.rowNo, 6).value = 0
        report.rowNo += 1

        report.totInvest += investAmt
        bankName = invest['investBank']
        bankAmount = report.bankDet.get(bankName)
        if bankAmount is None:
            report.bankDet[bankName] = investAmt
        else:
            report.bankDet[bankName] = bankAmount + investAmt

        add_bank_date_amount(report.dateDet, investDate, bankName, investAmt)