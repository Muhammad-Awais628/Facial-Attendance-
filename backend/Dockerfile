FROM python:3.13-slim
RUN apt-get update && apt-get install -y libgl1 libglib2.0-0
WORKDIR /app
COPY requirements.txt .
RUN python -c "import re;b=open('requirements.txt','rb').read();t=b.decode('utf-16' if b[:2]==b'\xff\xfe' else 'utf-8-sig');open('r.txt','w').write('\n'.join(l for l in t.splitlines() if not re.match(r'\s*(dlib|face[_-]recognition)',l,re.I)))"
RUN pip install -r r.txt
RUN pip install dlib-bin==20.0.1 face_recognition_models==0.3.0 cryptography "setuptools<81" click
RUN pip install --no-deps face_recognition==1.4.4
COPY . .
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}