import json
import os
import re
from collections import Counter

def calculate_char_f1(pred, gold):
    """
    计算预测文本与标准答案之间的字符级 F1-Score。
    忽略空白和常见标点，并保留重复字符的频次。
    """
    if not pred or not gold:
        return 0.0
    pred_chars = re.sub(r"[\s，。；：、,.!?！？;:（）()【】]", "", pred)
    gold_chars = re.sub(r"[\s，。；：、,.!?！？;:（）()【】]", "", gold)
    if not pred_chars or not gold_chars:
        return 0.0
    pred_counter = Counter(pred_chars)
    gold_counter = Counter(gold_chars)
    overlap = sum((pred_counter & gold_counter).values())
    if not overlap:
        return 0.0
    precision = overlap / len(pred_chars)
    recall = overlap / len(gold_chars)
    f1 = 2 * precision * recall / (precision + recall)
    return f1

def build_cot_prompt(prompt_config):
    system_prompt = prompt_config["system_prompt"]
    for example in prompt_config["few_shot_examples"]:
        system_prompt += (
            f"\n\n【示例病例】\n输入：{example['patient_case']}\n"
            f"输出：{json.dumps(example['expected_output'], ensure_ascii=False)}"
        )
    return system_prompt

def evaluate_scheme(cases, prompt_scheme, predictions):
    scheme_name = "Direct (Zero-shot)" if prompt_scheme == "direct" else "Multi-stage CoT"
    results = []
    syndrome_correct = 0
    total_info_f1 = 0.0
    total_patho_f1 = 0.0

    print(f"\n------ Prompt 方案：{scheme_name} ------")
    for idx, case in enumerate(cases):
        print(f"[{idx+1}/{len(cases)}] 正在评分病案 {case['case_id']}...")
        pred = predictions.get(case["case_id"])

        if not pred:
            print(f"-> 本地预测文件中缺少病案 {case['case_id']}，跳过。")
            continue

        pred_syndrome = pred.get("syndrome", "").strip()
        gold_syndrome = case["golden_syndrome"].strip()
        is_correct = pred_syndrome == gold_syndrome
        info_f1 = calculate_char_f1(pred.get("extracted_info", ""), case["golden_info"])
        patho_f1 = calculate_char_f1(pred.get("pathogenesis", ""), case["golden_pathogenesis"])

        syndrome_correct += int(is_correct)
        total_info_f1 += info_f1
        total_patho_f1 += patho_f1

        results.append({
            "case_id": case["case_id"],
            "patient_text": case["patient_text"],
            "gold_syndrome": gold_syndrome,
            "pred_syndrome": pred_syndrome,
            "syndrome_match": is_correct,
            "info_f1": None if prompt_scheme == "direct" else round(info_f1, 4),
            "patho_f1": None if prompt_scheme == "direct" else round(patho_f1, 4),
            "pred_details": pred
        })
        print(
            f"   标准证候: {gold_syndrome} | 预测证候: {pred_syndrome} | "
            f"一致性: {is_correct}"
        )

    evaluated = len(results)
    summary = {
        "prompt_scheme": scheme_name,
        "evaluated_samples": evaluated,
        "syndrome_accuracy": round(syndrome_correct / evaluated, 4) if evaluated else 0.0,
        "average_info_extraction_f1": (
            None if prompt_scheme == "direct"
            else round(total_info_f1 / evaluated, 4) if evaluated else 0.0
        ),
        "average_pathogenesis_f1": (
            None if prompt_scheme == "direct"
            else round(total_patho_f1 / evaluated, 4) if evaluated else 0.0
        ),
    }
    return {"summary": summary, "detail_results": results}

def main():
    print("====== 中医辨证推理大模型自动评测工具 ======")
    
    # 1. 加载文件
    cases_path = "sample_cases.json"
    prompts_path = "tcm_prompts.json"
    predictions_path = "local_model_predictions.json"
    
    required_paths = [cases_path, prompts_path, predictions_path]
    if not all(os.path.exists(path) for path in required_paths):
        print("错误: 缺少 sample_cases.json、tcm_prompts.json 或 local_model_predictions.json。")
        return

    with open(cases_path, "r", encoding="utf-8") as f:
        cases = json.load(f)
    with open(prompts_path, "r", encoding="utf-8") as f:
        prompt_config = json.load(f)
    with open(predictions_path, "r", encoding="utf-8") as f:
        prediction_data = json.load(f)

    # 读取提示词以验证配置完整性；模型预测已保存至本地文件。
    build_cot_prompt(prompt_config)
    model_metadata = prediction_data["metadata"]
    predictions = prediction_data["predictions"]
    print(f"[提示] 正在评分由 {model_metadata['model_name']} 生成的本地预测。")

    # 2. 分别评分 Direct 与 CoT 两种 Prompt
    experiments = [
        evaluate_scheme(cases, "direct", predictions["direct"]),
        evaluate_scheme(cases, "cot", predictions["cot"]),
    ]

    # 3. 保存结果
    output_data = {
        "run_metadata": {
            "mode": "local_session_model",
            "model_name": model_metadata["model_name"],
            "generation_mode": model_metadata["generation_mode"],
            "generated_date": model_metadata["generated_date"],
            "sample_count": len(cases),
            "note": "模型预测与标准答案分离保存，评分脚本独立计算各项指标。",
        },
        "experiments": experiments,
    }
    
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print("\n====== 评测汇总结果 ======")
    for experiment in experiments:
        summary = experiment["summary"]
        info_f1 = summary["average_info_extraction_f1"]
        patho_f1 = summary["average_pathogenesis_f1"]
        info_text = "N/A" if info_f1 is None else f"{info_f1:.4f}"
        patho_text = "N/A" if patho_f1 is None else f"{patho_f1:.4f}"
        print(
            f"{summary['prompt_scheme']}: Accuracy={summary['syndrome_accuracy']*100:.2f}%, "
            f"信息F1={info_text}, 病机F1={patho_text}"
        )
    print("==========================")
    print("详细评测结果已写入当前目录下的 eval_results.json 文件中。")

if __name__ == '__main__':
    main()
