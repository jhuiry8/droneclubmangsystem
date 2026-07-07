import os
import io
from docxtpl import DocxTemplate
from weasyprint import HTML
from django.conf import settings
from typing import Dict, Any

class ExportService:
    @staticmethod
    def export_to_word(document_data: Dict[str, Any], template_path: str = None) -> bytes:
        """
        接收公文 JSON 資料與 Word 模板路徑，渲染資料並回傳檔案的 bytes。
        """
        if template_path is None:
            # 預設模板路徑
            template_path = os.path.join(settings.BASE_DIR, 'documents', 'templates', 'template.docx')
        
        # 為了容錯，如果模板不存在，拋出明確錯誤
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"找不到 Word 模板檔案: {template_path}")
            
        doc = DocxTemplate(template_path)
        
        # document_data expected to have 'subject' and 'descriptions' (list)
        context = {
            'subject': document_data.get('subject', ''),
            'descriptions': document_data.get('descriptions', []),
            'document_number': document_data.get('document_number', ''),
            'document_type': document_data.get('document_type', '函'),
        }
        
        doc.render(context)
        
        # Save to memory
        byte_io = io.BytesIO()
        doc.save(byte_io)
        byte_io.seek(0)
        
        return byte_io.getvalue()
        
    @staticmethod
    def export_to_pdf(html_content: str) -> bytes:
        """
        接收 HTML 字串，透過 WeasyPrint 轉換成 PDF 檔案並回傳 bytes。
        """
        if not html_content.strip():
            raise ValueError("HTML 內容不能為空")
            
        pdf_bytes = HTML(string=html_content).write_pdf()
        return pdf_bytes
