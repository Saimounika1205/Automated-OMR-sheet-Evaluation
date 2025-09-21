from fastapi import FastAPI, UploadFile, File, Query
import cv2
import numpy as np

app = FastAPI()

# Answer Key for Set A
ANSWER_KEY_A = {
    '1': 'a', '2': 'c', '3': 'c', '4': 'c', '5': 'c', '6': 'a', '7': 'c', '8': 'c', '9': 'b', '10': 'c',
    '11': 'a', '12': 'a', '13': 'd', '14': 'a', '15': 'b', '16': 'a', '17': 'c', '18': 'd', '19': 'a', '20': 'b',
    '21': 'a', '22': 'd', '23': 'b', '24': 'a', '25': 'c', '26': 'b', '27': 'a', '28': 'b', '29': 'd', '30': 'c',
    '31': 'c', '32': 'a', '33': 'c', '34': 'c', '35': 'a', '36': 'b', '37': 'd', '38': 'b', '39': 'a', '40': 'b',
    '41': 'c', '42': 'c', '43': 'c', '44': 'b', '45': 'b', '46': 'a', '47': 'c', '48': 'b', '49': 'd', '50': 'a',
    '51': 'c', '52': 'b', '53': 'c', '54': 'b', '55': 'a', '56': 'b', '57': 'b', '58': 'a', '59': 'a', '60': 'b',
    '61': 'b', '62': 'c', '63': 'a', '64': 'b', '65': 'c', '66': 'b', '67': 'b', '68': 'c', '69': 'd', '70': 'b',
    '71': 'b', '72': 'b', '73': 'd', '74': 'b', '75': 'a', '76': 'b', '77': 'b', '78': 'b', '79': 'b', '80': 'b',
    '81': 'a', '82': 'b', '83': 'c', '84': 'b', '85': 'c', '86': 'b', '87': 'b', '88': 'b', '89': 'a', '90': 'b',
    '91': 'c', '92': 'b', '93': 'c', '94': 'b', '95': 'b', '96': 'b', '97': 'c', '98': 'a', '99': 'b', '100': 'c'
}

# Answer Key for Set B
ANSWER_KEY_B = {
    '1': 'a', '2': 'b', '3': 'd', '4': 'b', '5': 'b', '6': 'd', '7': 'c', '8': 'c', '9': 'a', '10': 'c',
    '11': 'a', '12': 'b', '13': 'd', '14': 'c', '15': 'c', '16': 'a', '17': 'c', '18': 'b', '19': 'd', '20': 'c',
    '21': 'a', '22': 'a', '23': 'b', '24': 'a', '25': 'b', '26': 'a', '27': 'b', '28': 'b', '29': 'c', '30': 'c',
    '31': 'b', '32': 'c', '33': 'b', '34': 'c', '35': 'a', '36': 'a', '37': 'a', '38': 'b', '39': 'b', '40': 'a',
    '41': 'b', '42': 'a', '43': 'd', '44': 'b', '45': 'c', '46': 'b', '47': 'b', '48': 'b', '49': 'b', '50': 'b',
    '51': 'c', '52': 'a', '53': 'c', '54': 'a', '55': 'c', '56': 'c', '57': 'b', '58': 'a', '59': 'b', '60': 'c',
    '61': 'b', '62': 'b', '63': 'b', '64': 'd', '65': 'c', '66': 'b', '67': 'b', '68': 'a', '69': 'b', '70': 'b',
    '71': 'b', '72': 'c', '73': 'a', '74': 'd', '75': 'b', '76': 'b', '77': 'd', '78': 'a', '79': 'b', '80': 'a',
    '81': 'b', '82': 'c', '83': 'b', '84': 'a', '85': 'c', '86': 'b', '87': 'b', '88': 'a', '89': 'b', '90': 'd',
    '91': 'c', '92': 'd', '93': 'b', '94': 'b', '95': 'b', '96': 'c', '97': 'c', '98': 'b', '99': 'b', '100': 'c'
}

@app.get("/")
def home():
    return {"message": "OMR Evaluation API is running"}

@app.post("/upload/")
async def upload_file(
    file: UploadFile = File(...),
    set_version: str = Query("A", description="Specify 'A' or 'B' to select the answer key.")
):
    # Select the correct answer key based on the 'set_version' query parameter
    if set_version.upper() == "B":
        ANSWER_KEY = ANSWER_KEY_B
    else:
        ANSWER_KEY = ANSWER_KEY_A

    # Read the image from the upload
    contents = await file.read()
    np_image = np.frombuffer(contents, np.uint8)
    omr_image = cv2.imdecode(np_image, cv2.IMREAD_COLOR)

    # 1. Image Preprocessing
    gray = cv2.cvtColor(omr_image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

    # 2. Bubble Detection & Grouping (Simplified Grid Approach)
    num_questions = 100
    questions_per_column = 20
    num_columns = 5

    (h, w) = thresh.shape
    omr_roi = thresh[int(h * 0.1):int(h * 0.9), int(w * 0.05):int(w * 0.95)]
    
    student_responses = {}
    
    for col_idx in range(num_columns):
        col_width = omr_roi.shape[1] // num_columns
        col_roi = omr_roi[:, col_idx * col_width:(col_idx + 1) * col_width]
        
        for row_idx in range(questions_per_column):
            q_height = col_roi.shape[0] // questions_per_column
            q_roi = col_roi[row_idx * q_height:(row_idx + 1) * q_height, :]
            
            answers_in_row = []
            
            for answer_idx in range(4):
                ans_width = q_roi.shape[1] // 4
                ans_roi = q_roi[:, answer_idx * ans_width:(answer_idx + 1) * ans_width]
                
                total_pixels = cv2.countNonZero(ans_roi)
                answers_in_row.append(total_pixels)
                
            max_pixels = max(answers_in_row)
            
            if max_pixels > 50: # Threshold for a marked answer
                marked_answer_index = answers_in_row.index(max_pixels)
                options = ['a', 'b', 'c', 'd']
                student_responses[str(col_idx * questions_per_column + row_idx + 1)] = options[marked_answer_index]
            else:
                student_responses[str(col_idx * questions_per_column + row_idx + 1)] = None

    # 3. Score Calculation
    subject_scores = {
        "Data Analytics": 0, "AI/ML": 0, "Generative AI": 0,
        "Subject 4": 0, "Subject 5": 0
    }
    total_score = 0
    
    for question_num, answer in student_responses.items():
        if ANSWER_KEY.get(question_num) == answer:
            total_score += 1
            if 1 <= int(question_num) <= 20:
                subject_scores["Data Analytics"] += 1
            elif 21 <= int(question_num) <= 40:
                subject_scores["AI/ML"] += 1
            elif 41 <= int(question_num) <= 60:
                subject_scores["Generative AI"] += 1
            elif 61 <= int(question_num) <= 80:
                subject_scores["Subject 4"] += 1
            elif 81 <= int(question_num) <= 100:
                subject_scores["Subject 5"] += 1

    # 4. Return JSON Response
    return {
        "status": "processed",
        "filename": file.filename,
        "student_id": "NA",
        "set_version": set_version.upper(),
        "subject_scores": subject_scores,
        "total_score": total_score
    }