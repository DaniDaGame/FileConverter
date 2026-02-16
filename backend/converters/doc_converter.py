import os
import sys
import comtypes.client
import pypandoc
from pdf2docx import Converter as PDFConverter
from .base import BaseConverter

class DocConverter(BaseConverter):
    SUPPORTED_FORMATS = {
        '.doc', '.docx', '.pdf', '.odt', '.rtf', '.txt', '.html', '.xls', '.xlsx', '.ppt', '.pptx'
    }

    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        ext = os.path.splitext(input_path)[1].lower()
        target_ext = os.path.splitext(output_path)[1].lower()

        try:
            # PDF to DOCX
            if ext == '.pdf' and target_ext == '.docx':
                cv = PDFConverter(input_path)
                cv.convert(output_path, start=0, end=None)
                cv.close()
                return output_path

            # Office Formats to PDF (using COM)
            if target_ext == '.pdf' and os.name == 'nt':
                if ext in ['.doc', '.docx']:
                    return self._convert_word_to_pdf(input_path, output_path)
                elif ext in ['.ppt', '.pptx']:
                    return self._convert_ppt_to_pdf(input_path, output_path)
                elif ext in ['.xls', '.xlsx']:
                    return self._convert_excel_to_pdf(input_path, output_path)

            # Fallback to Pandoc
            pypandoc.convert_file(input_path, target_ext[1:], outputfile=output_path)
            return output_path

        except Exception as e:
            raise RuntimeError(f"Document conversion failed: {str(e)}")

    def _convert_word_to_pdf(self, input_path, output_path):
        word = comtypes.client.CreateObject('Word.Application')
        doc = word.Documents.Open(input_path)
        doc.SaveAs(output_path, FileFormat=17) # wdFormatPDF = 17
        doc.Close()
        word.Quit()
        return output_path

    def _convert_ppt_to_pdf(self, input_path, output_path):
        powerpoint = comtypes.client.CreateObject('Powerpoint.Application')
        deck = powerpoint.Presentations.Open(input_path)
        deck.SaveAs(output_path, FileFormat=32) # ppSaveAsPDF = 32
        deck.Close()
        powerpoint.Quit()
        return output_path

    def _convert_excel_to_pdf(self, input_path, output_path):
        excel = comtypes.client.CreateObject('Excel.Application')
        wb = excel.Workbooks.Open(input_path)
        wb.ExportAsFixedFormat(0, output_path) # xlTypePDF = 0
        wb.Close()
        excel.Quit()
        return output_path
