# Task 2 - SONIC Installation Blocker Report

Date: 11 December 2026
Project: Humanoid Whole-Body Motion-Tracking Policy
Component: NVIDIA GEAR-SONIC
Status: BLOCKED - Installation incomplete

## 1. Objective

Task 2, Step 8 requires running NVIDIA's pretrained GEAR-SONIC
whole-body controller for the Unitree G1 in MuJoCo, using keyboard
controls.

The task document permits documenting the exact installation
blocker if SONIC cannot be installed within the allocated time.

This report records the installation attempts, successful checks,
outstanding requirements, and reasons for stopping.

## 2. Workstation Configuration

GPU: NVIDIA GeForce RTX 4090
GPU memory: 24 GiB
NVIDIA driver: 580.196.07
CUDA driver-reported capability: 13.0
Operating system: Ubuntu Linux
Python environment used for diagnostics: task2_train

Storage at final inspection:

Root partition (/):
  Capacity: 275 GB
  Used: 259 GB
  Available: approximately 1.8 GB
  Utilization: 100% as reported by df

Data partition (/data):
  Capacity: 880 GB
  Used: 160 GB
  Available: approximately 676 GB

SONIC repository location:
/data/projects/sprint_dec26/task2_wbc_policy/GR00T-WholeBodyControl

## 3. Successfully Completed Checks

### 3.1 NVIDIA GPU

The RTX 4090 was detected successfully using nvidia-smi.

The NVIDIA driver was operational and had previously supported
Isaac Lab training and Newton simulation.

Result: PASS

### 3.2 SONIC Repository

Successfully cloned the official NVIDIA repository:

https://github.com/NVlabs/GR00T-WholeBodyControl

Repository commit at inspection:

1e1ec4f

The following installation components were found:

- install_scripts/install_mujoco_sim.sh
- gear_sonic_deploy/scripts/install_deps.sh
- gear_sonic_deploy/scripts/setup_env.sh
- gear_sonic_deploy/docker/Dockerfile.ros2
- docs/source/getting_started/installation_deploy.md

Result: PASS

### 3.3 Git LFS

Installed version:

git-lfs/3.0.2

The Git LFS executable was available.

The SONIC model weights were not confirmed downloaded.

Result: TOOL AVAILABLE; MODEL DOWNLOAD NOT VERIFIED

### 3.4 Docker

Installed version:

Docker 29.2.1

Docker daemon access initially failed for the normal user:

permission denied while trying to connect to /var/run/docker.sock

Docker daemon access succeeded using sudo.

Docker storage directory:

/var/lib/docker

This directory resides on the nearly full Ubuntu root partition.

Result: DOCKER AVAILABLE WITH SUDO

### 3.5 Build Tools

The following executables were detected:

- cmake
- ninja

The 'just' executable was not found in the diagnostic output.

Result: PARTIALLY AVAILABLE

## 4. TensorRT 10.13 Installation Failure

The SONIC installation guide explicitly requires TensorRT 10.13
for x86-64 Linux deployment.

Required distribution:

TensorRT 10.13 Linux x86-64 TAR archive

The guide specifies the TAR distribution rather than the DEB
distribution.

### 4.1 Initial Download Attempt

The NVIDIA Developer website was accessed to obtain the
TensorRT 10.13 archive.

The browser download did not produce a valid archive.

An attempted download appeared as:

TensorRT-10.13.0.35.Linux.x86_64-gnu.cuda-12.9.tar.tar

Inspection using the Linux 'file' command reported:

empty

The file size was zero bytes.

### 4.2 Download Relocation Attempt

Because the Ubuntu root partition was full, the intended
download location was changed to:

/data/projects/sprint_dec26/downloads/

The corresponding TensorRT archive remained zero bytes.

A later filesystem inspection found no TensorRT archive in
the checked download directories.

### 4.3 Final Outcome

A valid TensorRT 10.13 TAR archive could not be obtained.

No successful TensorRT extraction or installation occurred.

TensorRT_ROOT was therefore not configured to point to a
verified TensorRT 10.13 installation.

Result: BLOCKED

## 5. Docker Alternative Investigation

The official SONIC repository includes a Docker installation
route for its ROS2 development environment.

Docker was investigated as an alternative to native deployment.

The following findings were confirmed:

1. Docker is installed and works using sudo.

2. Docker stores images under /var/lib/docker, on the
   nearly full root partition.

3. The NVIDIA Container Toolkit was not installed.

4. Neither nvidia-ctk nor nvidia-container-cli was available.

5. The Docker runtime listing did not include an NVIDIA runtime.

6. The SONIC Docker installation guide still requires
   TensorRT_ROOT on x86-64 hosts.

Consequently, Docker did not provide an immediately usable
route around the missing TensorRT archive.

Pulling or building large Docker images was avoided because
the root partition had approximately 1.8 GB available.

The Docker daemon configuration and NVIDIA driver were not
modified.

Result: INVESTIGATED; NOT DEPLOYED

## 6. Native Installation Status

The native installation route was also investigated.

The SONIC repository was successfully cloned, and the
MuJoCo simulation installation script was located.

However, the following stages were not confirmed completed:

- Installing the SONIC-specific .venv_sim environment
- Completing git lfs pull for SONIC model assets
- Downloading the default SONIC model using download_from_hf.py
- Installing deployment system dependencies
- Configuring TensorRT_ROOT
- Building gear_sonic_deploy using just build
- Launching the SONIC inference deployment

These steps must not be reported as successful.

The installation was stopped after confirming the mandatory
TensorRT dependency remained unavailable.

## 7. SONIC Simulation Demonstration

The required SONIC demonstration was not completed.

The following could not be verified:

- SONIC inference running with pretrained model weights
- SONIC communicating with the MuJoCo simulation
- Keyboard-controlled motion playback
- Unitree G1 successfully executing SONIC motions

No SONIC performance results or demonstration videos were
generated.

Result: NOT COMPLETED

## 8. Reason for Stopping

The primary blocker was the inability to obtain a valid
TensorRT 10.13 Linux x86-64 TAR archive.


## 9. Recommended Recovery Procedure

If SONIC installation is resumed:

1. Obtain the official TensorRT 10.13 Linux x86-64 TAR archive.

2. Verify the downloaded archive is nonempty and passes
   an archive-integrity check.

3. Extract TensorRT onto the /data partition.

4. Configure TensorRT_ROOT to point to the extracted directory.

5. Install SONIC's separate MuJoCo simulation environment.

6. Download the required SONIC model assets.

7. Inspect install_deps.sh before installing system packages.

8. Install the required build tools and build gear_sonic_deploy.

9. Run SONIC in MuJoCo using the documented simulation mode.

10. Record the demonstration and any remaining installation errors.

Do not use the real-robot deployment option.

## 10. Final Status

SONIC repository: PASS
GPU availability: PASS
Git LFS availability: PASS
Docker availability with sudo: PASS
TensorRT 10.13: BLOCKED
SONIC model download: NOT VERIFIED
MuJoCo simulation environment: NOT INSTALLED
Deployment build: NOT ATTEMPTED
SONIC MuJoCo demonstration: NOT COMPLETED

Final classification:

SONIC INSTALLATION BLOCKED - DOCUMENTED

This report satisfies the Task 2 requirement to record the
specific blocker when the SONIC demonstration cannot be completed.

It does not claim that SONIC was successfully installed or run.

---

# Additional Task 2 Known Issues

## 11. Task 1 Motion Dataset — Nearly Stationary Trajectories

Status: CONFIRMED

The 20 retargeted G1 CSVs supplied by Task 1 were converted
successfully into ProtoMotions format.

However, subsequent validation revealed extremely small
joint-angle variations throughout the motion sequences.

Examples:

- Walking: approximately 0.26 degrees maximum joint variation
- Jumping: approximately 0.25 degrees
- Dancing: approximately 0.40 degrees

Original CSV values were compared with the converted motions.
The joint-angle ranges matched closely.

Conclusion:

The nearly stationary trajectories originate in the supplied
CSV data, rather than being introduced by ProtoMotions conversion.

Impact:

The second trained policy, g1_lab_v1, achieved 95% tracking
success in Isaac Lab. However, this does not demonstrate
successful tracking of the intended dynamic motions.

Recommended action:

Task 1 should investigate the retargeting and CSV-export
pipeline. Retrain the second policy after corrected motion
trajectories are available.

The original checkpoint and evaluation results are preserved.

## 12. Domain Randomization

Status: DISABLED FOR SECOND POLICY

The saved training configuration for g1_lab_v1 contains:

domain_randomization: None

Therefore, domain randomization was not configured through
this setting during the second policy's training.

The first policy's setting should be verified separately.

Impact:

The absence of domain randomization may reduce robustness
when transferring between physics engines.

This is a possible contributing factor, not a confirmed
explanation for the observed transfer failure.

## 13. Newton Sim-to-Sim Compatibility

Status: PROVISIONAL RESULTS

The Newton evaluation required compatibility modifications,
including changes to MuJoCo actuator handling and explicit
PD torque control.

Installed dependency versions included:

- Newton 0.2.0
- MuJoCo 3.4.0
- MuJoCo Warp 0.0.2
- Warp 1.12.1

The controller implementation differs from Isaac Lab's
original built-in PD control path.

Consequently, the Newton results should not be interpreted
as a fully validated comparison of simulator physics.

Observed tracking success:

g1_tiny_v1:
- Isaac Lab: 92.8571%
- Newton: 19.6429%

g1_lab_v1:
- Isaac Lab: 95.0000%
- Newton: 0.0000%

Possible contributing factors include:

- Controller implementation differences
- Contact and friction modelling
- Actuator mapping
- Physics-engine differences
- Limited policy robustness

The individual causes have not been isolated experimentally.

## 14. Storage Limitation

Status: ONGOING

The Ubuntu root partition remains nearly full.

At the final inspection:

/: approximately 1.7 GB available
/data: approximately 676 GB available

New project files, downloads, temporary files and caches
should be directed to /data wherever possible.

Avoid deleting existing installations or caches without
checking whether other workstation projects depend on them.

## 15. Checkpoint Storage and GitHub

Each full trained-policy checkpoint is approximately 128 MB.

GitHub rejects ordinary Git objects larger than 100 MB.

Checkpoints should therefore be transferred using Git LFS
or another approved artifact-storage method.

Do not add large checkpoints to ordinary Git commits.
