# Customer Message Triage

A fine-tuned Llama 3.1 8B Instruct model that classifies customer messages for a fictional Malaysian online shop into a structured triage record.

The model predicts the message **category**, **urgency**, and whether **human support is needed**.

## Overview

This project explores supervised fine-tuning (SFT) with LoRA to make an instruction-following model more consistent at customer-message triage and structured JSON output.

### Example

**Input**
```text
My parcel never arrived and I was charged twice.
```

**Output**
```json
{
  "category": "delivery",
  "urgency": "medium",
  "needs_human": false
}
```

## Labels

| Field | Values |
|---|---|
| `category` | `delivery`, `refund_return`, `product_fault`, `payment_billing`, `account_access`, `general_enquiry` |
| `urgency` | `low`, `medium`, `high` |
| `needs_human` | `true`, `false` |

The intended output is a JSON object containing these three fields.

## Model

- **Fine-tuned model:** Llama 3.1 8B Instruct
- **Base model:** `unsloth/Llama-3.1-8B-Instruct-unsloth-bnb-4bit`
- **Fine-tuning method:** Supervised Fine-Tuning (SFT) with LoRA
- **Training framework:** Unsloth
- **Model adapter:** [Hugging Face](https://huggingface.co/sofyaa/Llama-3.1-8B-triage-SJECT)

The model is shared as an adapter, so the base model is also required when loading it for inference.

## Results & Evaluation

The fine-tuned model achieved **69%** on the project's evaluation set.

| Metric | Result |
|---|---:|
| Fine-tuned model evaluation score | 69% |
| Base model score | Not available |
| Evaluation set | 100 messages |

The evaluation included examples involving ambiguous messages, multiple issues, urgency, follow-up messages, and varied message styles.

> The base model was not evaluated using the same setup, so this result should not be interpreted as a measured improvement over the base model.

## Dataset

The training dataset contains **780 examples** prepared for six-category triage. Examples include English, Malay, mixed-language, and some multilingual messages, along with targeted examples for ambiguity, urgency, and multiple issues.

### Category distribution

| Category | Examples |
|---|---:|
| `refund_return` | 174 |
| `delivery` | 151 |
| `payment_billing` | 124 |
| `product_fault` | 119 |
| `account_access` | 112 |
| `general_enquiry` | 100 |
| **Total** | **780** |

### Urgency distribution

| Urgency | Examples |
|---|---:|
| `low` | 178 |
| `medium` | 440 |
| `high` | 162 |

### Human-review distribution

| `needs_human` | Examples |
|---|---:|
| `true` | 346 |
| `false` | 434 |

## Fine-Tuning Method

### Why LoRA?

LoRA was selected to adapt the model without updating all of its parameters. This reduces the training footprint compared with full fine-tuning and is practical for a structured classification task with a relatively small dataset.

### Training configuration

| Setting | Value |
|---|---|
| Method | SFT with LoRA |
| Framework | Unsloth |
| Epochs | 3 |
| Maximum sequence length | 1,024 |
| Learning rate | `0.0002` |
| LoRA rank (`r`) | 32 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` |
| Optimizer | AdamW 8-bit |
| Learning-rate scheduler | Linear |
| Batch size | 2 |
| Gradient accumulation | 4 |
| Effective batch size | 8 |
| Weight decay | 0.01 |
| Warmup steps | 10 |
| Evaluation interval | 50 steps |
| Save interval | 50 steps |
| Random seed | 3407 |
| Gradient checkpointing | Unsloth |
| Packing | Disabled |
| Assistant-completions-only training | Enabled |

## Training Monitoring

Training and evaluation loss, gradient norm, and learning-rate behaviour were monitored during training.

- Training loss decreased during the run.
- Evaluation loss decreased overall, with some fluctuations.
- Gradient norm fluctuated more during earlier training and generally became lower later.

These observations are useful for monitoring the run, but they do not alone establish generalization performance.

## Repository Structure

```text
customer-message-triage/
├── assets/       # Training and evaluation visualizations
├── config/       # Training configuration
├── data/         # Dataset files, prompts, and labeling documentation
├── results/      # Evaluation outputs and reports
├── serving/      # Serving and deployment-related files
├── tools/        # Dataset utilities and evaluation scripts
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Getting the Model

The fine-tuned adapter is hosted on Hugging Face:

**[sofyaa/Llama-3.1-8B-triage-SJECT](https://huggingface.co/sofyaa/Llama-3.1-8B-triage-SJECT)**

Refer to the Hugging Face model page and the project's `serving/` folder for loading and serving details.

## Limitations & Future Improvements

- The model may misclassify ambiguous messages or messages containing multiple issues.
- Urgency and human-review decisions can be subjective and depend on label consistency.
- Performance may vary across Malay, mixed-language, and multilingual messages.
- The model may occasionally produce invalid JSON or incorrect predictions.
- The evaluation score indicates that further improvements are needed.
- It should not be used as the sole decision-maker for customer-service escalation, payment disputes, account-security issues, or other sensitive cases.

Possible next steps include expanding and refining difficult examples, reviewing label consistency, conducting error analysis, and evaluating the base and fine-tuned models under the same benchmark.

## License

- **Code:** MIT License (see `LICENSE`).
- **Model:** Built on Llama 3.1 8B Instruct and subject to the Llama 3.1 Community License and its applicable terms.
- **Dataset:** Review the dataset sources and permissions documented in the repository before reuse.

## Acknowledgements

- [Unsloth](https://github.com/unslothai/unsloth) for the fine-tuning framework.
- Meta for the Llama model family.
- The training platform and project guidance.

## Author

[Amieras](https://github.com/Amieras)
