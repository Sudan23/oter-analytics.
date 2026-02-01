
def get_ethnicity(name_np):
    """
    Infers ethnicity/caste group based on Nepali surname.
    This is a heuristic-based approach and may not be 100% accurate.
    Groups: Khas Arya, Janajati, Tharu, Madhesi, Dalit, Muslim, Other
    """
    # Extract surname (last word)
    parts = name_np.strip().split()
    if not parts:
        return "Unknown"
    surname = parts[-1]

    # Simplified Mapping Dictionary
    # In a real system, this would be a much larger database or ML model
    
    # 1. Khas Arya (Bahun/Chhetri/Thakuri/Sanyasi)
    khas_arya = {
        'पौडेल', 'अधिकारी', 'केसी', 'खत्री', 'कार्की', 'भण्डारी', 'बस्नेत', 'थापा', 'राना', 'खड्का', 
        'श्रेष्ठ', 'गिरी', 'पुरी', 'भारती', 'गिरी', 'देवकोटा', 'भट्टराई', 'घिमिरे', 'पराजुली', 
        'दाहाल', 'आचार्य', 'न्यौपाने', 'कोइराला', 'रिमाल', 'पन्त', 'पाण्डे', 'जोशी', 'पोखरेल', 
        'ढकाल', 'तिवारी', 'सुवेदी', 'गौतम', 'घले', 'मल्ल', 'शाह', 'शाही', 'हमाल', 'चन्द', 
        'ठकुरी', 'सिंह', 'कुँवर', 'बुढाथोकी', 'बोहरा', 'विष्ट', 'भट्ट', 'खनाल', 'गर्तौला', 
        'काफ्ले', 'सापकोटा', 'Mainali', 'Kharel', 'Lamsal', 'Regmi', 'Bista', 'Basnet', 'Karki', 
        'Adhikari', 'Paudel', 'Thapa', 'Khatri', 'Bhandari', 'Shrestha', 'Giri'
    }

    # 2. Janajati (Magar, Gurung, Rai, Limbu, Tamang, Newar*, Sherpa)
    # *Note: Newar is an ethnicity but has its own caste structure. Grouping broadly here.
    janajati = {
        'मगर', 'गुरुङ', 'राई', 'लिम्बु', 'तामाङ', 'शेर्पा', 'लामा', 'घले', 'पुन', 'बम्जन', 'योञ्जन', 
        'थकाली', 'भोटे', 'हिराचन', 'ज गौचन', 'तुलाचन', 'बज्राचार्य', 'शाक्य', 'महर्जन', 'dangol', 
        'अवाले', 'Byanjankar', 'Shakya', 'Bajracharya', 'Maharjan', 'Pradhan', 'Shrestha', 'Malla', 
        'Joshi', 'Rajbhandari', 'Karmacharya', 'Amatya', 'Kayastha', 'Ranjitkar', 'Manandhar', 
        'Sayami', 'Nakarmi', 'Tamrakar', 'Khadgi', 'Dhaubhadel', 'Prajiapati'
    }
    # Note: Shrestha/Malla/Joshi can be both Khas/Newar. We'll default to Khas Arya or check context if possible.
    # For simplicity in this heuristic, we might have collisions. 
    # Let's refine: Shrestha is predominantly Newar in Kathmandu, but generally Khas/Newar nationwide. 
    # Let's keep Shrestha in Janajati (Newar) for now or define a "Newar" category.
    
    newar = {
        'श्रेष्ठ', 'महर्जन', 'शाक्य', 'बज्राचार्य', 'प्रधान', 'मल्ल', 'जोशी', 'राजभण्डारी', 'कर्माचार्य', 
        'अमात्य', 'कायस्थ', 'रन्जितकार', 'मानन्धर', 'सायमी', 'नकर्मी', 'ताम्राकार', 'खड्गी', 'धौभडेल', 'प्रजापति'
    }

    # 3. Tharu
    tharu = {
        'चौधरी', 'थारु', 'रानाथारु', 'डगौरा', 'महतो', 'विश्वास', 'कुश्मी', 'हजारा', 'Kathariya', 'Rana'
    }

    # 4. Madhesi (Non-Tharu, Non-Muslim)
    madhesi = {
        'यादव', 'साह', 'महतो', 'झा', 'मिश्र', 'पाठक', 'त्रिपाठी', 'गुप्ता', 'मण्डल', 'कर्ण', 'ठाकुर', 'पासवान', 
        'राय', 'राजपूत', 'कुर्मी', 'कोइरी', 'तेली', 'सुडी', 'कलवार', 'नुनिया', 'कानु', 'हलोई', 'रौनियार'
    }

    # 5. Dalit (Hill & Tarai)
    dalit = {
        'कामी', 'दमाई', 'सार्की', 'गन्धर्व', 'परियार', 'विश्वकर्मा', 'सुनार', 'ओड', 'चमार', 'मुसहर', 'दुसाद', 
        'धोबी', 'तत्मे', 'खत्वे', 'बाँतर', 'चिमार', 'डोम', 'पासी'
    }

    # 6. Muslim
    muslim = {
        'आलम', 'खान', 'अन्सारी', 'मियाँ', 'सिद्दिकी', 'शेख', 'मन्सुर', 'प्रवेज', 'राइन', 'हवारी', 'धुनिया', 'गद्धी'
    }

    # Check
    if surname in khas_arya:
        return "Khas Arya"
    elif surname in newar:
        return "Newar" # Often grouped with Janajati in some contexts, but distinct here
    elif surname in janajati:
        return "Janajati"
    elif surname in tharu:
        return "Tharu"
    elif surname in madhesi:
        return "Madhesi"
    elif surname in dalit:
        return "Dalit"
    elif surname in muslim:
        return "Muslim"
    
    # Catch-all for common ones not in list or specific regional names
    if 'प्रसाद' in parts or 'कुमार' in parts: 
         # often middle names, but if surname is prasad/kumar, generic
         return "Other/Madhesi"
         
    return "Other"
