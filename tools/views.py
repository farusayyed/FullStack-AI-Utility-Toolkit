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
# from rembg import remove # AI Library
from PIL import Image
import cv2
import numpy as np
import datetime 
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
    # Asli logic ki jagah ek message dikha dein
    return render(request, 'tools/bg_remover.html', {
        'error_message': "AI Background Remover requires more RAM. Please upgrade to a premium server to use this feature."
    })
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
def age_calculator(request):
    age_data = None
    if request.method == 'POST':
        dob_str = request.POST.get('dob', '')
        if dob_str:
            # 1. Date of Birth ko Python format mein badalna
            birth_date = datetime.datetime.strptime(dob_str, "%Y-%m-%d").date()
            today = datetime.date.today()
            
            # 2. Asli Calculation (Years, Months, Days)
            years = today.year - birth_date.year
            months = today.month - birth_date.month
            days = today.day - birth_date.day

            # Agar mahina ya din minus mein ho toh adjust karna
            if days < 0:
                months -= 1
                days += 30
            if months < 0:
                years -= 1
                months += 12

            age_data = {
                'years': years,
                'months': months,
                'days': days
            }

            # 3. History Save karna
            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user, 
                    tool_name="Age Calculator", 
                    details=f"DOB: {dob_str} | Result: {years}y {months}m"
                )

    return render(request, 'tools/age_tool.html', {'age_data': age_data})
from PIL import Image
import io
import base64

def image_to_pdf(request):
    pdf_data = None
    if request.method == 'POST' and request.FILES.getlist('images'):
        image_files = request.FILES.getlist('images')
        image_list = []

        try:
            for f in image_files:
                img = Image.open(f)
                # Image ko RGB mein convert karna zaroori hai PDF banane ke liye
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                image_list.append(img)

            if image_list:
                # Pehli image ko base banakar baaki sab ko append karna
                output = io.BytesIO()
                image_list[0].save(output, format="PDF", save_all=True, append_images=image_list[1:])
                
                # Base64 mein badalna taki direct download ho sake
                pdf_data = base64.b64encode(output.getvalue()).decode()

                if request.user.is_authenticated:
                    ToolHistory.objects.create(
                        user=request.user, 
                        tool_name="Image to PDF", 
                        details=f"Converted {len(image_list)} images to PDF"
                    )
        except Exception as e:
            print(f"Error: {e}")

    return render(request, 'tools/img_to_pdf.html', {'pdf_data': pdf_data})
def signature_creator(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user, 
                tool_name="Digital Signature", 
                details="Created a new digital signature"
            )
    return render(request, 'tools/sign_tool.html')

def focus_studio(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            ToolHistory.objects.create(
                user=request.user, 
                tool_name="Focus Studio", 
                details="Started a deep work session"
            )
    return render(request, 'tools/focus_tool.html')

import os, io, base64, textwrap, requests
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings

def text_to_handwriting(request):
    handwritten_img = None
    if request.method == 'POST':
        text = request.POST.get('content', '')
        if text:
            # --- STEP 1: FONT AUTO-DOWNLOAD LOGIC ---
            font_path = os.path.join(settings.BASE_DIR, "static", "handwriting.ttf")
            if not os.path.exists(font_path):
                # Agar font nahi hai, toh internet se download karo (Dancing Script font)
                font_url = "https://github.com/google/fonts/raw/main/ofl/dancingscript/DancingScript%5Bwght%5D.ttf"
                response = requests.get(font_url)
                with open(font_path, "wb") as f:
                    f.write(response.content)

            # --- STEP 2: CREATE NOTEBOOK PAGE DYNAMICALLY ---
            # Hum ek 800x1000 ka safed kagaz bana rahe hain
            img = Image.new('RGB', (800, 1000), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)

            # Neeli lines draw karna (Jaise notebook mein hoti hain)
            for i in range(50, 1000, 40):
                draw.line([(0, i), (800, i)], fill=(200, 230, 255), width=2)
            
            # Laal margin line draw karna
            draw.line([(70, 0), (70, 1000)], fill=(255, 200, 200), width=3)

            # --- STEP 3: WRITE TEXT ON PAGE ---
            try:
                font = ImageFont.truetype(font_path, 30)
            except:
                font = ImageFont.load_default()

            # Text ko lines mein todna taaki margin ke andar rahe
            lines = textwrap.wrap(text, width=45)
            
            y_text = 60 # Shuruat ki unchai
            for line in lines:
                # Margin (75px) se shuru karke likhna
                draw.text((85, y_text), line, fill=(0, 15, 85), font=font)
                y_text += 40 

            # --- STEP 4: OUTPUT TO BROWSER ---
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            handwritten_img = base64.b64encode(buffer.getvalue()).decode()

            if request.user.is_authenticated:
                ToolHistory.objects.create(
                    user=request.user, 
                    tool_name="Assignment AI", 
                    details="Generated handwritten page"
                )

    return render(request, 'tools/handwriting_tool.html', {'handwritten_img': handwritten_img})