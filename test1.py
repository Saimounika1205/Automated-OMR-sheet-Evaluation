import cv2

# Load the image
image = cv2.imread("sample_sheets/Img1.jpeg")  # replace with your file name

# Convert the image to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Show the grayscale image
cv2.imshow("Gray OMR Sheet", gray)

# Wait until a key is pressed
cv2.waitKey(0)

# Close all windows
cv2.destroyAllWindows()
