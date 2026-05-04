from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from PIL import Image, ImageDraw, ImageFont
import os, io, base64, textwrap, datetime
import qrcode
from io import BytesIO
from pypdf import PdfWriter
from .models import ToolHistory
from django.conf import settings
import cv2
import numpy as np
from deep_translator import GoogleTranslator


# --- Tool 1: Text Utility ---
def text_utility(request):
    if request.method == 'POST':
        text = request.POST.get('text', '')
        action = request.POST.get('action', '')
        result = ""

        if action == "uppercase":
            result = text.upper()
        elif action == "lowercase":
            result = text.lower()
        elif action == "remove_spaces":
            result = " ".join(text.split())

        if request.user.is_authenticated and text:
            ToolHistory.objects.create(
                user=request.user,
                tool_name="Text Utility",
                details=f"Action: {action} | Text: {text[:30]}..."
            )

        return render(request, 'tools/text_tool.html', {
            'original_text': text,
            'result': result,
            'word_count': len(text.split()),
            'char_count': len(text)
        })

    return render(request, 'tools/text_tool.html')


# --- Tool 2: Image Compressor (FAST - No Disk Write) ---
def image_compressor(request):
    if request.method == 'POST' and request.FILES.get('image'):
        user_image = request.FILES['image']

        if user_image.size > 2 * 1024 * 1024:
            return render(request, 'tools/image_tool.html', {'error': 'Max 2MB allowed'})

        quality = int(request.POST.get('quality', 60))
        img = Image.open(user_image)

        if img.mode != 'RGB':
            img = img.convert('RGB')

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality)

        compressed_image = base64.b64encode(buffer.getvalue()).decode()

        return render(request, 'tools/image_tool.html', {
            'compressed_image': compressed_image,
            'original_size': round(user_image.size / 1024, 2),
            'compressed_size': round(buffer.tell() / 1024, 2)
        })

    return render(request, 'tools/image_tool.html')


# --- Tool 3: QR Generator ---
def qr_generator(request):
    qr_image = None
    if request.method == 'POST':
        data = request.POST.get('qr_data', '')

        if data:
            qr = qrcode.make(data)
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue()).decode()

            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user,
                    tool_name="QR Generator",
                    details=f"Generated for: {data[:50]}"
                )

    return render(request, 'tools/qr_tool.html', {'qr_image': qr_image})


# --- Tool 4: PDF Merger ---
def pdf_merger(request):
    merged_pdf = None

    if request.method == 'POST' and request.FILES.getlist('pdfs'):
        files = request.FILES.getlist('pdfs')
        merger = PdfWriter()

        try:
            for f in files:
                merger.append(f)

            output = io.BytesIO()
            merger.write(output)
            merger.close()

            merged_pdf = base64.b64encode(output.getvalue()).decode()

            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user,
                    tool_name="PDF Merger",
                    details=f"Merged {len(files)} PDFs"
                )

        except Exception as e:
            print(e)

    return render(request, 'tools/pdf_tool.html', {'merged_pdf': merged_pdf})


# --- Tool 5: BG Remover ---
def bg_remover(request):
    return render(request, 'tools/bg_remover.html', {
        'error_message': "Upgrade server for AI feature"
    })


# --- Tool 6: Scan Magic (Optimized) ---
def scan_magic(request):
    result_image = None

    if request.method == 'POST' and request.FILES.get('image'):
        input_file = request.FILES['image']

        if input_file.size > 2 * 1024 * 1024:
            return render(request, 'tools/scanner_tool.html', {'error': 'Max 2MB allowed'})

        file_bytes = np.frombuffer(input_file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        img = cv2.resize(img, (800, 800))  # SPEED BOOST

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        scanned = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        _, buffer = cv2.imencode('.png', scanned)
        result_image = base64.b64encode(buffer).decode()

        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user,
                tool_name="ScanMagic",
                details=f"Scanned: {input_file.name}"
            )

    return render(request, 'tools/scanner_tool.html', {'result_image': result_image})


# --- Tool 7: Age Calculator ---
def age_calculator(request):
    age_data = None

    if request.method == 'POST':
        dob_str = request.POST.get('dob', '')

        if dob_str:
            birth_date = datetime.datetime.strptime(dob_str, "%Y-%m-%d").date()
            today = datetime.date.today()

            years = today.year - birth_date.year
            months = today.month - birth_date.month
            days = today.day - birth_date.day

            if days < 0:
                months -= 1
                days += 30
            if months < 0:
                years -= 1
                months += 12

            age_data = {'years': years, 'months': months, 'days': days}

            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user,
                    tool_name="Age Calculator",
                    details=f"DOB: {dob_str}"
                )

    return render(request, 'tools/age_tool.html', {'age_data': age_data})


# --- Tool 8: Image to PDF ---
def image_to_pdf(request):
    pdf_data = None

    if request.method == 'POST' and request.FILES.getlist('images'):
        image_files = request.FILES.getlist('images')
        image_list = []

        try:
            for f in image_files:
                if f.size > 2 * 1024 * 1024:
                    continue

                img = Image.open(f)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                image_list.append(img)

            if image_list:
                output = io.BytesIO()
                image_list[0].save(
                    output,
                    format="PDF",
                    save_all=True,
                    append_images=image_list[1:]
                )

                pdf_data = base64.b64encode(output.getvalue()).decode()

                if request.user.is_authenticated:
                    ToolHistory.objects.create(
                        user=request.user,
                        tool_name="Image to PDF",
                        details=f"{len(image_list)} images"
                    )

        except Exception as e:
            print(e)

    return render(request, 'tools/img_to_pdf.html', {'pdf_data': pdf_data})


# --- Tool 9: Signature ---
def signature_creator(request):
    if request.method == 'POST' and request.user.is_authenticated:
        ToolHistory.objects.create(
            user=request.user,
            tool_name="Signature",
            details="Created"
        )

    return render(request, 'tools/sign_tool.html')


# --- Tool 10: Focus Studio ---
def focus_studio(request):
    if request.method == 'POST' and request.user.is_authenticated:
        ToolHistory.objects.create(
            user=request.user,
            tool_name="Focus",
            details="Started session"
        )

    return render(request, 'tools/focus_tool.html')


# --- Tool 11: Text to Handwriting (FAST - No Download) ---
def text_to_handwriting(request):
    handwritten_img = None

    if request.method == 'POST':
        text = request.POST.get('content', '')

        if text:
            font_path = os.path.join(settings.BASE_DIR, "static", "handwriting.ttf")

            img = Image.new('RGB', (800, 1000), (255, 255, 255))
            draw = ImageDraw.Draw(img)

            # notebook lines
            for i in range(50, 1000, 40):
                draw.line([(0, i), (800, i)], fill=(200, 230, 255), width=2)

            # margin line
            draw.line([(70, 0), (70, 1000)], fill=(255, 200, 200), width=3)

            try:
                font = ImageFont.truetype(font_path, 30)
            except:
                font = ImageFont.load_default()

            lines = textwrap.wrap(text, width=45)
            y = 60

            for line in lines:
                draw.text((85, y), line, fill=(0, 15, 85), font=font)
                y += 40

            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            handwritten_img = base64.b64encode(buffer.getvalue()).decode()

            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user,
                    tool_name="Handwriting",
                    details="Generated"
                )

    return render(request, 'tools/handwriting_tool.html', {'handwritten_img': handwritten_img})
def blog_list(request):
    blogs = [
        {"title": "QR Code Generator", "slug": "qr-code-generator"},
        {"title": "Image Compression", "slug": "image-compression"},
        {"title": "PDF Merger", "slug": "pdf-merger"},
        {"title": "Digital Signature", "slug": "signature-creator"},
        {"title": "Focus Studio", "slug": "focus-studio"},
        {"title": "Scanner Tool", "slug": "scanner"},
        {"title": "Assignment AI", "slug": "assignment-ai"},
    ]
    return render(request, "blogs/blog_list.html", {"blogs": blogs})


def blog_detail(request, slug):
    return render(request, f"blogs/{slug}.html")

def translate_tool(request):
    translated_text = None
    original_text = ""
    target_lang = "en"

    if request.method == 'POST':
        original_text = request.POST.get('text', '')
        target_lang = request.POST.get('lang', 'en')

        if original_text:
            try:
                # Naya logic jo Python 3.13 par chalega
                translated_text = GoogleTranslator(source='auto', target=target_lang).translate(original_text)

                if request.user.is_authenticated:
                    ToolHistory.objects.create(
                        user=request.user, 
                        tool_name="AI Translator", 
                        details=f"Translated to {target_lang}: {original_text[:30]}..."
                    )
            except Exception as e:
                translated_text = f"Error: {str(e)}"

    return render(request, 'tools/translate_tool.html', {
        'translated_text': translated_text,
        'original_text': original_text,
        'target_lang': target_lang
    })