import google.generativeai as genai

genai.configure(api_key="AIzaSyCgat2Pnuojqf0PP2PylQNxB_GH-mG0w3Q")
for model in genai.list_models():
    print(model.name)