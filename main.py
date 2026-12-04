#version 1.9
#Detective panda!!!
"""
The following imports came from the research I did into
Steganography.Each is described below. 
from drafter import * :Import for drater
from dataclasses import dataclass : import
for the dataclasses
from bakery import assert_equal:Import for
test cases 
import PIL.Image as PILImage : Imports the
Image module from the Pillow library.
from PIL import UnidentifiedImageError :imports
a specific error from the Pillow library
import builtins :Imports Python's built-in
functions and objects.
from io import BytesIO: Imports BytesIO,
which allows you to treat bytes stored in memory like a file.
"""
#Imports
from drafter import *
from dataclasses import dataclass
from bakery import assert_equal
import PIL.Image as PILImage
from PIL import UnidentifiedImageError
import builtins
from io import BytesIO

#Dataclass defintions
"""
    Dataclass Project has 4 feilds that represent the users project they are described below
    name: is the name of the project 
    original_message: is the holder of the original message that will
    be changed and encrypted to hid in the image 
    encoded_message: is the encrypted message that the user wants to decrypt
    status: Stores and shows that status of the action performed by the user.
    It will chage depening on the projects status. 
"""
@dataclass
class Project:
    file_name: str
    image_path: str
    message: str
    status: str

"""
    The State dataclass has 8 feilds and the dataclass is in charge of storing
    the information for the Steganography site.
    User_name: This represents the user's name and hold for the history page 
    Projects: keeps a list of the projects the user performs 
    History: This is the history of the actions performed by the user
    Total_encoded: the count of how many encryptions the user performs 
    Total_decoded: the count of how many decription the user performs 
    Theme: the theme of the website is is changable in the settings page
    encoded_image: PILImage.Image | None: stores the image from the user
    decoded_message: stores the message that is extracted from the image and dedcoded
"""
@dataclass
class State:
    user_name: str
    projects: list[Project]
    history: list[str]
    total_encoded: int
    total_decoded: int
    theme: str
    encoded_image: bytes | None
    decoded_message: str


#initaial state creates the starting information for the site
#Everything starts at the default which is eitheir
#0, none, or light

initial_state = State(
    user_name="Detective Panda",
    projects=[],
    history=[],
    total_encoded=0,
    total_decoded=0,
    theme="light",
    encoded_image=None,
    decoded_message=""
)



#Functions
    
#Image uploader
"""
the function upload_image is so the user can upload their image. It takes the file_name
and image_path which are form the project dataclass as arguments for the function.
The only image types that are allowed to be uploaded are PNG as JPG loses some of the data
when it gets compressed.

try: tells thonny to try and run the program if it fails the except statement handles the case   
the point of the try section is to use the open the image using the argument image_path
as a file and if the format is not a PNG you get an error. If it passes than
the image loads and return a copy of the image as the with statment closes the
file.

Expect _____ :means is an error code depending on the senario. I did some research
every scource I found showed an Expect ____ code and originaly did not have them and
Thonny started giving me various error codes and made another tab that explained them.

FileNotFoundError = Image file not found
UnidentifiedImageError = Unable to identify image file
OSError = Unable to open image

"""
def upload_image(file_name: str, image_path) -> PILImage.Image | str:

    # Check that the file is a PNG
    if not file_name.lower().endswith(".png"):
        return "Error: Image must be a PNG file"

    try:
        with PILImage.open(image_path) as image:

            if image.format != "PNG":
                return "Error: Invalid PNG image"

            image.load()
            return image.copy()
#error meassages from the error shown
    except FileNotFoundError:
        return "Error: Image file not found"

    except UnidentifiedImageError:
        return "Error: Unable to identify image file"

    except OSError:
        return "Error: Unable to open image"




# Test 1: Checks if an actual PNG image


#assert_equal(upload_image("picture.png", "picture.png").format, "PNG")

# Test 2:Checks a File that is not a PNG
assert_equal(upload_image("picture.jpg", "picture.jpg"),"Error: Image must be a PNG file")

# Test 3:Checks an Uppercase PNG file
#assert_equal(upload_image("picture.PNG", "picture.PNG").format, "PNG")

# Test 4:Checks for a Missing image
assert_equal(upload_image("missing.png", "missing.png"),"Error: Image file not found")



   
#Encode_message function
    
"""
the function encode_message takes the message the user uploads and turns it into
binary code so it can be embeded into the image the user uploads. It uses a for loop
to loop over every charcter in the message and truns it into binary using the
line: binary_character = format(ord(character), "08b"). Then you add the binary
characters into the binary_message and that is what gets returned 
"""


def encode_message(message: str) -> str:
    #Place holder that will hold the message
    binary_message = ""
#loops through every character in the message and changes it to binary
    for character in message:
        binary_character = format(ord(character), "08b")
        binary_message += binary_character
        
#returns the binary message 
    return binary_message

# Test 1: Single character
assert_equal(encode_message("A"), "01000001")

# Test 2: Two characters
assert_equal(encode_message("Hi"), "0100100001101001")

# Test 3: Empty message
assert_equal(encode_message(""), "")

# Test 4: Numbers
assert_equal(encode_message("1"), "00110001")
    
    
    
#Hide_message function
"""
hide_message function is in charge of thaking the binary_message that was created
in the encode_message function and it hides it in the image the user uploads.
This function takes 2 arguments image from the upload image function and binary message
from the encode function. It can be broken into 5 parts. 

1)Receive the image and binary message -> checks the message
is only binary 
2)Make a copy of the image so the original stays unchanged.
3)Make sure the image has enough capacity.
4)Embed the binary data.
5)Return the modified image.

Advanced techniques->
The bitwise AND operator (&) with 254 changes the last binary digit of the red
value to 0 while preserving the other bits.

# The bitwise OR operator (|) then inserts the secret bit into the last binary
digit of the red value.




"""
def hide_message(image: PILImage.Image, binary_message: str) -> PILImage.Image:

    # Check that the message only contains binary digits
    if any(bit not in "01" for bit in binary_message):
        raise ValueError("Message must contain only binary digits")

    # Make a copy of the original image
    encoded_image = image.copy().convert("RGB")

    # Store the message length using 32 bits
    message_length = format(len(binary_message), "032b")

    # Combine the length and message
    full_message = message_length + binary_message

    # Check if the image has enough space
    width, height = encoded_image.size

    if len(full_message) > width * height:
        raise ValueError("Image does not have enough capacity")

    # Access the image pixels
    pixels = encoded_image.load()

    if pixels is None:
        raise ValueError("Unable to access image pixels")

    # Hide each bit in the red channel
    for i, bit in enumerate(full_message):
        x = i % width
        y = i // width

        pixel = encoded_image.getpixel((x, y))

        if not isinstance(pixel, tuple):
            raise ValueError("Invalid RGB pixel")

        red, green, blue = pixel

        new_red = (red & 254) | int(bit)

        pixels[x, y] = (new_red, green, blue)

    return encoded_image

# Test 1: Check that the function returns an image
test_image = hide_message(PILImage.new("RGB", (100, 100)), "01000001")

assert_equal(isinstance(test_image, PILImage.Image), True)


# Test 2: Check that the returned image has the same dimensions
test_image = hide_message(PILImage.new("RGB", (100, 100)), "01000001")

assert_equal(test_image.size, (100, 100))


# Test 3: Check that the original image is not modified
original_image = PILImage.new("RGB", (100, 100), (100, 100, 100))

hide_message(original_image, "01000001")

assert_equal(original_image.getpixel((0, 0)), (100, 100, 100))


# Test 4: Check that an empty binary message can be hidden
test_image = hide_message(PILImage.new("RGB", (100, 100)), "")

assert_equal(isinstance(test_image, PILImage.Image), True)
    

#Save_image function
"""
The save_image function takes the modified image and saves it
as a PNG file at the specified file path. Again, since we
do not want to lose data we are still using PNG instead
of JPEG. Then it returns the file path of the saved image.
"""

def save_image(image: PILImage.Image, file_path: str) -> str:

    # Save the image as a PNG
    image.save(file_path, format="PNG")

    # Return the file path
    return file_path
    
    
# Test 1: Check that the function returns the correct filename
test_image = PILImage.new("RGB", (100, 100))

assert_equal(save_image(test_image, "test_output.png"), "test_output.png")

# Test 2: Check that a different image size can be saved
test_image = PILImage.new("RGB", (200, 150))

save_image(test_image, "test3.png")

saved_image = PILImage.open("test3.png")

assert_equal(saved_image.size, (200, 150))

# Test 3: Check that an image with different colours can be saved
test_image = PILImage.new("RGB", (10, 10), (255, 0, 0))

save_image(test_image, "test4.png")

saved_image = PILImage.open("test4.png")

assert_equal(saved_image.getpixel((0, 0)), (255, 0, 0))

# Test 4: Check that the saved image has the correct pixel values
test_image = PILImage.new("RGB", (50, 50), (100, 150, 200))

save_image(test_image, "test2.png")

saved_image = PILImage.open("test2.png")

assert_equal(saved_image.getpixel((0, 0)), (100, 150, 200))

   
   
   

#extract function
"""
The exctract_message function is ment to take an image and remove the
embeeded bianry message. The function can be broken into 5 steps.
1) it needs to convert the image to RGB
2) it needs to access the image pixels
3) it needs to extract the first 32 bits since the message_length was stored in the
hide_message function usinf the first 32 bits.
4) it needs to make the 32 bits back into the origianal message length.
5) it needs to return to the original message.

"""
def extract_message(image: PILImage.Image) -> str:

    # Convert the image to RGB
    image = image.convert("RGB")

    # Load the image pixels
    pixels = image.load()

    if pixels is None:
        raise ValueError("Unable to access image pixels")

    # Check that the image has enough pixels for the header
    width, height = image.size

    if width * height < 32:
        raise ValueError("Image is too small to contain a message")

    # Create an empty string for the length bits
    length_bits = ""

    # Extract the first 32 bits
    for i in range(32):
        x = i % width
        y = i // width

        pixel = image.getpixel((x, y))

        if not isinstance(pixel, tuple):
            raise ValueError("Invalid RGB pixel")

        red = pixel[0]

        length_bits += str(red & 1)

    # Convert binary length into an integer
    message_length = int(length_bits, 2)

    # Check that the message fits inside the image
    if message_length > (width * height) - 32:
        raise ValueError("Invalid message length")

    # Create an empty string for the binary message
    binary_message = ""

    # Extract the actual binary message
    for i in range(32, 32 + message_length):
        x = i % width
        y = i // width

        pixel = image.getpixel((x, y))

        if not isinstance(pixel, tuple):
            raise ValueError("Invalid RGB pixel")

        red = pixel[0]

        binary_message += str(red & 1)

    # Return the extracted binary message
    return binary_message
    
# Test 1: Extract a message containing spaces
test_image = PILImage.new("RGB", (100, 100))
binary_message  = encode_message("Hello World")
encoded_image = hide_message(test_image, binary_message)

assert_equal(extract_message(encoded_image),encode_message("Hello World"))

# Test 2: Extract a single character
test_image = PILImage.new("RGB", (100, 100))
binary_message  = encode_message("A")
encoded_image  = hide_message(test_image, binary_message)

assert_equal(extract_message(encoded_image), "01000001")


# Test 3: Extract multiple characters
test_image = PILImage.new("RGB", (100, 100))
binary_message = encode_message("Hello")
encoded_image  = hide_message(test_image, binary_message)

assert_equal(extract_message(encoded_image), "0100100001100101011011000110110001101111")


# Test 4: Extract an empty message
test_image = PILImage.new("RGB", (100, 100))
binary_message = encode_message("")
encoded_image = hide_message(test_image, binary_message)

assert_equal(extract_message(encoded_image), "")


# Test 5: Extract numbers
test_image = PILImage.new("RGB", (100, 100))
binary_message = encode_message("123")
encoded_image = hide_message(test_image, binary_message)

assert_equal(extract_message(encoded_image), "001100010011001000110011")


#decode function
"""
The purpose of this function is to convert the binary code back into
the actual message. This function takes the binary_message as an argument and produces the
message a str. 
"""
def decode_message(binary_message: str)->str :
    # Create an empty string
    decoded_message = ""

    # Check that the message contains only binary digits
    if any(bit not in "01" for bit in binary_message):
        raise ValueError("Message must contain only binary digits")

    # Check that the message has complete groups of 8 bits
    if len(binary_message) % 8 != 0:
        raise ValueError("Invalid binary message length")

    # Loop through the binary message in groups of 8
    for i in range(0, len(binary_message), 8):

        # Extract 8 bits
        byte = binary_message[i:i + 8]

        # Convert binary into an integer
        decimal_value = int(byte, 2)

        # Convert integer into a character
        decoded_message += chr(decimal_value)

    # Return the decoded message
    return decoded_message

# Test 1: Single character
assert_equal(decode_message("01000001"), "A")

# Test 2: Multiple characters
assert_equal(decode_message("0100100001101001"), "Hi")

# Test 3: Empty message
assert_equal(decode_message(""), "")

# Test 4: Numbers
assert_equal(decode_message("0011000100110010"), "12")

# Test 5: Spaces
assert_equal(decode_message(encode_message("Hello World")), "Hello World")

# Test 6: Special characters
assert_equal(decode_message(encode_message("Hello!")), "Hello!")
      
   
   
# Theme helper function
def get_theme_colors(theme: str):

    if theme == "dark":
        return {
            "background": "#222222",
            "text": "#FFFFFF"
        }

    else:
        return {
            "background": "#FFFFFF",
            "text": "#000000"
        }


# Themed page helper function
"""
The themed_page took a lot of research to do and code
I used a little bit of CSS code to formulate this as it seemed like the most
sraight froward aproch from my research.I will have a brake down below.
1) f(triple quotations)
f tells the python code that the follwing
code is a formated string and the triple quotations
string together multiple lines.

2) body {
    background-color: {colors["background"]} !important;
    color: {colors["text"]} !important;
} : the body refers to the entire webpage.
background-color changes the background colour.
color changes the text colour.
{colors["background"]} retrieves the background colour from your Python dictionary.
{colors["text"]} retrieves the text colour from your Python dictionary.
!important tells the browser to prioritize this CSS rule over competing rules with lower priority.

3) body * {
    color: {colors["text"]} !important;
} :Again the body refers to the webpage.
* is called the universal selector. It selects all elements inside the body.
color changes their text colour.

4) select {
    background-color: {colors["background"]} !important;
    color: {colors["text"]} !important;
    border: 1px solid {colors["text"]} !important;
} :select targets the dropdown menu.
background-color changes its background.
color changes the text inside it.
border adds an outline around it.
1px means the border is one pixel thick.
solid means the border is a continuous line

5) select option {
    background-color: {colors["background"]} !important;
    color: {colors["text"]} !important;
} :This controls the individual choices inside the dropdown.
The option selector makes sure those choices also have the correct
background and text colours.
"""
def themed_page(state: State, components: list) -> Page:

    colors = get_theme_colors(state.theme)

    page_css = f"""
    body {{
        background-color: {colors["background"]} !important;
        color: {colors["text"]} !important;
    }}

    body * {{
        color: {colors["text"]} !important;
    }}

    select {{
        background-color: {colors["background"]} !important;
        color: {colors["text"]} !important;
        border: 1px solid {colors["text"]} !important;
    }}

    select option {{
        background-color: {colors["background"]} !important;
        color: {colors["text"]} !important;
    }}
    """

    return Page(state, components, css=page_css)
   
   
     
   
#routes
    
#route for home page
"""
It makes a the home page of the site and it has 5 buttons:
1) encode 2) decode 3)view history 4) settings 5) about button
it displays the sites name and text to quide the user.
"""
@route
def index(state: State) -> Page:
    return themed_page(state, [
        Header("Welcome to Detective Panda!"),
        Text("Your personal Steganography workspace."),
        Text("Hide secret messages inside PNG images "
             "and retrieve them whenever you need."),
        Button("About Detective Panda", "/about_page"),
        Button("Encode a Message", "/encode_page"),
        Button("Decode a Message", "/decode_page"),
        Button("View History", "/history_page"),
        Button("View Statistics", "/statistics_page"),
        Button("Settings", "/settings_page")

    ])

# Home route
@route
def home(state: State) -> Page:
    return index(state)
    
#encode -> page
"""
This is the page where the user will upload thier image, message and filename
to be encoded.

"""
@route
def encode_page(state: State) -> Page:
    return themed_page(state, [

        Header("Detective Panda - Encode"),

        Text("Welcome to the encoding page!"),

        Text("Hide a secret message inside a PNG image."),

        Header("Project Information"),

        Text("Enter your project name:"),

        TextBox("project_name"),

        Header("Upload Your Image"),

        Text("Please upload a PNG image only."),

        FileUpload("image_file", accept=".png"),

        Header("Your Secret Message"),

        TextArea("message"),

        Button("Encode Message", "process_encode"),

        Button("Back to Home", "index")

    ])


#process encode route
"""
process_encode route will connect all the functions above.
Its job is to take the information submitted on the encoding page,
process it, and update the website's state
"""
@route
def process_encode(state: State, project_name: str,
                   image_file: bytes, message: str) -> Page:

    # Check that the project name is not empty
    if project_name.strip() == "":
        return themed_page(state, [
            Header("Error"),
            Text("Please enter a project name."),
            Button("Try Again", "encode_page")
        ])

    # Check that the message is not empty
    if message.strip() == "":
        return themed_page(state, [
            Header("Error"),
            Text("Please enter a secret message."),
            Button("Try Again", "encode_page")
        ])

    # Open and validate the uploaded image
    image = upload_image(
        "uploaded.png",
        BytesIO(image_file)
    )

    # Check for image errors
    if isinstance(image, str):
        return themed_page(state, [
            Header("Image Error"),
            Text(image),
            Button("Try Again", "encode_page")
        ])

    # Convert the message into binary
    binary_message = encode_message(message)

    # Try to hide the message inside the image
    try:
        encoded_image = hide_message(image, binary_message)

    except ValueError as error:
        return themed_page(state, [
            Header("Encoding Error"),
            Text(str(error)),
            Button("Try Again", "encode_page")
        ])

    # Create a filename for the encoded image
    file_name = project_name + "_encoded.png"

    # Store the encoded image in the website state
    image_bytes = BytesIO()

    encoded_image.save(image_bytes, format="PNG")

    state.encoded_image = image_bytes.getvalue()
    # Create a new project
    new_project = Project(
        file_name=file_name,
        image_path=file_name,
        message=message,
        status="Message successfully encoded"
    )

    # Update the state
    state.projects.append(new_project)
    state.total_encoded += 1
    state.history.append(
        "Encoded message for project: " + project_name
    )

    # Return the confirmation page
    return themed_page(state, [

        Header("Message Successfully Encoded!"),

        Text("Your secret message has been hidden in your image."),

        Header("Project Information"),

        Text("Project Name: " + project_name),

        Text("File Name: " + file_name),

        Header("Preview Your Encoded Image"),

        # Display the encoded image
        Image(state.encoded_image, width=400),

        Text("Your encoded image is ready to download!"),

        # Allow the user to download the image
        Download(
            "Download Encoded Image",
            file_name,
            state.encoded_image,
            content_type="image/png"
        ),

        Button("Encode Another Message", "encode_page"),

        Button("Back to Home", "index")

    ])
    
    
    
    
#decode -> page
"""
This page is like the encode page but decode page only needs the user to upload the
PNG image containing the hidden message.

The user uploads their encoded image and then
clicks the Decode Message button to retrieve
their original messag
"""
@route
def decode_page(state: State) -> Page:

    return themed_page(state, [

        Header("Detective Panda - Decode"),

        Text("Welcome to the decoding page!"),

        Text("Retrieve a secret message hidden inside a PNG image."),

        Header("Upload Your Encoded Image"),

        Text("Please upload the PNG image containing your hidden message."),

        FileUpload("image_file", accept=".png"),

        Button("Decode Message", "process_decode"),

        Button("Back to Home", "index")

    ])


#process decoede route
"""
The process_decode route takes the uploaded PNG image and gets the hidden message

It uses the extract_message function to get the binary message and decode_message to
convert it back into text

It also updates the user's statistics and history.
"""

@route
def process_decode(state: State, image_file: bytes) -> Page:

    # Open the uploaded image
    try:
        image = PILImage.open(BytesIO(image_file))

        # Check that the image is a PNG
        if image.format != "PNG":
            return themed_page(state, [
                Header("Image Error"),
                Text("Error: Image must be a PNG file."),
                Button("Try Again", "decode_page"),
                Button("Back to Home", "home")
            ])

        image.load()

    except (UnidentifiedImageError, OSError):
        return themed_page(state, [
            Header("Image Error"),
            Text("Error: Unable to open the uploaded image."),
            Button("Try Again", "decode_page"),
            Button("Back to Home", "index")
        ])

    # Try to extract and decode the hidden message
    try:

        # Extract the binary message
        binary_message = extract_message(image)

        # Convert binary into readable text
        decoded_message = decode_message(binary_message)

    except ValueError as error:

        return themed_page(state, [
            Header("Decoding Error"),
            Text(str(error)),
            Button("Try Again", "decode_page"),
            Button("Back to Home", "index")
        ])

    # Save the decoded message
    state.decoded_message = decoded_message

    # Update the decoded message count
    state.total_decoded += 1

    # Add the action to the user's history
    state.history.append("Successfully decoded a message.")

    # Create a new project
    new_project = Project(
        file_name="Decoded Image",
        image_path="Uploaded Image",
        message=decoded_message,
        status="Successfully decoded"
    )

    # Add the project to the project list
    state.projects.append(new_project)

    # Return the decoded message
    return themed_page(state, [

    Header("Message Successfully Decoded!"),

    Text("Your hidden message has been retrieved."),

    Header("Your Secret Message:"),

    Text(state.decoded_message),

    Button("Decode Another Message", "decode_page"),

    Button("Back to Home", "index")

])

#History -> page
"""
The history page displays all the projects and
actions performed by the user. It displays what the user
did, the file name, what was encoded or retrived, and
is the process was succesful or failed. 
"""

@route
def history_page(state: State) -> Page:

    page_components = [

        Header("Detective Panda - History"),

        Text("Here you can view your previous projects "
             "and activities."),

        Header("Your Projects"),

    ]

    # Check if the user has any projects
    if len(state.projects) == 0:

        page_components.append(
            Text("You have not created any projects yet.")
        )

    else:

        # Display each project
        for project in state.projects:

            page_components.append(
                Header(project.file_name)
            )

            page_components.append(
                Text("Message: " + project.message)
            )

            page_components.append(
                Text("Status: " + project.status)
            )

    # Display the user's activity history
    page_components.append(Header("Activity History"))

    if len(state.history) == 0:

        page_components.append(
            Text("You have no previous activities.")
        )

    else:

        for activity in state.history:

            page_components.append(
                Text(activity)
            )

    page_components.append(
        Button("Back to Home", "index")
    )

    return themed_page(state, page_components)








#about page
"""
The about page explains the Detective Panda and provides information
about how the site works and about what steganography is.
"""

@route
def about_page(state: State) -> Page:

    return themed_page(state, [

        Header("About Detective Panda!"),

        Text("Welcome to Detective Panda, your personal "
             "steganography workspace!"),

        Header("What is Steganography?"),

        Text("Steganography is the process of hiding secret "
             "information inside another file, such as an image."),

        Header("How Does Detective Panda Work?"),

        Text("Detective Panda allows users to hide secret "
             "messages inside PNG images and retrieve them later."),

        Text("The website converts messages into binary code "
             "and hides that information inside the image pixels."),

        Header("Website Features"),

        Text("1. Encode secret messages into PNG images."),

        Text("2. Decode hidden messages from PNG images."),

        Text("3. View your previous projects and activities."),

        Text("4. Customize your website theme."),

        Header("Our Mission"),

        Text("Detective Panda makes steganography simple, "
             "accessible, and fun!"),

        Button("Back to Home", "index")

    ])


#settings route

"""
The settings page allows the user to customize
their Detective Panda experience. They can only
switch between light and dark mode. 
"""

@route
def settings_page(state: State) -> Page:

    return themed_page(state, [

        Header("Detective Panda - Settings"),

        Text("Customize your Detective Panda workspace."),

        Header("Website Theme"),

        Text("Current Theme: " + state.theme),

        Text("Choose your preferred website theme:"),

        SelectBox(
            "theme",
            [
                "light",
                "dark"
            ]
        ),

        Button("Save Settings", "save_settings"),

        Button("Back to Home", "index")

    ])
  
  
  
  
  
  
#save settings
"""
This page is where the settings get changed and saved
to be used thorught the rest of the site. 
"""
@route
def save_settings(state: State, theme: str) -> Page:

    state.theme = theme

    return themed_page(state, [

        Header("Settings Saved!"),

        Text("Your website theme has been changed to "
             + state.theme + "."),

        Button("Back to Settings", "settings_page"),

        Button("Back to Home", "index")

    ])


#route for statistics page

"""
The statistics page displays information about
the user's Detective Panda activity.

It shows the total number of messages encoded,
messages decoded, projects created, and activities.
"""

@route
def statistics_page(state: State) -> Page:

    return themed_page(state, [

        Header("Detective Panda - Statistics"),

        Text("Here you can view your Detective Panda statistics."),

        Header("Your Statistics"),

        Text("Total Messages Encoded: " +
             str(state.total_encoded)),

        Text("Total Messages Decoded: " +
             str(state.total_decoded)),

        Text("Total Projects Created: " +
             str(len(state.projects))),

        Text("Total Activities: " +
             str(len(state.history))),

        Header("Keep Investigating!"),

        Text("Continue encoding and decoding messages "
             "to increase your statistics."),

        Button("Back to Home", "index")

    ])

#start program
start_server(initial_state)  
