"""``carterinit bringup`` — run the Nova bring-up docker image.

Mirrors the manual:

  carter:  docker run --privileged --network host -v /dev/*:/dev/* \
             -v /tmp/argus_socket:/tmp/argus_socket -v /etc/nova:/etc/nova \
             nvcr.io/nvidia/isaac/nova_carter_bringup:release_3.2-aarch64 \
             ros2 launch nova_carter_bringup teleop.launch.py enable_3d_lidar:=False
  devkit:  ... nova_developer_kit_bringup:release_3.2-aarch64 \
             ros2 launch nova_developer_kit_bringup sensors.launch.py
"""
from carterinit import config, util


def build_parser(sub):
    p = sub.add_parser("bringup", help="Launch the Nova bring-up image (teleop / sensors).")
    p.add_argument("--device", choices=config.DEVICES, help="Override NOVA_DEVICE.")
    p.add_argument("--tag", help="Override NOVA_IMAGE_TAG (default release_3.2-aarch64).")
    p.add_argument("--with-3d-lidar", action="store_true",
                   help="carter: keep enable_3d_lidar default (a 3D lidar was installed). "
                        "Without it enable_3d_lidar:=False is passed (the Carter has no 3D lidar).")
    return p


def main(args):
    cfg = config.load_config()
    if args.device:
        cfg.device = args.device
    if args.tag:
        cfg.nova_image_tag = args.tag
    if not util.which("docker"):
        raise SystemExit("docker is not installed; run ENABLE_DOCKER=true ./new.sh first")
    if cfg.device not in ("carter", "devkit"):
        raise SystemExit(cfg.device)

    cmd = [
        "docker", "run", "--rm", "--privileged", "--network", "host",
        "-v", "/dev:/dev", "-v", "/tmp/argus_socket:/tmp/argus_socket",
        "-v", "/etc/nova:/etc/nova", cfg.nova_image(),
    ]
    if cfg.device == "carter":
        launch = ["ros2", "launch", "nova_carter_bringup", "teleop.launch.py"]
        if not args.with_3d_lidar:
            launch.append("enable_3d_lidar:=False")
        cmd += launch
    else:
        cmd += ["ros2", "launch", "nova_developer_kit_bringup", "sensors.launch.py"]

    if cfg.device == "carter":
        print("Teleop: LED strip turns green + long beep when ready. Hold L1 and use the sticks.\n"
              "If the sticks do nothing: js0 must be the gamepad — unplug the LED board USB "
              "and reboot (check with `ls /dev/input/js*`).")
    print("Running:\n  sudo " + " ".join(cmd), flush=True)
    try:
        return util.run(cmd, sudo=True, check=False).returncode
    except KeyboardInterrupt:
        return 130
