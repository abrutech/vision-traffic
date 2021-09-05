export function normalizeCoordinates(x, y, canvas) {
  const { width, height } = canvas;
  const xN = x / width;
  const yN = y / height;
  return { xN, yN };
}

export function deNormalizeCoordinates(xN, yN, canvas) {
  const { width, height } = canvas;
  const x = xN * width;
  const y = yN * height;
  return { x, y };
}

export function deNormalizeCoordinatesFromPoint(point, canvas) {
  const { x: xN, y: yN } = point;
  return deNormalizeCoordinates(xN, yN, canvas);
}

export function drawLine(
  context,
  x1,
  y1,
  x2,
  y2,
  lineColor = "#0CEB07",
  opacity = 1,
  lineWidth = 2,
  lineCap = "round",
  textOffsetY = 20,
  textSize = 14,
  textColor = "white"
) {
  context.save();
  context.beginPath();
  context.moveTo(x1, y1);
  context.lineTo(x2, y2);
  context.lineWidth = lineWidth;
  context.strokeStyle = lineColor;
  context.globalAlpha = opacity;
  context.lineCap = lineCap;
  context.stroke();
  context.restore();

  // // move pads
  // drawCircle(context, x1, y1, 5, 1);
  // drawCircle(context, x2, y2, 5, 1);

  // // Point names
  // drawText(context, "p1", x1, y1 + textOffsetY, textSize, textColor);
  // drawText(context, "p2", x2, y2 + textOffsetY, textSize, textColor);
}

export function drawCircle(
  context,
  x,
  y,
  radius,
  lineWidth,
  fillColor = "white",
  lineColor = "black"
) {
  context.save();
  context.beginPath();
  context.arc(x, y, radius, 0, 2 * Math.PI); // full circle
  context.fillStyle = fillColor;
  context.fill();
  context.lineWidth = lineWidth;
  context.strokeStyle = lineColor;
  context.shadowBlur = 3;
  context.shadowColor = "#000000";
  context.shadowOffs = 0;
  context.stroke();
  context.restore();
}

export function drawPerpendicularTriangle(
  canvas,
  line,
  lineColor = "#0CEB07",
  opacity = 1,
  lineWidth = 2,
  lineCap = "round"
) {
  const context = canvas.getContext("2d");

  const [midX, midY] = getLineMidPoint(canvas, line);

  const lineAngle = getLineAngle(canvas, line, true);
  const arrowAngle = lineAngle + Math.PI / 2;
  const arrowHeadAngle = Math.PI / 3;

  const lineLength = getLineLength(canvas, line);
  const height = Math.min(8, lineLength / 10);

  drawTriangle(
    context,
    midX,
    midY,
    height,
    arrowAngle,
    lineColor,
    opacity,
    arrowHeadAngle,
    lineWidth,
    lineCap
  );
}

export function drawTriangle(
  context,
  baseMidX,
  baseMidY,
  height,
  angle = 0,
  lineColor = "#0CEB07",
  opacity = 1,
  arrowHeadAngle = Math.PI / 4,
  lineWidth = 1.5,
  lineCap = "round",
  rad = true
) {
  // coordinates of right pointed triangle
  let { x1, x2, x3, x4, y1, y2, y3, y4 } = getRightPointedTriangle(
    baseMidX,
    baseMidY,
    height,
    arrowHeadAngle
  );

  // rotating triangle
  [x1, y1] = rotateAboutPoint(baseMidX, baseMidY, x1, y1, angle, rad);
  [x2, y2] = rotateAboutPoint(baseMidX, baseMidY, x2, y2, angle, rad);
  [x3, y3] = rotateAboutPoint(baseMidX, baseMidY, x3, y3, angle, rad);
  [x4, y4] = rotateAboutPoint(baseMidX, baseMidY, x4, y4, angle, rad);

  // draw the triangle
  context.save();
  context.beginPath();
  context.strokeStyle = lineColor;
  context.fillStyle = lineColor;
  context.lineWidth = lineWidth;

  context.moveTo(x1, y1);
  context.lineTo(x2, y2);
  context.lineTo(x3, y3);
  context.lineTo(x4, y4);
  context.lineTo(x1, y1);

  context.lineCap = lineCap;
  context.globalAlpha = opacity;
  context.stroke();
  context.fill();
  context.closePath();
  context.restore();
}

function getRightPointedTriangle(baseMidX, baseMidY, height, arrowHeadAngle) {
  const halfBaseLength = Math.tan(arrowHeadAngle) * height;

  let x1, x2, x3, x4, y1, y2, y3, y4;

  [x1, y1] = [baseMidX, baseMidY];
  x2 = baseMidX;
  y2 = baseMidY - halfBaseLength;
  x3 = baseMidX + height;
  y3 = baseMidY;
  x4 = baseMidX;
  y4 = baseMidY + halfBaseLength;

  return { x1, x2, x3, x4, y1, y2, y3, y4 };
}

function rotateAboutPoint(midX, midY, x, y, angle, rad = true) {
  // rotates the given point about midX,midY
  const angleRadians = rad ? angle : (angle * Math.PI) / 180;
  const cT = Math.cos(angleRadians);
  const sT = Math.sin(angleRadians);

  const xNew = x * cT - y * sT + midX - midX * cT + midY * sT;
  const yNew = x * sT + y * cT + midY - midX * sT - midY * cT;

  return [xNew, yNew];
}

function getLineMidPoint(canvas, line) {
  const { p1, p2 } = line;
  const { x: x1, y: y1 } = deNormalizeCoordinatesFromPoint(p1, canvas);
  const { x: x2, y: y2 } = deNormalizeCoordinatesFromPoint(p2, canvas);
  const midX = (x1 + x2) / 2;
  const midY = (y1 + y2) / 2;

  return [midX, midY];
}

function getLineAngle(canvas, line, rad = true) {
  const { p1, p2 } = line;
  const { x: x1, y: y1 } = deNormalizeCoordinatesFromPoint(p1, canvas);
  const { x: x2, y: y2 } = deNormalizeCoordinatesFromPoint(p2, canvas);
  const angle = Math.atan2(y1 - y2, x1 - x2);
  return rad ? angle : (angle * 180) / Math.PI;
}

function getLineLength(canvas, line) {
  const { p1, p2 } = line;
  const { x: x1, y: y1 } = deNormalizeCoordinatesFromPoint(p1, canvas);
  const { x: x2, y: y2 } = deNormalizeCoordinatesFromPoint(p2, canvas);
  const length = Math.sqrt(Math.pow(y2 - y1, 2) + Math.pow(x2 - x1, 2));

  return length;
}

// export function getCanvasCoordinates(x, y) {
//   const canvas = document.getElementById("canvas");
//   const rect = canvas.getBoundingClientRect();

//   // coordinates relative to the canvas
//   const [canvasX, canvasY] = [x - rect.left, y - rect.top];

//   return [canvasX, canvasY];
// }

// export function drawLine(
//   context,
//   p1,
//   p2,
//   lineWidth = 2,
//   lineColor = "#0CEB07",
//   lineCap = "round"
// ) {
//   const [x1, y1] = getCanvasCoordinates(p1.x, p1.y);
//   const [x2, y2] = getCanvasCoordinates(p2.x, p2.y);

//   context.beginPath();
//   context.moveTo(x1, y1);
//   context.lineTo(x2, y2);
//   context.lineWidth = lineWidth;
//   context.strokeStyle = lineColor;
//   context.lineCap = lineCap;
//   context.stroke();

//   drawCircle(context, x1, y1, 5, 1);
//   drawCircle(context, x2, y2, 5, 1);
// }

// export function drawCircle(
//   context,
//   x,
//   y,
//   radius,
//   lineWidth,
//   fillColor = "white",
//   lineColor = "black"
// ) {
//   context.beginPath();
//   context.arc(x, y, radius, 0, 2 * Math.PI);
//   context.fillStyle = fillColor;
//   context.fill();
//   context.lineWidth = lineWidth;
//   context.strokeStyle = lineColor;
//   context.stroke();
// }

// export function drawText(context, text, x, y) {
//   console.log(3);
// }
