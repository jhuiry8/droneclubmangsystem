import json
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from .services.gemini_service import GeminiService, GeminiServiceError
from .services.export_service import ExportService, ExportServiceError
from .models import OfficialDocument


def home(request):
    """簡單首頁，導向文件列表與產生表單。"""
    return render(request, 'documents/home.html')


def documents_list(request):
    """顯示所有的公文紀錄清單。"""
    docs = OfficialDocument.objects.order_by('-created_at')
    return render(request, 'documents/documents.html', {'docs': docs})


def document_detail(request, pk: int):
    doc = get_object_or_404(OfficialDocument, pk=pk)
    return render(request, 'documents/document_detail.html', {'doc': doc})


def generate_page(request):
    """顯示供使用者輸入白話文的表單，使用 JS 呼叫 API。"""
    return render(request, 'documents/generate_form.html')


def docs(request):
    """顯示專案文件與部署教學（也會展示 docs/SETUP.md 內容）。"""
    # 嘗試讀取專案中的 Markdown 文件作為補充說明
    import pathlib
    md_path = pathlib.Path(__file__).resolve().parents[1] / 'docs' / 'SETUP.md'
    md_content = ''
    if md_path.exists():
        md_content = md_path.read_text(encoding='utf-8')
    return render(request, 'documents/docs.html', {'md_content': md_content})


@csrf_exempt
def generate_document(request):
    """POST endpoint: 接收 JSON {"text": "..."}，呼叫 Gemini 轉為公文，並儲存 OfficialDocument。"""
    if request.method != 'POST':
        return JsonResponse({'error': '只支援 POST'}, status=405)
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'error': 'JSON 解析失敗'}, status=400)

    text = payload.get('text')
    if not text:
        return JsonResponse({'error': '缺少 text 欄位'}, status=400)

    try:
        svc = GeminiService()
        result = svc.generate_official_doc(text)
    except GeminiServiceError as e:
        return JsonResponse({'error': str(e)}, status=500)

    # 儲存至 OfficialDocument
    doc = OfficialDocument.objects.create(
        doc_number=payload.get('doc_number', ''),
        doc_type=payload.get('doc_type', ''),
        subject=result['subject'],
        description=result['descriptions'],
        creator=None,
    )

    return JsonResponse({'id': doc.id, 'subject': doc.subject, 'description': doc.description})


@csrf_exempt
def export_document(request, pk: int):
    """GET or POST endpoint：指定 OfficialDocument ID，format=(pdf|docx)，回傳檔案路徑（或檔案內容）。"""
    doc = get_object_or_404(OfficialDocument, pk=pk)
    fmt = request.GET.get('format', 'pdf').lower()
    exporter = ExportService(output_dir=str(settings.MEDIA_ROOT / 'exports'))

    context = {
        'doc': doc,
        'subject': doc.subject,
        'descriptions': doc.description,
    }

    try:
        if fmt == 'pdf':
            out = exporter.render_pdf_from_template('documents/official_document.html', context)
            # 回傳檔案下載
            with open(out, 'rb') as f:
                data = f.read()
            response = HttpResponse(data, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{doc.subject}.pdf"'
            return response
        elif fmt == 'docx':
            # 需要一個 docx 範本路徑，由使用者提供範本檔案位置
            template_path = request.GET.get('template')
            if not template_path:
                return JsonResponse({'error': '缺少 template query parameter for docx export'}, status=400)
            out = exporter.render_docx(template_path, context)
            with open(out, 'rb') as f:
                data = f.read()
            response = HttpResponse(data, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response['Content-Disposition'] = f'attachment; filename="{doc.subject}.docx"'
            return response
        else:
            return JsonResponse({'error': 'unsupported format'}, status=400)
    except ExportServiceError as e:
        return JsonResponse({'error': str(e)}, status=500)
