#!/usr/bin/env bash
# Download the LivePortrait HF space and patch it to run on CPU (no GPU in cloud sessions).
# Usage: LP_ROOT=/tmp/lp PY=/opt/studio-venv/bin/python bash setup.sh
set -euo pipefail
LP_ROOT=${LP_ROOT:-/tmp/lp}; PY=${PY:-/opt/studio-venv/bin/python}
mkdir -p "$LP_ROOT" && cd "$LP_ROOT"
export HF_HUB_DISABLE_XET=1
# torch from PyPI (download.pytorch.org is blocked by the proxy); runs on CPU
"$PY" -m pip install -q torch torchvision imageio imageio-ffmpeg tyro rich scikit-image pyyaml lmdb tqdm scipy \
  onnx onnxruntime pykalman opencv-python-headless huggingface_hub
"$PY" - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download('KwaiVGI/LivePortrait', repo_type='space', local_dir='LivePortrait',
  ignore_patterns=['*animal*','*xpose*','assets/examples/source/*','assets/gradio/*','assets/docs/*'])
PY
cd LivePortrait
# CPU instead of CUDA
sed -i 's/\.cuda(self\.device_id)/.to("cpu")/g; s/\.cuda(device_id)/.to("cpu")/g; s/\.cuda(device)/.to("cpu")/g; s/\.to("cuda")/.to("cpu")/g; s/device_type=.cuda./device_type="cpu"/g' \
  src/live_portrait_wrapper.py src/utils/helper.py src/gradio_pipeline.py
# fp32, newer torch.load default, Python 3.13 dataclass rule, bigger source, 15 fps output
sed -i 's/map_location=lambda storage, loc: storage)/map_location=lambda storage, loc: storage, weights_only=False)/g' src/utils/helper.py
sed -i 's/flag_use_half_precision: bool = True/flag_use_half_precision: bool = False/; s/ref_max_shape: int = 1280/ref_max_shape: int = 2048/; s/output_fps: int = 30/output_fps: int = 15/; s/^from dataclasses import dataclass$/from dataclasses import dataclass, field/' src/config/inference_config.py
sed -i "s#    mask_crop: ndarray = cv2.imread(make_abs_path('../utils/resources/mask_template.png'), cv2.IMREAD_COLOR)#    mask_crop: ndarray = field(default_factory=lambda: cv2.imread(make_abs_path('../utils/resources/mask_template.png'), cv2.IMREAD_COLOR))#" src/config/inference_config.py
# gradio is not installed: drop it from the cropper
sed -i 's/^import gradio as gr$//; s/raise gr.Error("No face detected in the source image 💥!", duration=5)/raise RuntimeError("No face detected in the source image")/' src/utils/cropper.py
# driving clips, resampled to 15 fps
mkdir -p "$LP_ROOT/drv" anim; D=assets/examples/driving; O="$LP_ROOT/drv"
ffmpeg -v error -y -ss 1.5 -t 4.5 -i $D/d14.mp4 -r 15 $O/d14.mp4
ffmpeg -v error -y -t 4.5 -i $D/d19.mp4 -r 15 $O/d19.mp4
ffmpeg -v error -y -i $D/d16.mp4 -r 15 $O/d16.mp4
ffmpeg -v error -y -i $D/d0.mp4 -r 15 $O/d0.mp4
ffmpeg -v error -y -ss 9 -t 4.5 -i $D/d9.mp4 -r 15 $O/d9.mp4
ffmpeg -v error -y -i $D/d15.mp4 -r 15 $O/d15.mp4
echo "LivePortrait ready in $LP_ROOT/LivePortrait"

# Motion strength: LP_STRENGTH=0.5 halves head turns and expressions (relative mode)
cd "$LP_ROOT/LivePortrait"; "$PY" - <<'PY'
p='src/live_portrait_pipeline.py'; s=open(p).read()
old="""                R_new = (R_d_i @ R_d_0.permute(0, 2, 1)) @ R_s
                delta_new = x_s_info['exp'] + (x_d_i_info['exp'] - x_d_0_info['exp'])
                scale_new = x_s_info['scale'] * (x_d_i_info['scale'] / x_d_0_info['scale'])
                t_new = x_s_info['t'] + (x_d_i_info['t'] - x_d_0_info['t'])"""
new="""                k = float(os.environ.get('LP_STRENGTH', '1'))  # <1 = softer motion and expressions
                R_rel = R_d_i @ R_d_0.permute(0, 2, 1)
                if k != 1.0:
                    from scipy.spatial.transform import Rotation
                    rv = Rotation.from_matrix(R_rel[0].detach().cpu().numpy().astype(np.float64)).as_rotvec() * k
                    R_rel = torch.from_numpy(Rotation.from_rotvec(rv).as_matrix()).to(R_rel)[None]
                R_new = R_rel @ R_s
                delta_new = x_s_info['exp'] + k * (x_d_i_info['exp'] - x_d_0_info['exp'])
                scale_new = x_s_info['scale'] * (1 + k * (x_d_i_info['scale'] / x_d_0_info['scale'] - 1))
                t_new = x_s_info['t'] + k * (x_d_i_info['t'] - x_d_0_info['t'])"""
if old in s: open(p,'w').write(s.replace(old,new))
PY
