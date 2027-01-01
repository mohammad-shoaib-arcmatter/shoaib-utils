import json
import shutil

import openpyxl as xl

from common_functions import format_month, getCellNo, next_month
from custloans import write_custloan_details
from expenses import write_expense_details
from investments import write_invest_details
from loans import write_loan_details, write_loan_emi_details

summHeaderCol = 2
summAmtCol = summHeaderCol + 1
summLoanNameCol = summAmtCol + 1 + 1
summLoanAmtCol = summLoanNameCol + 1


def update_json_by_month(fullDataFile):
    shutil.copy(fullDataFile, 'data_backup.json')
    with open(fullDataFile, "r") as datafile:
        data = json.load(datafile)

    currDet = data['currDet'][0]
    currDet['date'] = next_month(currDet['date'])[:10]

    updatedLoans = []
    for loan in sorted(data['loans'], key=lambda item: int(item['loanEMI']), reverse=True):
        loanEMI = int(loan['loanEMI'])
        if loanEMI > 0:
            loan['loanEMI'] = str(loanEMI - 1)
            updatedLoans.append(loan)
    data['loans'] = updatedLoans

    with open(fullDataFile, "w") as datafile:
        json.dump(data, datafile, indent=2)


def read_data_file(fullDataFile):
    with open(fullDataFile) as datafile:
        data = json.load(datafile)

    data['loans'].sort(key=lambda loan: int(loan['loanEMI']), reverse=True)
    data['investments'].sort(key=lambda investment: int(investment['investDate']))
    data['expenses'].sort(key=lambda expense: int(expense['expDate']))
    return data


class ExcelReport:
    """Keep worksheet position and totals local to one report."""

    def __init__(self, filename, fullDataFile):
        self.filename = filename
        self.data = read_data_file(fullDataFile)
        self.wb = xl.load_workbook(filename)
        self.sheet = self.wb['Debt']
        self.rowNo = 1
        self.bankDet = {}
        self.dateDet = {}
        self.totExp = 0
        self.totInvest = 0
        self.totLoan = 0
        self.totCustLoan = 0
        self.cash = float(self.data.get('cash', 0))
        self.maxEMI = 0
        self.totPending = 0
        self.totExpAbsCell = ''
        self.totInvestAbsCell = ''

    def write(self):
        for row in self.sheet.iter_rows():
            for cell in row:
                cell.value = ''

        self.write_header()
        write_expense_details(self)
        write_invest_details(self)
        write_loan_details(self)
        self.write_summary()
        self.write_datewise()
        write_loan_emi_details(self)
        self.wb.save(self.filename)

    def write_header(self):
        columnNo = 1
        for header in ('Date', 'Expense Type', 'Amount', 'Bank', 'EMI Left', 'Total Amount'):
            self.sheet.cell(self.rowNo, columnNo).value = header
            columnNo += 1
        self.rowNo += 1

    def write_summary(self):
        sheet = self.sheet
        currDet = self.data['currDet'][0]
        sheet.cell(self.rowNo, summHeaderCol).value = 'Total Exp'
        sheet.cell(self.rowNo, summAmtCol).value = (
            f"=sum({sheet.cell(2, summAmtCol).coordinate}:"
            f"{sheet.cell(self.rowNo - 1, summAmtCol).coordinate})"
        )

        if self.totLoan > 0:
            sheet.cell(self.rowNo, summLoanNameCol).value = 'Total EMI'
            sheet.cell(self.rowNo, summLoanAmtCol).value = (
                f"=sum({sheet.cell(2, summLoanAmtCol).coordinate}:"
                f"{sheet.cell(self.rowNo - 1, summLoanAmtCol).coordinate})"
            )
            sheet.cell(self.rowNo + 1, summHeaderCol).value = 'Date'
            sheet.cell(self.rowNo + 1, summAmtCol).value = format_month(currDet['date'])

        self.rowNo += 1
        loanBreakdownStartRow = self.rowNo - 1
        write_custloan_details(self)
        custloansCnt = len(self.data['custloans'])
        savingsRow = None
        if self.cash != 0:
            sheet.cell(self.rowNo, summLoanNameCol).value = 'Savings'
            sheet.cell(self.rowNo, summLoanAmtCol).value = self.cash
            savingsRow = self.rowNo
            self.rowNo += 1

        if self.totLoan > 0 or custloansCnt > 0 or savingsRow is not None:
            sheet.cell(self.rowNo, summLoanNameCol).value = 'Total Loan'
            totalLoans = (
                f"=sum({sheet.cell(loanBreakdownStartRow, summLoanAmtCol).coordinate}:"
                f"{sheet.cell((savingsRow - 1) if savingsRow is not None else (self.rowNo - 1), summLoanAmtCol).coordinate})"
            )
            if savingsRow is not None:
                totalLoans += f"-{sheet.cell(savingsRow, summLoanAmtCol).coordinate}"
            sheet.cell(self.rowNo, summLoanAmtCol).value = totalLoans
            self.totLoanAbsCell = getCellNo(sheet, self.rowNo, summLoanAmtCol)
            self.totLoanAbsCell = f"${self.totLoanAbsCell[0]}${self.totLoanAbsCell[1:]}"
            self.rowNo += 1
            sheet.cell(self.rowNo, summLoanNameCol).value = 'Year Starting'
            sheet.cell(self.rowNo, summLoanAmtCol).value = int(currDet['yearStAmt'])
            self.rowNo += 1

        self.rowNo += 1
        sheet.cell(self.rowNo, summHeaderCol).value = 'Expense'
        sheet.cell(self.rowNo, summAmtCol).value = self.totExp
        expenseCell = getCellNo(sheet, self.rowNo, summAmtCol)
        self.totExpAbsCell = f"${expenseCell[0]}${expenseCell[1:]}"

        self.rowNo += 1
        sheet.cell(self.rowNo, summHeaderCol).value = 'Investments'
        sheet.cell(self.rowNo, summAmtCol).value = self.totInvest
        investCell = getCellNo(sheet, self.rowNo, summAmtCol)
        self.totInvestAbsCell = f"${investCell[0]}${investCell[1:]}"

        if self.totLoan > 0:
            self.rowNo += 1
            sheet.cell(self.rowNo, summHeaderCol).value = 'Debt'
            sheet.cell(self.rowNo, summAmtCol).value = self.totLoan
            self.rowNo += 1

        self.rowNo += 1
        for bankName, bankAmount in self.bankDet.items():
            sheet.cell(self.rowNo, summHeaderCol).value = bankName
            sheet.cell(self.rowNo, summAmtCol).value = bankAmount
            self.rowNo += 1

        self.rowNo += 1

    def write_datewise(self):
        columnNo = 1
        for header in ('Date-wise', 'Amount', 'Total Cumulative', 'ICICI', 'HDFC', 'ANY'):
            self.sheet.cell(self.rowNo, columnNo).value = header
            columnNo += 1

        sorted_dates = sorted(self.dateDet)
        cumulativeByDate = {}
        hdfcCumulative = 0
        iciciCumulative = 0
        anyCumulative = 0
        totalCumulative = 0
        for date in reversed(sorted_dates):
            bankAmounts = self.dateDet[date]
            dailyTotal = sum(bankAmounts.values())
            hdfcCumulative += bankAmounts.get('HDFC', 0)
            iciciCumulative += bankAmounts.get('ICICI', 0)
            anyCumulative += bankAmounts.get('ANY', 0)
            totalCumulative += dailyTotal
            cumulativeByDate[date] = (
                dailyTotal,
                totalCumulative,
                iciciCumulative,
                hdfcCumulative,
                anyCumulative,
            )

        self.rowNo += 1
        for date in sorted_dates:
            columnNo = 1
            for value in (date, *cumulativeByDate[date]):
                self.sheet.cell(self.rowNo, columnNo).value = value
                columnNo += 1
            self.rowNo += 1

        self.rowNo += 1


def write_excel(filename, fullDataFile):
    ExcelReport(filename, fullDataFile).write()
