from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from write_excel import ExcelReport


custloanNameCol = 4
custloanAmtCol = custloanNameCol+1

def write_custloan_details(report: 'ExcelReport') -> None:
    for custloan in report.data['custloans']:
        custloanAmt = float(custloan['custloanAmt'])

        report.sheet.cell(report.rowNo, custloanNameCol).value = custloan['custloanName']
        report.sheet.cell(report.rowNo, custloanAmtCol).value = custloanAmt
        report.rowNo += 1
        report.totCustLoan += custloanAmt
