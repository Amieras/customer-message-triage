# Serving instructions

Base model: `unsloth/Llama-3.1-8B-Instruct-unsloth-bnb-4bit`.
The actual Hugging Face fine-tuned repo/export path was not included in the provided files, so this Modelfile is a template. Update the `FROM`/adapter path for your published model and confirm the export is compatible with Ollama before use.

Example:
```bash
ollama create customer-message-triage -f Modelfile
ollama run customer-message-triage
```
Test output for valid JSON and allowed labels.
