## TODO
- Fix and test horizontal and vertical line limits
- Make ghost box durations propotional to FPS and vehicle size
- Lane based headways
- SqlLite database for per-vehicle
- Density measurement
- Aggregate dataset
- Queue Length


## Demo

1. Download the CNN weights from [here](https://drive.google.com/file/d/1b0v3m8O2sNpyrtQXCd73gBwk3nOGazSA/view?usp=sharing) into *cnn/yolov2_weights_oct.h5*
2. Download sample videos (Bambalapitiya marine drive - unseen test data) from [here](https://uniofmora-my.sharepoint.com/:f:/g/personal/150001c_uom_lk/EsqreN7tAMlDtu3J5U1k2ucBPz2aCCZEEwK5ssLFKhK1aA?e=Ec09Mm) into *data/video_input/*.
3. To get timing by manually entering lane flows:  
```
cd vision_traffic_tracker_timer
./timing_from_flows.py
```
3. To get timing by tracking and counting vehicles in videos:  
```
cd vision_traffic_tracker_timer
./timing_from_phase_videos.py
```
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

See *.gitignore*. Only .py, .c, .md and .gitignore files are tracked. CNN weights and sample videos are kept out of the repo.
