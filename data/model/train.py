import sklearn_crfsuite
from sklearn_crfsuite import metrics
import spacy

nlp = spacy.load("en_core_web_sm")

def load_data(filename):
    sentences = []
    labels = []

    with open(filename, "r", encoding="utf-8") as f:
        words = []
        tags = []

        for line in f:
            if line.strip() == "":
                sentences.append(words)
                labels.append(tags)
                words = []
                tags = []
            else:
                word, tag = line.strip().split()
                words.append(word)
                tags.append(tag)

    return sentences, labels


def word2features(doc, i):
    token = doc[i]

    return {
        "word": token.text,
        "lowercase": token.text.lower(),
        "is_capitalized": token.text[0].isupper(),
        "pos": token.pos_,
        "dep": token.dep_,
        "prev_word": doc[i-1].text if i > 0 else "START",
        "next_word": doc[i+1].text if i < len(doc)-1 else "END",
    }


# 🔹 Load Dataset
sentences, labels = load_data("data/annotated_dataset.txt")   # load from data/ directory

X = []
y = []

for sentence, tag_seq in zip(sentences, labels):
    doc = nlp(" ".join(sentence))
    X.append([word2features(doc, i) for i in range(len(doc))])
    y.append(tag_seq)

# 🔹 Train CRF Model
crf = sklearn_crfsuite.CRF(max_iterations=100)
crf.fit(X, y)

# 🔹 Predict on training data (for demo)
y_pred = crf.predict(X)

# 🔹 Evaluation
print(metrics.flat_classification_report(y, y_pred))