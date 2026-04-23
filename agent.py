from groq import Groq

client = Groq(api_key="")

def analyze_symptoms(symptoms):

    prompt = f"""
    A patient reports the following symptoms:

    {symptoms}

    Choose the most suitable medical department from:
    General, Cardiology, ENT, Orthopedics, Pediatrics,
    Dermatology, Gynecology, Neurology, Ophthalmology,
    Psychiatry, Dentistry.

    Return only the department name.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    department = response.choices[0].message.content.strip()

    return department