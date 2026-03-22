FROM python:3.10

WORKDIR /usr/src/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

RUN mkdir -p /root/.local/share/LXMFBot

CMD [ "python", "./app.py" ]