import spacy

nlp = spacy.load("en_core_web_sm")

text = "Elon Musk met Bill Gates."
doc = nlp(text)

for ent in doc.ents:
    if ent.label_ == "PERSON":
        print(ent.text)