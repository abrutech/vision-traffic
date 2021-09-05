import {
  deNormalizeCoordinatesFromPoint,
  drawLine,
  drawPerpendicularTriangle,
} from "./../services/drawTools";
import { POINT_TYPES_OBJECT } from "../services/constants";

export class Line {
  constructor(p1, p2, color = "#000") {
    this.p1 = p1;
    this.p2 = p2;
    this.lineColor = color;
  }

  drawLine = (canvas, opacity, isEditable) => {
    const { x: x1, y: y1 } = deNormalizeCoordinatesFromPoint(this.p1, canvas);
    const { x: x2, y: y2 } = deNormalizeCoordinatesFromPoint(this.p2, canvas);

    const context = canvas.getContext("2d");
    const lineColor = this.lineColor;
    drawLine(context, x1, y1, x2, y2, lineColor, opacity);

    drawPerpendicularTriangle(canvas, this, lineColor, opacity);

    if (isEditable) {
      this.p1.drawPoint(canvas);
      this.p2.drawPoint(canvas);
    }
  };

  updatePoint = (xN, yN, p = this.p2) => {
    p.setPoint(xN, yN);
  };

  getGrabPoint = (xN, yN) => {
    for (const pointType of Object.values(POINT_TYPES_OBJECT)) {
      const grabPoint = this[pointType]?.isNearPoint(xN, yN);
      if (grabPoint) {
        return grabPoint;
      }
    }
  };

  // for configuration
  getLineCoordinatesConfig = () => {
    return [this.p1.getCoordinates(), this.p2.getCoordinates()];
  };
}
