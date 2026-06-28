import os
import pandas as pd
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

def create_bmp(filepath, width, height, r, g, b):
    """Generate a solid color BMP image in pure Python (no dependencies)."""
    # Padding per row (each row must be multiple of 4 bytes)
    row_size = (width * 3 + 3) & ~3
    pixel_data_size = row_size * height
    file_size = 14 + 40 + pixel_data_size
    
    # 1. File Header (14 bytes)
    header = bytearray(14)
    header[0:2] = b'BM'
    header[2:6] = file_size.to_bytes(4, 'little')
    header[10:14] = (14 + 40).to_bytes(4, 'little')
    
    # 2. DIB Header (40 bytes)
    dib = bytearray(40)
    dib[0:4] = (40).to_bytes(4, 'little')
    dib[4:8] = width.to_bytes(4, 'little')
    dib[8:12] = height.to_bytes(4, 'little')
    dib[12:14] = (1).to_bytes(2, 'little')  # 1 plane
    dib[14:16] = (24).to_bytes(2, 'little') # 24-bit RGB
    dib[20:24] = pixel_data_size.to_bytes(4, 'little')
    
    # 3. Pixel Data (RGB in BGR order)
    pixels = bytearray(pixel_data_size)
    for y in range(height):
        row_offset = y * row_size
        for x in range(width):
            pixel_offset = row_offset + x * 3
            pixels[pixel_offset] = b     # Blue
            pixels[pixel_offset+1] = g   # Green
            pixels[pixel_offset+2] = r   # Red
            
    # Write to file
    with open(filepath, 'wb') as f:
        f.write(header)
        f.write(dib)
        f.write(pixels)
    print(f"Created BMP image at: {filepath}")

# 1. Create client.xlsx data matching the HTML field IDs and rules
# Overwrite with 12 realistic Indian client records representing various combinations
data = {
    "fullName": [
        "Rajesh Kumar", "Sunita Sharma", "Amit Patel", "Priya Nair",
        "Vikram Singh", "Meenakshi Sundaram", "Rahul Verma", "Ananya Chatterjee",
        "Harpreet Singh", "Deepa Reddy", "Sanjay Dutt", "Neha Gupta"
    ],
    "fatherName": [
        "Ramesh Kumar", "Devendra Sharma", "Suresh Patel", "Madhavan Nair",
        "Hari Singh", "Kalimuthu S", "Satish Verma", "Biplab Chatterjee",
        "Jaswant Singh", "Venkat Reddy", "Balraj Dutt", "Ramswaroop Gupta"
    ],
    "dob": [
        "1988-05-15", "1993-11-22", "1985-02-10", "1990-07-30",
        "1978-12-05", "1982-04-18", "1995-09-08", "1991-03-25",
        "1987-10-12", "1989-08-14", "1974-06-20", "1996-01-05"
    ],
    "age": [38, 32, 41, 35, 47, 44, 30, 35, 38, 36, 52, 30],
    "gender": [
        "Male", "Female", "Male", "Female",
        "Male", "Female", "Male", "Female",
        "Male", "Female", "Male", "Female"
    ],
    "marital": [
        "Married", "Unmarried", "Married", "Unmarried",
        "Widowed", "Married", "Unmarried", "Married",
        "Married", "Married", "Married", "Unmarried"
    ],
    "mobile": [
        "9876543210", "8765432109", "9123456789", "8899001122",
        "9988776655", "7766554433", "9080706050", "8070605040",
        "9898989898", "9440123456", "9822334455", "9911223344"
    ],
    "aadhaar": [
        "1234 5678 9012", "9876 5432 1098", "2345 6789 0123", "3456 7890 1234",
        "4567 8901 2345", "5678 9012 3456", "6789 0123 4567", "7890 1234 5678",
        "8901 2345 6789", "9012 3456 7890", "2109 8765 4321", "3210 9876 5432"
    ],
    "address": [
        "House No. 12, Ward 3, Rampur, Alwar, Rajasthan - 301001",
        "Flat 402, Green Meadows, Kothrud, Pune, Maharashtra - 411038",
        "Block C, Villa 5, Satellite Road, Ahmedabad, Gujarat - 380015",
        "House 44, Hill View Layout, Indiranagar, Bangalore, Karnataka - 560038",
        "Village Post Pipar, Tehsil Bilara, Jodhpur, Rajasthan - 342601",
        "12/3 East Car Street, Madurai, Tamil Nadu - 625001",
        "Qtr No. D-3, Sector 4, Bokaro Steel City, Jharkhand - 827004",
        "14A/1 Lake Road, Kolkata, West Bengal - 700029",
        "Farmhouse 1, G.T. Road, Jalandhar, Punjab - 144001",
        "Flat 101, Tirumala Towers, Gachibowli, Hyderabad, Telangana - 500032",
        "55 Pali Hill, Bandra West, Mumbai, Maharashtra - 400050",
        "House No. 8, Civil Lines, Kanpur, Uttar Pradesh - 208001"
    ],
    "landCount": [2, 1, 3, 1, 5, 2, 1, 2, 4, 1, 3, 1],
    "landArea": [4.5, 1.25, 12.4, 2400.0, 8.2, 3.75, 0.5, 10.0, 15.0, 2.5, 5.0, 1500.0],
    "landUnit": [
        "Acres", "Hectares", "Bigha", "Sq. Meter",
        "Acres", "Hectares", "Acres", "Guntha",
        "Acres", "Hectares", "Acres", "Sq. Meter"
    ],
    "landType": [
        "Agricultural", "Residential", "Agricultural", "Residential",
        "Agricultural", "Mixed Use", "Commercial", "Residential",
        "Agricultural", "Commercial", "Mixed Use", "Residential"
    ],
    "khasra": [
        "154/2B", "99/A", "88/1", "402-A",
        "12/A", "221/5", "54", "109/B",
        "33/2", "601", "412/12", "77/C"
    ],
    "state": [
        "Rajasthan", "Maharashtra", "Gujarat", "Karnataka",
        "Rajasthan", "Tamil Nadu", "Jharkhand", "West Bengal",
        "Punjab", "Telangana", "Maharashtra", "Uttar Pradesh"
    ],
    "district": [
        "Alwar", "Pune", "Ahmedabad", "Bangalore",
        "Jodhpur", "Madurai", "Bokaro", "Kolkata",
        "Jalandhar", "Hyderabad", "Mumbai", "Kanpur"
    ],
    "village": [
        "Rampur", "Kothrud", "Satellite", "Indiranagar",
        "Pipar", "Madurai East", "Sector 4", "Lake District",
        "G.T. Road", "Gachibowli", "Bandra", "Civil Lines"
    ],
    "aadhaarFile": ["uploads/aadhaar_card.bmp"] * 12,
    "pattaFile": ["uploads/patta_doc.pdf"] * 12,
    "photoFile": ["uploads/photo.bmp"] * 12
}

df = pd.DataFrame(data)
excel_path = DATA_DIR / "clients.xlsx"
try:
    df.to_excel(excel_path, index=False)
except PermissionError:
    print(f"\n[ERROR] Permission Denied: Could not write to {excel_path} because the file is open.")
    print("Please close Microsoft Excel or any other spreadsheet editor having this file open, and run this script again.\n")
    import sys
    sys.exit(1)
print(f"Created sample Excel file at: {excel_path}")

# 2. Create sample images under uploads/
create_bmp(UPLOADS_DIR / "aadhaar_card.bmp", 300, 200, 26, 58, 108)  # Government Blue
create_bmp(UPLOADS_DIR / "photo.bmp", 150, 150, 192, 57, 43)  # Red Box

# 3. Create sample PDF files under uploads/
minimal_pdf_content = (
    b"%PDF-1.4\n"
    b"1 0 obj <</Type/Catalog/Pages 2 0 R>> endobj\n"
    b"2 0 obj <</Type/Pages/Kids[3 0 R]/Count 1>> endobj\n"
    b"3 0 obj <</Type/Page/Parent 2 0 R/Resources<<>>/MediaBox[0 0 595 842]/Contents 4 0 R>> endobj\n"
    b"4 0 obj <</Length 47>> stream\n"
    b"BT /F1 24 Tf 100 700 Td (Land Ownership Verification Document) Tj ET\n"
    b"endstream\n"
    b"endobj\n"
    b"xref\n"
    b"0 5\n"
    b"0000000000 65535 f\n"
    b"0000000009 00000 n\n"
    b"0000000056 00000 n\n"
    b"0000000111 00000 n\n"
    b"0000000212 00000 n\n"
    b"trailer <</Size 5/Root 1 0 R>>\n"
    b"startxref\n"
    b"306\n"
    b"%%EOF\n"
)

patta_path = UPLOADS_DIR / "patta_doc.pdf"
with open(patta_path, "wb") as f:
    f.write(minimal_pdf_content)
print(f"Created sample PDF at: {patta_path}")

print("Demo files setup complete!")
