import spacy
nlp = spacy.load("en_core_web_sm")

def word2features(doc, i):
    token = doc[i]
    
    features = {
        "word": token.text,
        "lowercase": token.text.lower(),
        "is_capitalized": token.text[0].isupper(),
        "pos": token.pos_,
        "dependency": token.dep_,
    }
    
    if i > 0:
        features["prev_word"] = doc[i-1].text
    else:
        features["prev_word"] = "START"
        
    if i < len(doc)-1:
        features["next_word"] = doc[i+1].text
    else:
        features["next_word"] = "END"
        
    return features