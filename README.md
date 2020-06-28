## Submodules

#### Video Streamers

Read videos from disk and supply frame by frame

#### CNN

Detects vehicles (using YOLOv2 fine tuned on Sri Lankan dataset) and returns a set of bounding boxes.

#### Tracker

Tracks vehicles and isolates leaving vehicles.

#### Sensor

Counts the leaving vehicles, calculates weighted flows per lane, calculates flow per phase, applies moving average across consecutive cycles.

#### Timer

Calculates green times based on weighted flows, using our delta algorithm.

## Git-ignored files and directories

- *cnn/yolov2_weights_sept.h5* : weights file for CNN. Download from:
- *data/video_input/* : contain sample inputs for testing. Download from: 
- *data/log/* : contains log files