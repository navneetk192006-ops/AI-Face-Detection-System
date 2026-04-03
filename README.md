#  Face Attendance System

An AI-based Face Attendance System that automates attendance marking using real-time face detection and recognition. The system records user details along with timestamped attendance and allows exporting records to PDF.

...

## Features

-  Real-time face detection using webcam
-  Face recognition for identifying individuals
-  User registration with name and basic details
-  Automatic attendance marking with date and time
-  Attendance stored in Excel file
-  Export attendance records to PDF
-  Reduces manual errors and improves efficiency

---

##  Tech Stack

- **Programming Language:** Python  
- **Libraries Used:** OpenCV, NumPy, Pandas  
- **Tools:** Python 3.x  

---

##  How It Works

1. The system captures the user's face through the webcam.
2. User enters their name and required details.
3. The face data is processed and stored for recognition.
4. When the face is detected again:
   - The system identifies the user
   - Marks attendance automatically
   - Records **name, date, and exact time**
5. Attendance data is saved into an Excel file.
6. Users can export attendance reports as a PDF.

---

📸 Output
Detects faces via webcam
Recognizes registered users
Marks attendance automatically

->Future Improvements
Add GUI interface
Integrate database (MySQL)
Improve accuracy with deep learning models
