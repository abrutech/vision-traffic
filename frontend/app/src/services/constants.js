export const COLORS = {
  lightGreen: "#0CEB07",
  lightRed: "#ff0011",
  lightYellow: "#ffff00",
};

export const FLOW_STAGES = {
  LANDING: "landing",
  UPLOAD_STAGE: "upload",
  COUNTER_CONFIG: "counter_config",
  RUNNING: "running",
  DONE: "done",
};

export const SESSION_STATUS = {
  TEMP: "TEMP",
  VERIFIED: "VERIFIED",
  S3_UPLOADED: "S3_UPLOADED",
  S3_DOWNLOADED: "S3_DOWNLOADED",
  COUNTERS_SET: "COUNTERS_SET",
  RUNNING: "RUNNING",
  DONE: "DONE",
};

export const STREAM_STATUS = {
  WAITING: "WAITING",
  RUNNING: "RUNNING",
  DONE: "DONE",
};

export const CANVAS_STAGES = {
  DRAWING: "drawing",
  MOVING: "moving",
  IDLE: "idle",
};

export const CANVAS_MARGIN_PERCENTAGE = 3;

export const LINE_OPACITY = 0.2;

export const LINE_TYPES_JSON = {
  COUNT_LINE: "count_line",
  EXIT_LINE: "exit_line",
  SPEED_LINE: "speed_line",
};

export const LINE_TYPES_OBJECT = {
  COUNT_LINE: "countLine",
  EXIT_LINE: "exitLine",
  SPEED_LINE: "speedLine",
};

export const POINT_TYPES_OBJECT = {
  P1: "p1",
  P2: "p2",
};

export const INFO_MESSAGES = {
  DRAW_COUNT_LINE:
    'Draw the "Count Line" on the canvas. Vehicles crossing this line will be tracked.',
  DRAW_EXIT_LINE:
    'Draw the "Exit Line" on the canvas. Vehicles crossing this line will be counted.',
  DRAW_SPEED_LINE:
    'Draw the "Speed Line" on the canvas. Necessary if you want the speed metrics.',
};

// Upload related
export const ALLOWED_FILE_TYPES = [".mp4", ".m4v", "MOV", ".mov"];
export const FILE_LIMIT = 5;
