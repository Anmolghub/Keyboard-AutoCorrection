from flask import Flask, render_template, request
import pandas as pd
import textdistance
import re
from collections import Counter

app = Flask(__name__)

words = []
with open('autocorrect book.txt','r',encoding='utf-8') as f:
    data = f.read().lower()
    word = re.findall('\w+', data)
    words += word

V = set(words)
words_freq = Counter(words)
Total = sum(words_freq.values())
prob = {}

for k in words_freq.keys():
    prob[k] = words_freq[k] / Total


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/suggest', methods=['POST'])
def suggest():
    keyword = request.form['keyword'].lower()
    if keyword:
        similarities = [1 - textdistance.Jaccard(qval=2).distance(v, keyword) for v in words_freq.keys()]
        df = pd.DataFrame.from_dict(prob, orient='index').reset_index()
        df.columns = ['Word', 'Prob']
        df['Similarity'] = similarities
        suggestions = df.sort_values(['Similarity', 'Prob'], ascending=False)[['Word', 'Similarity']]
        suggestions_list = suggestions.to_dict('records')  # Convert DataFrame to list of dictionaries
        return render_template('index.html', suggestions=suggestions_list)



if __name__ == '__main__':
    app.run(debug=True)