import base64
import io
from pypdf import PdfReader

def parse_uploaded_file(contents, filename):
    """
    Parses the uploaded file (PDF or TXT) and returns the text content.
    """
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    try:
        if 'pdf' in filename.lower():
            reader = PdfReader(io.BytesIO(decoded))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        elif 'txt' in filename.lower() or 'md' in filename.lower():
            return decoded.decode('utf-8')
        else:
            return "Unsupported file format. Please upload PDF or TXT."
    except Exception as e:
        print(f"Error parsing file: {e}")
        return "Error parsing file."
