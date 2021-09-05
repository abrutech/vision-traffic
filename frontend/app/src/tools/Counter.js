import { CountLine } from "./CountLine.js";
import { ExitLine } from "./ExitLine";
import {
  LINE_OPACITY,
  LINE_TYPES_JSON,
  LINE_TYPES_OBJECT,
} from "../services/constants";
import { Point } from "./Point.js";
import { SpeedLine } from "./SpeedLine";

export class Counter {
  constructor(label) {
    this.label = label;
    this.countLine = null;
    this.hasTurningMovement = false;
    this.exitLine = null;
    this.measureSpeed = false;
    this.speedLine = null;
  }

  createCountLine = (xN, yN) => {
    // xN,yN starting point
    if (!this.countLine) {
      const p1 = new Point(xN, yN);
      const p2 = new Point(xN, yN);
      this.countLine = new CountLine(p1, p2);
    }
  };

  toggleTurningMovement = () => {
    this.hasTurningMovement = !this.hasTurningMovement;
  };

  toggleMeasureSpeed = () => {
    this.measureSpeed = !this.measureSpeed;
  };

  createExitLine = (xN, yN) => {
    // xN,yN starting point
    if (!this.exitLine) {
      const p1 = new Point(xN, yN);
      const p2 = new Point(xN, yN);
      this.exitLine = new ExitLine(p1, p2);
    }
  };
  createSpeedLine = (xN, yN) => {
    // xN,yN starting point
    if (!this.speedLine) {
      const p1 = new Point(xN, yN);
      const p2 = new Point(xN, yN);
      this.speedLine = new SpeedLine(p1, p2);
    }
  };

  deleteLine = (lineName) => {
    this[lineName] = null;
  };

  drawCounter = (canvas, selectedCounter) => {
    const opacity =
      !!selectedCounter && this !== selectedCounter ? LINE_OPACITY : 1;
    const isEditable = !!selectedCounter && this === selectedCounter;

    this.countLine?.drawLine(canvas, opacity, isEditable);
    this.hasTurningMovement &&
      this.exitLine?.drawLine(canvas, opacity, isEditable);
    this.measureSpeed && this.speedLine?.drawLine(canvas, opacity, isEditable);
  };

  getGrabPoint = (xN, yN) => {
    for (const lineType of Object.values(LINE_TYPES_OBJECT)) {
      const grabPoint = this[lineType]?.getGrabPoint(xN, yN);
      if (grabPoint) {
        return grabPoint;
      }
    }
  };

  // methods for building the counter config
  getJsonConfig = () => {
    const config = {
      [this.label]: {
        ...this.getJsonCountLineConfig(),
        ...this.getJsonExitLineConfig(),
        ...this.getJsonSpeedLineConfig(),
      },
    };
    return config;
  };

  getJsonCountLineConfig = () => {
    return {
      [LINE_TYPES_JSON.COUNT_LINE]: this.countLine.getLineCoordinatesConfig(),
    };
  };

  getJsonExitLineConfig = () => {
    return {
      [LINE_TYPES_JSON.EXIT_LINE]: this.hasTurningMovement
        ? this.exitLine.getLineCoordinatesConfig()
        : this.countLine.getLineCoordinatesConfig(),
    };
  };

  getJsonSpeedLineConfig = () => {
    return {
      is_speed: this.measureSpeed,
      speed_distance: this.measureSpeed
        ? this.speedLine.realPerpendicularDistance
        : 0,
      [LINE_TYPES_JSON.SPEED_LINE]: this.measureSpeed
        ? this.speedLine.getLineCoordinatesConfig()
        : [
            [0, 0],
            [0, 0],
          ],
    };
  };
}
