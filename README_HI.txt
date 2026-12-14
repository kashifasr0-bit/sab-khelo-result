SAB KHELO SAB JEETO - RESULT WEBSITE

इस पहले संस्करण में:
- सार्वजनिक पेज पर नवीनतम 0-9 रिजल्ट
- पिछले 50 रिजल्ट की हिस्ट्री
- Admin login
- Admin पैनल से 0-9 का रिजल्ट पोस्ट करना
- गलत पोस्ट हटाना

लोकल टेस्ट:
1. Python 3.10+ इंस्टॉल करें।
2. टर्मिनल में: pip install -r requirements.txt
3. ADMIN_PASSWORD_HASH और SECRET_KEY environment variables सेट करें।
4. python app.py चलाएँ।

जरूरी सुरक्षा/होस्टिंग:
- लाइव करने से पहले SECRET_KEY को मजबूत और निजी रखें।
- ADMIN_PASSWORD_HASH में पासवर्ड का Werkzeug hash रखें; साधारण पासवर्ड न रखें।
- DATABASE_URL में PostgreSQL connection URL रखें। Render की सामान्य temporary filesystem पर SQLite डेटा स्थायी नहीं रहता, इसलिए लाइव वेबसाइट के लिए PostgreSQL लगाएँ।
- ADMIN_PASSWORD_HASH और DATABASE_URL को GitHub पर कभी अपलोड न करें।
