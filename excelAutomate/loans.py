from typing import TYPE_CHECKING

from common_functions import add_bank_date_amount, format_month, getCellNo, next_month

if TYPE_CHECKING:
    from write_excel import ExcelReport


loanSrlNoCol = 1
loanMonthCol = loanSrlNoCol+1
loanTotalEMICol = loanMonthCol+1
loanRemAmtCol = loanTotalEMICol+1
loanTotExpCol = loanRemAmtCol+1

def write_loan_details(report: 'ExcelReport') -> None:
    sheet = report.sheet
    for loan in report.data['loans']:
        loanAmt = float(loan['loanAmt'])
        loanDate = int(loan['loanDate'])
        loanEMI = int(loan['loanEMI'])

        sheet.cell(report.rowNo, 1).value = loanDate
        sheet.cell(report.rowNo, 2).value = loan['loanName']
        sheet.cell(report.rowNo, 3).value = loanAmt
        sheet.cell(report.rowNo, 4).value = loan['loanBank']
        sheet.cell(report.rowNo, 5).value = loanEMI
        pending = loanAmt * loanEMI
        pendingFr = "=" + sheet.cell(report.rowNo, 3).coordinate + " * " + sheet.cell(report.rowNo, 5).coordinate
        sheet.cell(report.rowNo, 6).value = pendingFr
        report.rowNo += 1

        report.totLoan += loanAmt
        report.totPending += pending
        bankName = loan['loanBank']
        bankAmount = report.bankDet.get(bankName)
        if bankAmount is None:
            report.bankDet[bankName] = loanAmt
        else:
            report.bankDet[bankName] = bankAmount + loanAmt

        add_bank_date_amount(report.dateDet, loanDate, bankName, loanAmt)
        report.maxEMI = max(report.maxEMI, loanEMI)

def write_loan_emi_details(report: 'ExcelReport') -> None:
    if report.maxEMI <= 0:
        return

    sheet = report.sheet
    nextMonth = report.data['currDet'][0]['date']
    sheet.cell(report.rowNo, loanSrlNoCol).value = "Srl No"
    sheet.cell(report.rowNo, loanMonthCol).value = "Month"
    sheet.cell(report.rowNo, loanTotalEMICol).value = "Total EMI"
    sheet.cell(report.rowNo, loanRemAmtCol).value = "Remaining Amount"
    sheet.cell(report.rowNo, loanTotExpCol).value = "Total exp"
    report.rowNo += 1

    sheet.cell(report.rowNo, loanRemAmtCol).value = "=" + report.totLoanAbsCell
    report.rowNo += 1

    srlNo = 1
    for i in range(report.maxEMI + 1):
        totalEMI = 0
        for loan in report.data['loans']:
            if int(loan['loanEMI']) - i > 0:
                totalEMI += float(loan['loanAmt'])


        if totalEMI > 0:
            nextMonth = next_month(nextMonth)
            sheet.cell(report.rowNo, loanSrlNoCol).value = srlNo
            sheet.cell(report.rowNo, loanMonthCol).value = format_month(nextMonth)
            sheet.cell(report.rowNo, loanTotalEMICol).value = totalEMI
            sheet.cell(report.rowNo, loanRemAmtCol).value = (
                "=" + getCellNo(sheet, report.rowNo - 1, loanRemAmtCol)
                + "-" + getCellNo(sheet, report.rowNo, loanTotalEMICol)
            )
            sheet.cell(report.rowNo, loanTotExpCol).value = (
                "=" + report.totExpAbsCell + "+" + report.totInvestAbsCell + "+" + str(totalEMI)
            )
            report.rowNo += 1
            srlNo += 1
