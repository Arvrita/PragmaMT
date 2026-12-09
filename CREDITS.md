# Credits

PragmaMT is Qwen3.5-4B with extra training. Thank you to everyone who made and shared these.

## The model

| What | By | License |
|---|---|---|
| [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B), the base model | Alibaba Qwen | Apache-2.0 |

## Training data

| What | By | License | Used for |
|---|---|---|---|
| [Tatoeba](https://tatoeba.org), via [OPUS](https://opus.nlpl.eu) | Tatoeba contributors | CC-BY 2.0 FR | Everyday sentences in many languages |
| [PHINC](https://doi.org/10.5281/zenodo.3605597) | Srivastava and Singh | CC-BY-4.0 | Hinglish |
| [MASSIVE 1.1](https://github.com/alexa/massive) | Amazon | CC-BY-4.0 | Short everyday requests |
| [BPCC](https://github.com/AI4Bharat/IndicTrans2): Daily, Wiki, MASSIVE | AI4Bharat | CC-BY-4.0 | Telugu |
| BPCC, mined part | AI4Bharat | CC0 | Telugu |
| [Dakshina](https://github.com/google-research-datasets/dakshina) v1.0, Telugu spelling list | Google Research | CC BY-SA 4.0 | Respelling Telugu in English letters |
| [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus), dev split | Open Language Data Initiative | CC BY-SA 4.0 | Sentences for the model to practise on |

We changed some of this data: we filtered it, and respelled some Telugu and Russian in English letters.

## Tests and tools

| What | By | License |
|---|---|---|
| [IN22](https://huggingface.co/datasets/ai4bharat/IN22-Conv) | AI4Bharat | CC-BY-4.0 |
| [WMT24++](https://huggingface.co/datasets/google/wmt24pp) | Google | Apache-2.0 |
| [COMET-22](https://huggingface.co/Unbabel/wmt22-comet-da) | Unbabel | Apache-2.0 |
| [IndicXlit](https://github.com/AI4Bharat/IndicXlit) | AI4Bharat | MIT |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | ggml-org | MIT |

## Papers

- Gala et al., 2023, *IndicTrans2*, TMLR (BPCC, IN22)
- Srivastava and Singh, 2020, *PHINC: A Parallel Hinglish Social Media Code-Mixed Corpus for Machine Translation*, W-NUT
- FitzGerald et al., 2023, *MASSIVE*, ACL
- Roark et al., 2020, *Processing South Asian Languages Written in the Latin Script: the Dakshina Dataset*, LREC
- NLLB Team, 2022, *No Language Left Behind*, arXiv:2207.04672 (FLORES)
- Madhani et al., 2023, *Aksharantar*, Findings of EMNLP (IndicXlit)
- Rei et al., 2022, *COMET-22*, WMT
