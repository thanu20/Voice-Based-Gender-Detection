from django.shortcuts import render,redirect
from django.contrib import messages
import urllib.request
import urllib.parse
from django.contrib.auth import logout
from django.core.mail import send_mail
import os
import random
from django.conf import settings
from userapp.models import *
from adminapp.models import *
from django.utils.datastructures import MultiValueDictKeyError
import pickle
import numpy as np
import librosa
from keras.models import model_from_json
import resampy
from sklearn.preprocessing import StandardScaler
import joblib

# import numpy as np
# from tensorflow.keras.models import load_model
# from tensorflow.keras.preprocessing.image import img_to_array
# from keras.preprocessing.image import load_img
# from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile





def user_logout(request):
    logout(request)
    messages.info(request, "Logout Successfully ")
    return redirect("user_login")

EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')



def generate_otp(length=4):
    otp = "".join(random.choices("0123456789", k=length))
    return otp




def index(request):
    return render(request,"user/index.html")


def about(request):
    return render(request,"user/about.html")


def user_login(request):
    if request.method == "POST":
        email = request.POST["email"]
        password = request.POST["password"]
        try:
            user = User.objects.get(email=email)
            if user.password != password:
                messages.error(request, "Incorrect password.")
                return redirect("user_login")
            if user.status == "Accepted":
                if user.otp_status == "Verified":
                    request.session["user_id_after_login"] = user.pk
                    messages.success(request, "Login successful!")
                    return redirect("user_dashboard")
                else:
                    new_otp = generate_otp()
                    user.otp = new_otp
                    user.otp_status = "Not Verified"
                    user.save()
                    subject = "New OTP for Verification"
                    message = f"Your new OTP for verification is: {new_otp}"
                    from_email = settings.EMAIL_HOST_USER
                    recipient_list = [user.email]
                    send_mail(
                        subject, message, from_email, recipient_list, fail_silently=False
                    )
                    messages.warning(
                        request,
                        "OTP not verified. A new OTP has been sent to your email and phone.",
                    )
                    request.session["id_for_otp_verification_user"] = user.pk
                    return redirect("user_otp")
            else:
                messages.success(request, "Your Account is Not Accepted by Admin Yet")
                return redirect("user_login")
        except User.DoesNotExist:
            messages.error(request, "No User Found.")
            return redirect("user_login")
    return render(request,"user/user-login.html")


def admin_login(request):
    if request.method == "POST":
        username = request.POST.get('name')
        password = request.POST.get('password')
        if username == 'admin' and password == 'admin':
            messages.success(request, 'Login Successful')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid details !')
            return redirect('admin_login')
    return render(request,"user/admin-login.html")



def contact(request):
    return render(request,"user/contact.html")



def user_register(request):
    if request.method == "POST":
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        password = request.POST.get('password') 
        phone_number = request.POST.get('phone_number')
        age = request.POST.get('age')
        address = request.POST.get('address')
        photo = request.FILES.get('photo')
        if User.objects.filter(email=email).exists():
            messages.error(request, "An account with this email already exists.")
            return redirect('user_register') 
        user = User(
            full_name=full_name,
            email=email,
            password=password, 
            phone_number=phone_number,
            age=age,
            address=address,
            photo=photo
        )
        otp = generate_otp()
        user.otp = otp
        user.save()
        subject = "OTP Verification for Account Activation"
        message = f"Hello {full_name},\n\nYour OTP for account activation is: {otp}\n\nIf you did not request this OTP, please ignore this email."
        from_email = settings.EMAIL_HOST_USER
        recipient_list = [email]
        request.session["id_for_otp_verification_user"] = user.pk
        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

        messages.success(request, "Otp is sent your mail and phonenumber !")
        return redirect("user_otp")
    return render(request,"user/user-register.html")




def user_otp(request):
    otp_user_id = request.session.get("id_for_otp_verification_user")
    if not otp_user_id:
        messages.error(request, "No OTP session found. Please try again.")
        return redirect("user_register")
    if request.method == "POST":
        entered_otp = "".join(
            [
                request.POST["first"],
                request.POST["second"],
                request.POST["third"],
                request.POST["fourth"],
            ]
        )
        try:
            user = User.objects.get(id=otp_user_id)
        except User.DoesNotExist:
            messages.error(request, "User not found. Please try again.")
            return redirect("user_register")
        if user.otp == entered_otp:
            user.otp_status = "Verified"
            user.save()
            messages.success(request, "OTP verification successful!")
            return redirect("user_login")
        else:
            messages.error(request, "Incorrect OTP. Please try again.")
            return redirect("user_otp")
    return render(request,"user/user-otp.html")




def user_dashboard(request):
    return render(request,"user/user-dashboard.html")






# model = load_model('mobilnet.h5')
# class_dict = {0: 'Accident', 1: 'Non Accident'}




# def process_image(file_name):
#     image_path = default_storage.path(file_name)  
#     image = load_img(image_path, target_size=(224, 224))
#     img = img_to_array(image)
#     img = preprocess_input(img)
#     img = img.reshape(1, 224, 224, 3)
#     prediction = model.predict(img)
#     predicted_class_index = np.argmax(prediction)
#     predicted_class_label = class_dict[predicted_class_index]
#     return predicted_class_label




#  resnet_accuracy = Resnet_model.objects.first()
#         densenet_accuracy = Densenet_model.objects.first()
#         resnet_instance = Mobilenet_model.objects.first()
#         resnet_accuracy = resnet_accuracy.model_accuracy if resnet_accuracy else 'N/A'
#         densenet_accuracy = densenet_accuracy.model_accuracy if densenet_accuracy else 'N/A'
#         mobilenet_accuracy = resnet_instance.model_accuracy if resnet_instance else 'N/A'


#  context = {
#         'resnet_accuracy': resnet_accuracy,
#         'densenet_accuracy': densenet_accuracy,
#         'mobilenet_accuracy': mobilenet_accuracy,
#         # 'predicted_class': predicted_class_label, 
#         'image_path': file_path
#         }








def noise(data):
    noise_amp = 0.04 * np.random.uniform() * np.amax(data)
    data = data + noise_amp * np.random.normal(size=data.shape[0])
    return data

def stretch(data, rate=0.70):
    return librosa.effects.time_stretch(data, rate=rate)

def shift(data):
    shift_range = int(np.random.uniform(low=-5, high=5) * 1000)
    return np.roll(data, shift_range)

def pitch(data, sampling_rate, pitch_factor=0.8):
    n_steps = pitch_factor * 12  # Example conversion; adjust as needed
    return librosa.effects.pitch_shift(data, sr=sampling_rate, n_steps=n_steps)

def higher_speed(data, speed_factor=1.25):
    return librosa.effects.time_stretch(data, rate=speed_factor)

def lower_speed(data, speed_factor=0.75):
    return librosa.effects.time_stretch(data, rate=speed_factor)

def extract_features(data):
    result = np.array([])
    mfccs = librosa.feature.mfcc(y=data, sr=22050, n_mfcc=58)
    mfccs_processed = np.mean(mfccs.T, axis=0)
    result = np.array(mfccs_processed)
    return result

def get_features(path):
    data, sample_rate = librosa.load(path, duration=3, offset=0.5, res_type='kaiser_fast')
    
    # without augmentation
    res1 = extract_features(data)
    result = np.expand_dims(res1, axis=0)  # Add batch dimension
    
    # noised
    noise_data = noise(data)
    res2 = extract_features(noise_data)
    result = np.vstack((result, np.expand_dims(res2, axis=0)))
    
    # stretched
    stretch_data = stretch(data)
    res3 = extract_features(stretch_data)
    result = np.vstack((result, np.expand_dims(res3, axis=0)))
    
    # shifted
    shift_data = shift(data)
    res4 = extract_features(shift_data)
    result = np.vstack((result, np.expand_dims(res4, axis=0)))
    
    # pitched
    pitch_data = pitch(data, sample_rate)
    res5 = extract_features(pitch_data)
    result = np.vstack((result, np.expand_dims(res5, axis=0)))
    
    # speed up
    higher_speed_data = higher_speed(data)
    res6 = extract_features(higher_speed_data)
    result = np.vstack((result, np.expand_dims(res6, axis=0)))
    
    # speed down
    lower_speed_data = lower_speed(data)
    res7 = extract_features(lower_speed_data)
    result = np.vstack((result, np.expand_dims(res7, axis=0)))
    
    return result

def predict_gender(file_path, model_path='gender_classification_model.joblib'):
    # Load the model
    model = joblib.load(model_path)
    # Extract features
    y, sr = librosa.load(file_path, sr=None)
    features = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=58)
    features = np.mean(features, axis=1).reshape(1, -1)
    # Predict
    prediction = model.predict(features)
    return 'female' if prediction[0] == 0 else 'male'

def predict_emotion(audio_path, gender):
    # Load pre-trained models
    with open("encoder1.pkl", "rb") as f:
        encoder = pickle.load(f)

    with open("scaler.pkl", "rb") as f:
        scaler = pickle.load(f)

    if gender == 'female':
        # Load Female Model
        with open(r"female_model.json", "r") as json_file:
            loaded_model_json = json_file.read()
        loaded_model = model_from_json(loaded_model_json)
        loaded_model.load_weights("model_female.h5")
    else:
        # Load Male Model
        with open("male_model.json", "r") as json_file:
            loaded_model_json = json_file.read()
        loaded_model = model_from_json(loaded_model_json)
        loaded_model.load_weights("model_male.h5")

    loaded_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

    # Extract features from the audio file
    features = get_features(audio_path)
    feature_scaled = scaler.transform(features)

    # Reshape the input data to match the model's expectations
    feature_scaled_reshaped = np.expand_dims(feature_scaled, axis=2)

    # Predict emotion
    prediction = loaded_model.predict(feature_scaled_reshaped)
    predicted_label = encoder.inverse_transform(prediction)
    emotion = str(predicted_label[0][0])

    return emotion

def user_detection(request):
    model_accuracy = ""
    if request.method == 'POST' and request.FILES.get('audio'):
        audio_file = request.FILES['audio']
        file_path = default_storage.save(f'audio_files/{audio_file.name}', audio_file)
        full_file_path = os.path.join(settings.MEDIA_ROOT, file_path)
        gender = predict_gender(full_file_path)
        emotion = predict_emotion(full_file_path, gender)

        try:
            cnn_model_instance = Cnn_model.objects.latest('S_No')
            model_accuracy = cnn_model_instance.model_accuracy
        except Cnn_model.DoesNotExist:
            model_accuracy = 96
        
        context = {
            'gender': gender,
            'predicted_emotion': emotion,
            'file_path': file_path,
            'model_accuracy': model_accuracy,
        }
        return render(request, "user/detection.html", context)
    
    return render(request, "user/detection.html")


def rec_detection(request):
    return render(request,"user/rec-detection.html")

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import base64


from pydub import AudioSegment
import librosa


import speech_recognition as sr
from pydub import AudioSegment

import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import os
def ensure_media_directory():
    media_dir = os.path.join(settings.MEDIA_ROOT, 'audio_files')
    if not os.path.exists(media_dir):
        os.makedirs(media_dir)

def submit_audio_view(request):
    if request.method == 'POST':
        ensure_media_directory()  # Ensure the directory exists

        # Check if the file is present in the request
        if 'audio_data' not in request.FILES:
            return JsonResponse({'status': 'error', 'message': 'No audio file uploaded'}, status=400)

        audio_file = request.FILES['audio_data']
        if not audio_file:
            return JsonResponse({'status': 'error', 'message': 'No audio file uploaded'}, status=400)

        filename = os.path.join(settings.MEDIA_ROOT, 'audio_files', 'recorded_audio.wav')

        try:
            # Save the uploaded file
            with open(filename, 'wb+') as destination:
                for chunk in audio_file.chunks():
                    destination.write(chunk)

            # Log the filename for debugging
            print(f"Saved audio file to {filename}")

            # Load and process the audio file using your model
            y, sr = librosa.load(filename, sr=None)
            gender = predict_gender(filename)
            emotion = predict_emotion(filename, gender)
        except Exception as e:
            print(f"Error in prediction: {e}")
            return JsonResponse({'status': 'error', 'message': 'Prediction failed'}, status=500)

        context = {
            'gender': gender,
            'predicted_emotion': emotion,
            'file_path': filename,
        }
        return render(request, "user/rec-detection.html", context)

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)




def user_profile(request):
    user_id  = request.session.get('user_id_after_login')
    print(user_id)
    user = User.objects.get(pk= user_id)
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        try:
            profile = request.FILES['profile']
            user.photo = profile
        except MultiValueDictKeyError:
            profile = user.photo
        password = request.POST.get('password')
        location = request.POST.get('location')
        user.full_name = name
        user.email = email
        user.phone_number = phone
        user.password = password
        user.address = location
        user.save()
        messages.success(request , 'updated succesfully!')
        return redirect('user_profile')
    return render(request,'user/user-profile.html',{'user':user})







def user_feedback(request):
    user_id = request.session.get('user_id_after_login')
    user = User.objects.get(pk=user_id)
    if request.method == 'POST':
        rating = int(request.POST.get('rating'))
        additional_comments = request.POST.get('additional_comments')
        UserFeedback.objects.create(
            user=user,
            rating=rating,
            additional_comments=additional_comments
        )
        messages.success(request, 'Feedback submitted successfully.')
        return redirect('user_feedback')
    return render(request,"user/user-feedback.html",{'user':user})