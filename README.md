### ner-app-spacy-fastapi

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


#### Пример работы приложения:

<img width="553" height="348" alt="image" src="https://github.com/user-attachments/assets/9ebfbef3-7141-49d3-b2a1-638b3bdac45c" />


<img width="554" height="419" alt="image" src="https://github.com/user-attachments/assets/cf5a02d7-6090-4d2f-bd47-e3b796e94fc3" />
