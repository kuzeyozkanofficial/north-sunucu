FROM python:3.12-slim
# PyTorch yok: North sunucuda numpy ile çalışır (512 MB bellekli ücretsiz sunuculara sığar)
RUN pip install --no-cache-dir "numpy<3" "tokenizers<1"
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PYTHONUNBUFFERED=1 NORTH_SPACE=1 NORTH_DATA=/home/user/north-data PORT=7860
WORKDIR /home/user/app
COPY --chown=user bootstrap.py .
EXPOSE 7860
CMD ["python", "bootstrap.py"]
