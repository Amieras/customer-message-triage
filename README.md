---
base_model: unsloth/Llama-3.1-8B-Instruct-unsloth-bnb-4bit
license: llama3.1
language:
  - en
  - es
  - fr 
  - hi
  - ms
  - ta
  - zh
pipeline_tag: text-generation
library_name: peft
tags:
  - unsloth
  - transformers
  - llama
  - text-generation
  - customer-triage
---

# Llama-3.1-8B-Triage-SJECT

This is my fine-tuned model for customer-message triage. I trained it to classify customer messages for an online shop in Malaysia using LoRA with Unsloth.

The model identifies the type of customer issue, assigns an urgency level, and determines whether the message should be handled by a human agent.

## What it does

I developed this model to help organize customer-service messages and make it easier to identify which issues require attention.

The model returns a JSON object with three fields:

- **category** – the type of customer issue
- **urgency** – the priority level of the message
- **needs_human** – whether human assistance is required

The model supports six categories:

| Category | Description |
|---|---|
| `delivery` | Delivery delays, tracking, missing parcels and courier-related issues |
| `refund_return` | Refund requests, returns, exchanges and cancellations |
| `product_fault` | Damaged, defective or malfunctioning products |
| `payment_billing` | Payment failures, billing problems and transaction issues |
| `account_access` | Login, account recovery and account access problems |
| `general_enquiry` | General questions and enquiries |

The urgency levels are `low`, `medium`, and `high`. The `needs_human` field returns either `true` or `false`.

Example output:

```json
{
  "category": "delivery",
  "urgency": "high",
  "needs_human": true
}
```

## How to use it

I used a system prompt to instruct the model to perform customer-message triage and return only the required JSON output.

### System prompt

```text
You triage customer messages for an online shop in Malaysia.
Read the message and reply with ONLY a JSON object with
exactly these keys: category, urgency, needs_human.

category is one of:
delivery, refund_return, product_fault, payment_billing,
account_access, general_enquiry.

urgency is one of:
low, medium, high.

needs_human is true or false.
```

### Example Python code

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_name = "YOUR_HUGGINGFACE_MODEL_REPO"

tokenizer = AutoTokenizer.from_pretrained(model_name)

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16,
    device_map="auto"
)

system_prompt = """
You triage customer messages for an online shop in Malaysia.
Read the message and reply with ONLY a JSON object with
exactly these keys: category, urgency, needs_human.

category is one of:
delivery, refund_return, product_fault, payment_billing,
account_access, general_enquiry.

urgency is one of:
low, medium, high.

needs_human is true or false.
"""

customer_message = (
    "My parcel has been delayed for two weeks "
    "and I need it urgently."
)

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": customer_message}
]

input_text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

inputs = tokenizer(
    input_text,
    return_tensors="pt"
).to(model.device)

outputs = model.generate(
    **inputs,
    max_new_tokens=100,
    temperature=0.0,
    do_sample=False
)

generated_tokens = outputs[0][
    inputs["input_ids"].shape[1]:
]

response = tokenizer.decode(
    generated_tokens,
    skip_special_tokens=True
)

print(response)
```

Replace `YOUR_HUGGINGFACE_MODEL_REPO` with the name of my actual Hugging Face repository.

## Training data

I used a dataset containing **780 customer-message examples** for training.

The dataset consists of customer-service scenarios covering the six classification categories. I included different types of messages, such as routine enquiries, difficult cases, ambiguous messages, urgency-related situations and cases that may require human assistance.

The training data is formatted as JSONL, with system, user and assistant messages.

### Category distribution

| Category | Number of examples |
|---|---:|
| Refund / Return | 174 |
| Delivery | 151 |
| Payment / Billing | 124 |
| Product Fault | 119 |
| Account Access | 112 |
| General Enquiry | 100 |
| **Total** | **780** |

### Urgency distribution

| Urgency | Number of examples |
|---|---:|
| Medium | 440 |
| Low | 178 |
| High | 162 |
| **Total** | **780** |

### Human escalation distribution

| Needs human | Number of examples |
|---|---:|
| False | 434 |
| True | 346 |
| **Total** | **780** |

### Languages

The dataset includes messages written in English and Malay, as well as mixed-language and multilingual examples. The examples were designed to represent different customer communication styles, including informal messages and code-switching.

## Training

I fine-tuned the model using **LoRA (Low-Rank Adaptation)** with Unsloth.

I chose LoRA because it allows me to fine-tune a pretrained language model without updating all of its original parameters. Instead, LoRA trains additional adapter parameters on selected model layers, making the training process more memory-efficient.

The purpose of the training was to improve the model's ability to understand customer messages and consistently classify the category, urgency and human-escalation requirement.

### Training configuration

| Parameter | Setting |
|---|---|
| Fine-tuning method | LoRA |
| Epochs | 3 |
| Context length | 1024 |
| Learning rate | 0.0002 |
| LoRA rank | 32 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | all linear |
| Optimizer | AdamW 8-bit |
| Learning rate scheduler | Linear |
| Batch size | 2 |
| Gradient accumulation | 4 |
| Effective batch size | 8 |
| Weight decay | 0.01 |
| Warmup steps | 10 |
| Save steps | 50 |
| Evaluation steps | 50 |
| Early stopping patience | 0 |
| Seed | 3407 |
| Gradient checkpointing | Unsloth |
| Offload layers | Off |
| Packing | Disabled |
| Assistant completions only | Enabled |

### Training graphs

During training, I monitored the following graphs:

- Training Loss
- Gradient Norm
- Learning Rate
- Evaluation Loss

The training loss decreased during the training process, showing that the model was learning from the training examples.

The gradient norm fluctuated more during the early training steps and became generally lower later in training.

The learning rate followed a linear schedule after the warmup steps.

The evaluation loss decreased overall, although some fluctuations occurred between evaluation points.

I included the training graphs in my project documentation to show the training process and how the model behaved during fine-tuning.

## Evaluation

I evaluated the fine-tuned model using the test questions from `triage_test_100_questions.xlsx`.

The evaluation dataset contains **100 customer messages** designed to test the model on different customer-service scenarios.

The evaluation includes challenging situations such as ambiguous messages, multiple issues in one message, urgent cases, follow-up messages and different communication styles.

### Evaluation results

My fine-tuned model achieved a reported score of **69%**.

| Model | Score |
|---|---:|
| Base model | Not available in this report |
| Fine-tuned model | **69%** |

For a fair comparison, the base model and fine-tuned model should be evaluated using the same test examples, system prompt and generation settings.

The evaluation results show that the fine-tuned model learned to perform the customer-message triage task, although further improvement is needed to increase its accuracy, particularly on difficult cases.

## Limitations and risks

There are still some limitations to this model.

- The model may misclassify messages, especially when a customer describes multiple issues in one message.
- Urgency can be subjective, so the model may assign the wrong priority level.
- The model may incorrectly determine whether human assistance is required.
- Performance may vary across languages, mixed-language messages, slang and spelling mistakes.
- The training dataset is relatively small compared with real-world customer-service data.
- Synthetic or curated examples may not fully represent real customer behaviour.
- The model may occasionally generate invalid JSON or unexpected labels, so its output should be validated before use.
- High-risk, complicated or safety-related cases should be reviewed by a human agent.

This model is intended to assist with customer-message triage and should not be used as a replacement for human customer support.

## Licence

This model is fine-tuned from Llama 3.1. Its use and distribution must comply with the applicable Llama 3.1 license requirements.

My project code and other project materials may have separate licensing terms.

## Code and project repository

GitHub repository: [https://github.com/Amieras/customer-message-triage](https://github.com/Amieras/customer-message-triage)

## Model information

- **Developed by:** sofiyaa
- **Base model:** `unsloth/Llama-3.1-8B-Instruct-unsloth-bnb-4bit`
- **Fine-tuning method:** LoRA
- **Training framework:** Unsloth
- **Reported evaluation score:** 69%

This model was fine-tuned using Unsloth and Hugging Face's TRL library.

[Unsloth GitHub](https://github.com/unslothai/unsloth)
