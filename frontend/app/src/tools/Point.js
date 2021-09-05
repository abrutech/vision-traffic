import {
  deNormalizeCoordinatesFromPoint,
  drawCircle,
} from "../services/drawTools";

export class Point {
  constructor(xN, yN, pointRadius = 0.0057) {
    this.x = xN;
    this.y = yN;
    this.pointRadius = pointRadius;
    this.borderRadius = pointRadius;
  }

  drawPoint = (canvas) => {
    const { width } = canvas;
    const context = canvas.getContext("2d");
    const { x, y } = deNormalizeCoordinatesFromPoint(this, canvas);
    const scaledGrabPointRadius = Math.min(5, this.borderRadius * width);
    drawCircle(context, x, y, scaledGrabPointRadius);
  };

  setPoint = (xN, yN) => {
    this.x = xN;
    this.y = yN;
  };

  isNearPoint = (mouseXN, mouseYN) => {
    const radiusSquared = Math.pow(this.pointRadius, 2);
    const dxSquared = Math.pow(mouseXN - this.x, 2);
    const dySquared = Math.pow(mouseYN - this.y, 2);
    const rSquared = dxSquared + dySquared;

    return rSquared <= radiusSquared ? this : null;
  };

  // for configuration
  getCoordinates = () => {
    return [parseFloat(this.x.toFixed(3)), parseFloat(this.y.toFixed(3))];
  };
}
