"""RT-DETR COCO 평가와 YOLO 스타일 검증 그래프 저장."""

import json
from collections.abc import Mapping
from pathlib import Path

import numpy as np
import torch
from matplotlib.figure import Figure
from torch.utils.data import DataLoader
from externals.rtdetrv4.engine.data import CocoEvaluator, get_coco_api_from_dataset
from torchvision.ops import box_iou


class Validator:
    """단일 프로세스 검증. 모델·로더는 호출자, 평가 상태·파일은 이 객체가 관리한다."""

    def __init__(
        self,
        dataloader: DataLoader,
        postprocessor: torch.nn.Module,
        names: Mapping[int, str],
        save_dir: str | Path,
        device: str | torch.device = "cpu",
        plots: bool = True,
        save_json: bool = False,
        conf_threshold: float = 0.25,
        match_iou_threshold: float = 0.5,
        image_size: tuple[int, int] = (544, 544),
    ) -> None:
        """conf/IoU 기준은 혼동 행렬용이다. AP 곡선에는 낮은 점수 예측도 보존한다."""
        self.val_dataloader = dataloader
        self.postprocessor = postprocessor
        self.device = device
        self.args = {
            "image_size": image_size,
            "class_names": names,
            "save_dir": save_dir,
            "plots": plots,
            "save_json": save_json,
            "conf_threshold": conf_threshold,
            "match_iou_threshold": match_iou_threshold
        }
        coco_gt = get_coco_api_from_dataset(self.val_dataloader.dataset)
        self.coco_evaluator = CocoEvaluator(coco_gt, iou_types=["bbox"])
        self.category_ids = sorted(coco_gt.cats)
        self.category_index = {key: i for i, key in enumerate(self.category_ids)}
        self.reset()

    def __call__(self, model: torch.nn.Module) -> dict[str, float]:
        """로드된 모델로 전체 로더를 평가하고 지표를 반환한다. 가중치는 읽지 않는다."""
        self.reset()
        model = model.to(self.device)
        model.eval()
        self.postprocessor.eval()

        with torch.inference_mode():
            for samples, targets in self.val_dataloader:
                image_ids = [target["image_id"].item() for target in targets]

                samples, targets, image_sizes = self.preprocess(samples, targets)
                preds = model(samples)
                results = self.postprocessor(preds, image_sizes)
                self.update_metrics(results, image_ids)

        return self.finalize_metrics()

    def reset(self) -> None:
        """이전 실행의 통계·혼동 행렬·JSON 기록을 초기화한다."""
        self.coco_evaluator.cleanup()
        self.predictions_json = {}
        self.confusion_matrix = np.zeros(
            (len(self.category_ids) + 1, len(self.category_ids) + 1), dtype=np.int64
        )


    def preprocess(
        self, samples: torch.Tensor, targets: list[dict[str, torch.Tensor]]
    ) -> tuple[torch.Tensor, list[dict[str, torch.Tensor]], torch.Tensor]:
        """이미지·정답을 장치로 옮기고 후처리용 원본 크기 [B,2](W,H)를 반환한다.

        정답 boxes의 리사이즈 좌표는 변경하지 않는다.
        """
        samples = samples.to(self.device)
        targets = [{key: value.to(self.device) for key, value in target.items()} for target in targets]
        image_sizes = torch.stack([target["orig_size"] for target in targets])
        return samples, targets, image_sizes

    def update_metrics(
        self, predictions: list[dict[str, torch.Tensor]],
        image_ids: list[int]
    ) -> None:
        """COCO 매칭 결과와 JSON을 누적하고 클래스 간 혼동 행렬만 계산한다."""
        if len(image_ids) != len(predictions):
            raise ValueError("image_ids and predictions must have the same length")
        batch_predictions = dict(zip(image_ids, predictions))
        self.coco_evaluator.update(batch_predictions)
        if self.args["save_json"]:
            # cocoDt is this batch's already-converted xywh predictions.
            coco_dt = self.coco_evaluator.coco_eval["bbox"].cocoDt
            for image_id in image_ids:
                file_name = self.coco_evaluator.coco_gt.imgs[image_id]["file_name"]
                self.predictions_json[image_id] = [
                    dict(image_id=Path(file_name).stem, file_name=file_name,
                         category_id=record["category_id"], bbox=record["bbox"],
                         score=record["score"])
                    for record in coco_dt.imgToAnns.get(image_id, [])
                ]

        if not self.args["plots"]:
            return
        self.confusion_matrix += calculate_confusion_matrix(
            self.coco_evaluator.coco_gt, batch_predictions,
            self.args["conf_threshold"], self.args["match_iou_threshold"],
        )


    def finalize_metrics(self) -> dict[str, float]:
        """누적 통계로 최종 지표를 계산하고 요청된 그래프·JSON을 저장한다."""
        has_images = bool(self.coco_evaluator.img_ids)
        if has_images:
            self.coco_evaluator.synchronize_between_processes()
            self.coco_evaluator.accumulate()
        coco = self.coco_evaluator.coco_eval["bbox"]

        if self.args["plots"]:
            self.plot_metrics_curves()
        if self.args["save_json"]:
            self.save_predictions_json(self.predictions_json)
        if not has_images:
            return {}
        coco.summarize()
        keys = ("mAP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large",
                "AR1", "AR10", "AR100", "AR_small", "AR_medium", "AR_large")
        return dict(zip(keys, map(float, coco.stats)))

    def plot_metrics_curves(self) -> None:
        """Save the existing validator's accumulated report."""
        plot_metrics_curves(self.coco_evaluator, self.confusion_matrix, self.args["save_dir"])

    def save_predictions_json(self, predictions_json: dict[int, list[dict]]) -> None:
        """이미지별 누적 기록을 박스별 JSON 리스트로 저장한다."""
        output = Path(self.args["save_dir"])
        output.mkdir(parents=True, exist_ok=True)
        with (output / "predictions.json").open("w", encoding="utf-8") as stream:
            json.dump(
                [record for records in predictions_json.values() for record in records],
                stream, ensure_ascii=False, allow_nan=False,
            )


def calculate_confusion_matrix(
    coco_gt, predictions: dict[int, dict[str, torch.Tensor]],
    conf_threshold: float, match_iou_threshold: float,
) -> np.ndarray:
    """Calculate the existing class-agnostic matrix from retained CPU predictions."""
    category_ids = sorted(coco_gt.cats)
    category_index = {key: i for i, key in enumerate(category_ids)}
    background = len(category_ids)
    confusion_matrix = np.zeros((background + 1, background + 1), dtype=np.int64)
    for image_id, prediction in predictions.items():
        annotations = [
            annotation
            for annotation in coco_gt.imgToAnns.get(image_id, [])
            if not annotation.get("iscrowd", 0) and not annotation.get("ignore", 0)
        ]
        boxes = prediction["boxes"].detach().cpu().float()
        scores = prediction["scores"].detach().cpu().numpy()
        labels = prediction["labels"].detach().cpu().numpy()
        pred_cls = np.array([category_index[int(c)] for c in labels], dtype=int)
        gt_cls = np.array([
            category_index[annotation["category_id"]]
            for annotation in annotations
        ], dtype=int)
        gt_boxes = torch.tensor(
            [annotation["bbox"] for annotation in annotations], dtype=torch.float32
        ).reshape(-1, 4)
        gt_boxes[:, 2:] += gt_boxes[:, :2]
        overlaps = box_iou(boxes, gt_boxes).numpy()
        order = np.argsort(-scores, kind="stable")
        matched = np.zeros(len(gt_cls), dtype=bool)
        # Class-agnostic matching preserves off-diagonal classification errors.
        matrix = np.zeros_like(confusion_matrix)
        for index in order[scores[order] >= conf_threshold]:
            candidates = np.flatnonzero(~matched)
            target = (candidates[np.argmax(overlaps[index, candidates])]
                      if candidates.size else None)
            if (target is not None and overlaps[index, target]
                    >= match_iou_threshold):
                matrix[pred_cls[index], gt_cls[target]] += 1
                matched[target] = True
            else:
                matrix[pred_cls[index], background] += 1
        np.add.at(matrix[background], gt_cls[~matched], 1)
        confusion_matrix += matrix
    return confusion_matrix


def plot_metrics_curves(coco_evaluator: CocoEvaluator, confusion_matrix: np.ndarray,
                        save_dir: str | Path) -> None:
    """Save curves from already accumulated COCO matches, without reevaluation."""
    category_ids = sorted(coco_evaluator.coco_gt.cats)
    output = Path(save_dir)
    output.mkdir(parents=True, exist_ok=True)
    names = [coco_evaluator.coco_gt.cats[key].get("name", str(key))
             for key in category_ids]
    # Read synchronized COCO matches only here; no curve state is accumulated
    # in Validator. The six-field pickle layout is verified with 1.8.1.
    coco = coco_evaluator.coco_eval["bbox"]
    params = coco.params
    data = {key: [] for key in ("conf", "tp", "pred_cls", "target_cls")}
    if coco_evaluator.img_ids:
        evaluations = np.asarray(coco._evalImgs_cpp, dtype=object).reshape(
            len(params.catIds), len(params.areaRng), len(params.imgIds)
        )
        iou_index = np.flatnonzero(np.isclose(params.iouThrs, 0.5))[0]
        area_index = params.areaRngLbl.index("all")
        for category_index, category_id in enumerate(params.catIds):
            for result in evaluations[category_index, area_index]:
                state = result.__getstate__()
                if not isinstance(state, tuple) or len(state) != 6:
                    raise RuntimeError("Unsupported COCO ImageEvaluation state")
                matches, _, scores, gt_ignore, dt_ignore, _ = state
                scores = np.asarray(scores, dtype=float)
                shape = (len(params.iouThrs), len(scores))
                matches = np.asarray(matches).reshape(shape)[iou_index]
                keep = ~np.asarray(dt_ignore, dtype=bool).reshape(shape)[iou_index]
                data["conf"].append(scores[keep])
                data["tp"].append(matches[keep] > 0)
                data["pred_cls"].append(np.full(keep.sum(), category_id, dtype=int))
                data["target_cls"].append(np.full(
                    np.count_nonzero(~np.asarray(gt_ignore, dtype=bool)),
                    category_id, dtype=int,
                ))
    data = {
        key: np.concatenate(values) if values else np.array([])
        for key, values in data.items()
    }
    thresholds = np.unique(np.r_[
        np.linspace(0, 1, 2001), data["conf"],
        np.nextafter(data["conf"].astype(float), np.inf)
    ])
    recall_grid = np.linspace(0, 1, 1001)
    curves, pr_curves, aps = [], [], []
    for category in range(len(names) + 1):
        all_classes = category == len(names)
        mask = (np.ones(len(data["conf"]), dtype=bool) if all_classes
                else data["pred_cls"] == category_ids[category])
        scores, correct = data["conf"][mask], data["tp"][mask]
        total = (len(data["target_cls"]) if all_classes
                 else np.count_nonzero(
                     data["target_cls"] == category_ids[category]
                 ))
        order = np.argsort(scores, kind="stable")
        prefix = np.r_[0, np.cumsum(correct[order], dtype=np.int64)]
        left = np.searchsorted(scores[order], thresholds, side="left")
        count = len(scores) - left
        tp = prefix[-1] - prefix[left]
        curve = {}
        for key, numerator, denominator in (
            ("P", tp, count), ("R", tp, np.full(len(tp), total)),
            ("F1", 2 * tp, count + total),
        ):
            curve[key] = np.divide(
                numerator, denominator, out=np.full(len(tp), np.nan),
                where=denominator != 0,
            )
        curves.append(curve)
        if all_classes:
            continue
        order = np.argsort(-scores, kind="stable")
        cumulative_tp = np.cumsum(correct[order])
        recall = cumulative_tp / total if total else np.zeros(len(scores))
        precision = cumulative_tp / np.arange(1, len(scores) + 1)
        envelope = np.r_[np.maximum.accumulate(precision[::-1])[::-1], 0.]
        pr_curves.append(
            envelope[np.searchsorted(recall, recall_grid, side="left")]
            if total else np.full(len(recall_grid), np.nan)
        )
        aps.append(float(envelope[np.searchsorted(
            recall, np.linspace(0, 1, 101), side="left"
        )].mean()) if total else np.nan)
    valid = np.isfinite(aps)
    pr_curves.append(np.mean(np.asarray(pr_curves)[valid], axis=0)
                     if valid.any() else np.full(len(recall_grid), np.nan))
    aps.append(float(np.asarray(aps)[valid].mean()) if valid.any() else np.nan)
    for key, ylabel in (("P", "Precision"), ("R", "Recall"),
                        ("F1", "F1"), ("PR", "Precision")):
        figure = Figure(figsize=(9, 6), tight_layout=True)
        axis = figure.subplots()
        for category, name in enumerate([*names, "all classes"]):
            all_classes = category == len(names)
            x = recall_grid if key == "PR" else thresholds
            y = pr_curves[category] if key == "PR" else curves[category][key]
            label = name
            if key == "PR" and np.isfinite(aps[category]):
                label += f" {aps[category]:.3f}" + (" mAP@0.5" if all_classes else "")
            elif all_classes and np.isfinite(y).any():
                peak = int(np.nanargmax(y))
                label += f" {y[peak]:.2f} at {x[peak]:.3f}"
            axis.plot(x, y, color="blue" if all_classes else f"C{category % 10}",
                      lw=3 if all_classes else 1, label=label)
        axis.set(xlim=(0, 1), ylim=(0, 1), ylabel=ylabel,
                 xlabel="Recall" if key == "PR" else "Confidence",
                 title="Precision-Recall Curve" if key == "PR"
                 else f"{ylabel}-Confidence Curve")
        axis.legend(loc="upper left", bbox_to_anchor=(1.04, 1))
        figure.savefig(output / f"{key}_curve.png", dpi=250)
        figure.clear()

    for normalized in (False, True):
        values = (confusion_matrix / np.maximum(
            confusion_matrix.sum(axis=0), 1
        ) if normalized else confusion_matrix)
        figure = Figure(figsize=(9, 6), tight_layout=True)
        axis = figure.subplots()
        image = axis.imshow(values, cmap="Blues", vmin=0,
                            vmax=1 if normalized else None)
        for row in range(len(names) + 1):
            for column in range(len(names) + 1):
                value = values[row, column]
                axis.text(column, row, f"{value:.2f}" if normalized else str(value),
                          ha="center", va="center",
                          color="white" if value > values.max() / 2 else "black")
        axis.set(xticks=range(len(names) + 1), yticks=range(len(names) + 1),
                 xticklabels=[*names, "background"],
                 yticklabels=[*names, "background"],
                 xlabel="True", ylabel="Predicted", title="Confusion Matrix"
                 + (" Normalized" if normalized else ""))
        figure.colorbar(image, ax=axis)
        filename = ("confusion_matrix_normalized.png" if normalized
                    else "confusion_matrix.png")
        figure.savefig(output / filename, dpi=250)
        figure.clear()

    # Reuse the computed curves in the desktop viewer; no extra evaluation pass.
    rows = []
    precision = coco.eval.get("precision")
    area_index = params.areaRngLbl.index("all")
    evaluated_ids = set(coco_evaluator.img_ids)
    for index, category_id in enumerate(category_ids):
        annotations = [ann for ann in coco_evaluator.coco_gt.catToImgs.get(category_id, [])
                       if ann in evaluated_ids]
        instances = sum(
            ann["category_id"] == category_id and not ann.get("iscrowd", 0)
            and not ann.get("ignore", 0)
            for image_id in evaluated_ids
            for ann in coco_evaluator.coco_gt.imgToAnns.get(image_id, [])
        )
        tp = int(confusion_matrix[index, index])
        predicted = int(confusion_matrix[index].sum())
        targets = int(confusion_matrix[:, index].sum())
        p, r = tp / predicted if predicted else 0.0, tp / targets if targets else 0.0
        if precision is None:
            ap = ap50 = np.array([-1.])
        else:
            category_index = list(params.catIds).index(category_id)
            ap = precision[:, :, category_index, area_index, -1]
            ap50 = ap[np.flatnonzero(np.isclose(params.iouThrs, 0.5))[0]]
        rows.append(dict(name=names[index], images=len(set(annotations)),
                         instances=int(instances), precision=p, recall=r,
                         f1=2*p*r/(p+r) if p+r else 0.0,
                         ap50=float(ap50[ap50 >= 0].mean()) if (ap50 >= 0).any() else None,
                         map=float(ap[ap >= 0].mean()) if (ap >= 0).any() else None))
    report = {
        "classes": rows, "confusion_matrix": confusion_matrix.tolist(),
        "curves": {
            key: {"x": (recall_grid if key == "PR" else thresholds).tolist(),
                  "y": [[float(value) if np.isfinite(value) else None for value in
                         (pr_curves[index] if key == "PR" else curves[index][key])]
                        for index in range(len(names) + 1)]}
            for key in ("PR", "P", "R", "F1")
        },
    }
    (output / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, allow_nan=False), encoding="utf-8"
    )



def save_validation_reports(
    coco_evaluator: CocoEvaluator,
    predictions: dict[int, dict[str, torch.Tensor]],
    save_dir: str | Path,
    conf_threshold: float = 0.25,
    match_iou_threshold: float = 0.5,
) -> None:
    """Save curves, confusion matrices and all predictions after one evaluation.

    The evaluator must have completed accumulate(). Predictions contain every
    evaluated image, with original-image xyxy boxes and COCO category IDs.
    This function never runs a model or updates the COCO evaluator.
    """
    matrix = calculate_confusion_matrix(
        coco_evaluator.coco_gt, predictions, conf_threshold, match_iou_threshold)
    plot_metrics_curves(coco_evaluator, matrix, save_dir)
    records = coco_evaluator.prepare_for_coco_detection(predictions)
    for record in records:
        file_name = coco_evaluator.coco_gt.imgs[record["image_id"]]["file_name"]
        # Preserve the existing Validator JSON format.
        record.update(image_id=Path(file_name).stem, file_name=file_name)
    output = Path(save_dir)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "predictions.json").open("w", encoding="utf-8") as stream:
        json.dump(records, stream, ensure_ascii=False, allow_nan=False)
