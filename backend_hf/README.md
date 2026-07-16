---
title: BreastPath AI API
emoji: 🎗️
colorFrom: indigo
colorTo: pink
sdk: docker
app_port: 7860
pinned: false
---

# BreastPath AI Decision-Support API

This space hosts the VGG19 deep learning model backend for classifying breast cancer histopathological whole-slide image patches and calculating Grad-CAM overlays.

## API Endpoints

- **GET `/health`**: Returns API status.
- **POST `/predict`**: Accepts an image file, resizes it to 512x512, runs VGG19 prediction, and calculates the Grad-CAM activation heatmap overlay (returned as a base64 transparent PNG).

## Deployment Instructions

1. Put your `VGG19_best.h5` model file in this directory.
2. Push all the contents of this folder to your Hugging Face Space.
3. The Space will automatically build the Docker image and start the FastAPI service.
