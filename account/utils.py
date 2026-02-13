import os
import random

USER_GENDER_CHOICES = [
        ('m', 'آقا'),
        ('f', 'خانم'),
        ('o', 'سایر'),
]

# Standardized country choices for backend-driven dropdowns
COUNTRY_CHOICES = [
    ("United States", "United States"), ("Canada", "Canada"), ("United Kingdom", "United Kingdom"),
    ("Germany", "Germany"), ("France", "France"), ("Spain", "Spain"), ("Italy", "Italy"),
    ("Netherlands", "Netherlands"), ("Belgium", "Belgium"), ("Switzerland", "Switzerland"),
    ("Austria", "Austria"), ("Sweden", "Sweden"), ("Norway", "Norway"), ("Denmark", "Denmark"),
    ("Finland", "Finland"), ("Ireland", "Ireland"), ("Portugal", "Portugal"), ("Greece", "Greece"),
    ("Poland", "Poland"), ("Czech Republic", "Czech Republic"), ("Hungary", "Hungary"),
    ("Romania", "Romania"), ("Bulgaria", "Bulgaria"), ("Croatia", "Croatia"), ("Serbia", "Serbia"),
    ("Turkey", "Turkey"), ("Russia", "Russia"), ("Ukraine", "Ukraine"), ("Belarus", "Belarus"),
    ("China", "China"), ("Japan", "Japan"), ("South Korea", "South Korea"), ("India", "India"),
    ("Pakistan", "Pakistan"), ("Bangladesh", "Bangladesh"), ("Sri Lanka", "Sri Lanka"), ("Nepal", "Nepal"),
    ("Indonesia", "Indonesia"), ("Malaysia", "Malaysia"), ("Singapore", "Singapore"), ("Philippines", "Philippines"),
    ("Thailand", "Thailand"), ("Vietnam", "Vietnam"), ("Australia", "Australia"), ("New Zealand", "New Zealand"),
    ("United Arab Emirates", "United Arab Emirates"), ("Saudi Arabia", "Saudi Arabia"), ("Qatar", "Qatar"), ("Kuwait", "Kuwait"),
    ("Bahrain", "Bahrain"), ("Oman", "Oman"), ("Iran", "Iran"), ("Iraq", "Iraq"), ("Israel", "Israel"), ("Jordan", "Jordan"), ("Lebanon", "Lebanon"),
    ("Egypt", "Egypt"), ("Morocco", "Morocco"), ("Algeria", "Algeria"), ("Tunisia", "Tunisia"), ("South Africa", "South Africa"), ("Nigeria", "Nigeria"),
    ("Kenya", "Kenya"), ("Ghana", "Ghana"), ("Ethiopia", "Ethiopia"),
    ("Argentina", "Argentina"), ("Brazil", "Brazil"), ("Chile", "Chile"), ("Colombia", "Colombia"), ("Peru", "Peru"), ("Mexico", "Mexico"),
    ("Uruguay", "Uruguay"), ("Paraguay", "Paraguay"), ("Bolivia", "Bolivia"), ("Venezuela", "Venezuela"), ("Panama", "Panama"), ("Costa Rica", "Costa Rica"),
]

def get_filename_ext(filepath):
    base_name = os.path.basename(filepath)
    name, ext = os.path.splitext(base_name)
    return name, ext

def upload_image_path(instance, filename):
    name, ext = get_filename_ext(filename)
    final_name = f"{instance.user}{ext}"
    return f"users/avatars/image/{final_name}"

def upload_cover_path(instance, filename):
    name, ext = get_filename_ext(filename)
    final_name = f"{instance.user}{ext}"
    return f"users/avatars/cover/{final_name}"


def generate_new_verification_code():
      return str(random.randint(10000, 99999))