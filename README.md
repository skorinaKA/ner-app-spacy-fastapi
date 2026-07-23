ner-app-spacy-fastapi

#### Описание

Это полноценное веб-приложение NLP для распознавания именованных
объектов (NER) с использованием spaCy и fastapi. Это приложение
позволяет пользователям вводить текст или загружать текстовые файлы,
выбирать определенные типы объектов и интерактивно визуализировать
именованные объекты. Поддерживает несколько языков.

git clone <https://github.com/skorinaKA/ner-app-spacy-fastapi.git>

cd ner-app-spacy-fastapi

docker build -t ner-app .

docker run -p 8000:8000 ner-app

Открываем <http://localhost:8000/>
