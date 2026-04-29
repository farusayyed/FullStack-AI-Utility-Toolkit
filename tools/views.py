from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from PIL import Image
import os
import qrcode
from io import BytesIO
import base64
from pypdf import PdfWriter # PDF jodne ke liye
import io
from .models import ToolHistory
from django.conf import settings
from rembg import remove # AI Library
from PIL import Image
import cv2
import numpy as np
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
            
        context = {
            'original_text': text,
            'result': result,
            'word_count': len(text.split()),
            'char_count': len(text)
        }
        return render(request, 'tools/text_tool.html', context)

    return render(request, 'tools/text_tool.html')


# --- Tool 2: Image Compressor ---
def image_compressor(request):
    if request.method == 'POST' and request.FILES.get('image'):
        user_image = request.FILES['image']
        quality = int(request.POST.get('quality', 60))

        fs = FileSystemStorage()
        filename = fs.save(user_image.name, user_image)
        filepath = fs.path(filename)

        img = Image.open(filepath)
        compressed_filename = 'compressed_' + filename
        compressed_path = os.path.join(settings.MEDIA_ROOT, compressed_filename)
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        img.save(compressed_path, "JPEG", quality=quality)

        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user, 
                tool_name="Image Compressor", 
                details=f"Compressed {user_image.name} at {quality}%"
            )

        context = {
            'compressed_url': settings.MEDIA_URL + compressed_filename,
            'original_size': round(user_image.size / 1024, 2),
            'compressed_size': round(os.path.getsize(compressed_path) / 1024, 2)
        }
        return render(request, 'tools/image_tool.html', context)

    return render(request, 'tools/image_tool.html')


# --- Tool 3: QR Generator (Ismein galti thi) ---
def qr_generator(request):
    qr_image = None
    if request.method == 'POST':
        data = request.POST.get('qr_data', '')
        if data:
            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user, 
                    tool_name="QR Generator", 
                    details=f"Generated for: {data[:50]}"
                )

            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue()).decode()

    # ZAROORI: Ye line ekdam left mein honi chahiye (def ke seedh mein nahi, par pehle 'if' ke barabar)
    return render(request, 'tools/qr_tool.html', {'qr_image': qr_image})

def pdf_merger(request):
    merged_pdf_url = None
    if request.method == 'POST' and request.FILES.getlist('pdfs'):
        files = request.FILES.getlist('pdfs') # Saari PDF files uthao
        merger = PdfWriter()

        try:
            for f in files:
                merger.append(f)
            
            # Memory mein PDF taiyar karna
            output = io.BytesIO()
            merger.write(output)
            merger.close()
            
            # Base64 mein badalna taki direct download ho sake (Physical space bachega)
            pdf_data = base64.b64encode(output.getvalue()).decode()
            merged_pdf_url = pdf_data

            # History Save karna (Professional Touch)
            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user, 
                    tool_name="PDF Merger", 
                    details=f"Merged {len(files)} PDF files"
                )
        except Exception as e:
            print(f"Error: {e}")

    return render(request, 'tools/pdf_tool.html', {'merged_pdf': merged_pdf_url})

def bg_remover(request):
    import os
    os.environ['U2NET_HOME'] = os.path.join(settings.BASE_DIR, 'models')
    result_image = None
    if request.method == 'POST' and request.FILES.get('image'):
        input_file = request.FILES['image']
        
        # 1. Image ko read karna
        input_img = Image.open(input_file)
        
        # 2. AI Magic (Background hatana)
        output_img = remove(input_img)
        
        # 3. Memory mein save karke browser ke liye taiyar karna
        buffer = io.BytesIO()
        output_img.save(buffer, format="PNG")
        result_image = base64.b64encode(buffer.getvalue()).decode()

        # 4. History save karna
        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user, 
                tool_name="Magic BG Remover", 
                details=f"Processed: {input_file.name}"
            )

    return render(request, 'tools/bg_remover.html', {'result_image': result_image})
def scan_magic(request):
    result_image = None
    if request.method == 'POST' and request.FILES.get('image'):
        input_file = request.FILES['image']
        
        
        file_bytes = np.frombuffer(input_file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
    
        scanned = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

     
        _, buffer = cv2.imencode('.png', scanned)
        result_image = base64.b64encode(buffer).decode()

    
        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user, 
                tool_name="ScanMagic", 
                details=f"Scanned: {input_file.name}"
            )

    return render(request, 'tools/scanner_tool.html', {'result_image': result_image})