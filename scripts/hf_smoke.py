from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

model_name = "google/flan-t5-small"
print("Loading tokenizer and model:", model_name)

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
print("Model loaded")

prompt = "Summarize: Alice earned 120000, Bob 95000, Carol 80000."
inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
outputs = model.generate(**inputs, max_new_tokens=50)
print("Output:")
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
