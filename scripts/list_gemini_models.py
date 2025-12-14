import google.generativeai as genai
import os

genai.configure(api_key="AIzaSyB2W_qX_P_F4tJVyvjoUgEg79COso3Si2M")

print("📌 Fetching available Gemini models...\n")

models = genai.list_models()

for model in models:
    print("✅ Model Name:", model.name)
    print("   Supported Methods:", model.supported_generation_methods)
    print("-" * 60)
