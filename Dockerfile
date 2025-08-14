FROM rasa/rasa:3.6.0-full

USER root
RUN pip install langdetect
USER 1001
