"""本地苹果检测训练：使用已有 YOLO 格式数据和可选的 Colab 权重。"""
import argparse
from pathlib import Path
import sys


def check_dataset(root):
    root = Path(root).resolve()
    extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    all_stems = {}
    for split in ('train', 'val'):
        images = root / 'images' / split
        labels = root / 'labels' / split
        if not images.is_dir() or not labels.is_dir():
            raise ValueError(f'缺少目录：{images} 或 {labels}')
        files = sorted(p for p in images.iterdir() if p.is_file() and p.suffix.lower() in extensions)
        if not files:
            raise ValueError(f'图片目录为空：{images}')
        stems = [p.stem for p in files]
        if len(stems) != len(set(stems)):
            raise ValueError(f'{split} 存在文件名相同但扩展名不同的图片，请更名。')
        all_stems[split] = set(stems)
        missing, boxes = [], 0
        for img in files:
            label = labels / (img.stem + '.txt')
            if not label.exists():
                missing.append(img.name)
                continue
            for line_no, line in enumerate(label.read_text(encoding='utf-8-sig').splitlines(), 1):
                if not line.strip():
                    continue
                parts = line.split()
                try:
                    if len(parts) != 5 or parts[0] != '0':
                        raise ValueError('苹果检测只允许类别 0，且每行应有 5 列')
                    x, y, w, h = map(float, parts[1:])
                    if not (0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1):
                        raise ValueError('归一化坐标超出范围')
                    if x-w/2 < -1e-5 or y-h/2 < -1e-5 or x+w/2 > 1+1e-5 or y+h/2 > 1+1e-5:
                        raise ValueError('标注框超出图片范围')
                except ValueError as exc:
                    raise ValueError(f'{label}:{line_no}: {exc}') from exc
                boxes += 1
        if missing:
            raise ValueError(f'{split} 有 {len(missing)} 张图片缺少同名标注文件，例如 {missing[:3]}；确认没有苹果后请创建空 txt。')
        print(f'{split}: {len(files)} 张图片，{boxes} 个苹果标注框')
    overlap = all_stems['train'] & all_stems['val']
    if overlap:
        raise ValueError(f'训练集与验证集有相同文件名，例如 {sorted(overlap)[:3]}，请检查数据泄漏。')
    print('检查通过。注意：同一棵树或同场景近似图片仍可能导致数据泄漏，请人工检查。')
    return root


def main():
    parser = argparse.ArgumentParser(description='本地训练苹果检测模型（YOLO）')
    parser.add_argument('--data', default='dataset', help='数据集目录')
    parser.add_argument('--weights', default='yolov8n.pt', help='初始权重路径；默认预训练模型需联网下载')
    parser.add_argument('--epochs', type=int, default=3)
    parser.add_argument('--imgsz', type=int, default=416)
    parser.add_argument('--batch', type=int, default=8)
    parser.add_argument('--device', default='auto', help='auto、cpu、0（第一张 NVIDIA GPU）')
    parser.add_argument('--check-only', action='store_true', help='只检查数据，不安装或运行模型')
    args = parser.parse_args()
    if args.epochs < 1 or args.imgsz < 32 or args.batch < 1:
        parser.error('epochs、imgsz 和 batch 必须为正数，imgsz 至少为 32')
    root = check_dataset(args.data)
    if args.check_only:
        return
    import yaml
    import torch
    from ultralytics import YOLO
    weight = args.weights
    if weight != 'yolov8n.pt' and not Path(weight).is_file():
        raise FileNotFoundError(f'找不到权重文件：{weight}')
    device = ('0' if torch.cuda.is_available() else 'cpu') if args.device == 'auto' else args.device
    config_dir = Path('runs/local_config').resolve()
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path = config_dir / 'apple_data.yaml'
    config_path.write_text(yaml.safe_dump({'path': str(root), 'train': 'images/train', 'val': 'images/val', 'names': {0: 'apple'}}, allow_unicode=True, sort_keys=False), encoding='utf-8')
    print(f'设备: {device}，初始权重: {weight}，数据配置: {config_path}', flush=True)
    model = YOLO(weight)
    result = model.train(data=str(config_path), epochs=args.epochs, imgsz=args.imgsz,
        batch=args.batch, device=device, workers=0, seed=42, optimizer='AdamW',
        lr0=0.0001, warmup_epochs=0, project='runs/apple_train', name='experiment', exist_ok=False)
    print(f'训练完成，结果目录: {result.save_dir}')
    print(f'最佳权重: {Path(result.save_dir) / "weights" / "best.pt"}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, FileNotFoundError, ImportError) as exc:
        print(f'运行失败：{exc}', file=sys.stderr)
        sys.exit(1)
