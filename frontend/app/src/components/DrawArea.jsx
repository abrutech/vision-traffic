import React, { useLayoutEffect, useState } from "react";

import { css, StyleSheet } from "aphrodite";
import classNames from "classnames";

import {
  CANVAS_MARGIN_PERCENTAGE,
  CANVAS_STAGES,
  LINE_TYPES_OBJECT,
} from "../services/constants";

function isInAllowedArea(event, marginPercentage = 4, canvasId = "canvas") {
  const { canvasX, canvasY } = getCoordinatesWrtCanvas(event);
  const { rTop, rBottom, rLeft, rRight } = getBoundingBorders(
    marginPercentage,
    canvasId
  );

  return (
    canvasX >= rLeft &&
    canvasX <= rRight &&
    canvasY >= rTop &&
    canvasY <= rBottom
  );
}

function getBoundingBorders(marginPercentage, canvasId) {
  const canvas = document.getElementById(canvasId);
  const { width } = canvas;
  const margin = (width * marginPercentage) / 100;
  const { top, bottom, left, right } = canvas.getBoundingClientRect();
  // relative to canvas coordinates
  const rTop = 0 + margin;
  const rBottom = bottom - top - margin;
  const rLeft = 0 + margin;
  const rRight = right - left - margin;
  return { rTop, rBottom, rLeft, rRight };
}

function drawBoundingBox(
  context,
  canvasId,
  marginPercentage = 4,
  lineColor = "#000",
  lineWidth = 1
) {
  const {
    rTop: y1,
    rBottom: y2,
    rLeft: x1,
    rRight: x2,
  } = getBoundingBorders(marginPercentage, canvasId);

  context.save();

  context.beginPath();
  context.moveTo(x1, y1);
  context.lineTo(x2, y1);
  context.lineTo(x2, y2);
  context.lineTo(x1, y2);
  context.lineTo(x1, y1);
  context.lineWidth = lineWidth;
  context.strokeStyle = lineColor;
  context.shadowBlur = 3;
  context.shadowColor = "#000000";
  context.shadowOffs = 0;
  context.stroke();

  context.restore();
}

function getCoordinatesWrtCanvas(event, canvasId = "canvas") {
  // mouse coordinates
  const { clientX, clientY } = event;

  const canvas = document.getElementById(canvasId);
  const rect = canvas.getBoundingClientRect();

  // coordinates relative to the canvas
  const [canvasX, canvasY] = [clientX - rect.left, clientY - rect.top];
  return { canvasX, canvasY };
}

function getNormalizedCoordinatesWrtCanvas(event, canvasRef = "canvas") {
  // mouse coordinates
  const { clientX, clientY } = event;

  const canvas = document.getElementById(canvasRef);
  const { width, height } = canvas;
  const rect = canvas.getBoundingClientRect();

  // coordinates relative to the canvas
  const [canvasX, canvasY] = [clientX - rect.left, clientY - rect.top];

  const xN = canvasX / width;
  const yN = canvasY / height;
  return { xN, yN };
}

// function drawText(context, text, x, y, textSize = 20, textColor = "white") {
//   context.save();

//   context.font = `${textSize}pt bold Calibri`;
//   context.shadowBlur = 3;
//   context.shadowColor = "#000000";
//   context.shadowOffs = 0;
//   context.fillStyle = textColor;
//   context.textAlign = "center";
//   context.strokeStyle = "black";
//   context.lineWidth = 0.2;
//   context.fillText(text, x, y);
//   context.strokeText(text, x, y);

//   context.restore();
// }

// const isNearLine = (x, y, p1, p2) => {
//   // mouse point
//   const pMouse = { x, y };

//   const p1P2LineLength = getLineLength(p1, p2);
//   const p1PMouseLineLength = getLineLength(pMouse, p2);
//   const pMouseP2LineLength = getLineLength(p1, pMouse);

//   const threshold = 0.05;
//   const p1PMouseP2LineLength = p1PMouseLineLength + pMouseP2LineLength;

//   return p1PMouseP2LineLength - p1P2LineLength < threshold;
// };

const DrawArea = ({
  canvasClassNames,
  canvasRef,
  selectedCounter,
  reRender,
  counters,
  imageURL,
  width,
  height,
}) => {
  const [action, setAction] = useState(CANVAS_STAGES.IDLE);
  const [lineType, setLineType] = useState(LINE_TYPES_OBJECT.COUNT_LINE);
  const [selectedPoint, setSelectedPoint] = useState();

  // const canvasDiv = document.getElementById("canvas-div");
  // const canvasDivWidth = canvasDiv?.clientWidth || 600;
  // const canvasDivHeight = (canvasDivWidth * 4) / 6;

  // console.log("draw area re rendered");
  useLayoutEffect(() => {
    const canvas = document.getElementById(canvasRef);

    const context = canvas.getContext("2d");
    context.clearRect(0, 0, canvas.width, canvas.height);

    // Draw bounding box
    drawBoundingBox(context, canvasRef, CANVAS_MARGIN_PERCENTAGE);

    // draw all counters
    counters.forEach((counter) => {
      counter.drawCounter(canvas, selectedCounter);
    });

    // console.log(canvas.width, canvas.height);
  }, [selectedCounter, counters, imageURL, canvasRef, width, height]);

  const handleMouseDown = (event) => {
    if (selectedCounter && isInAllowedArea(event, CANVAS_MARGIN_PERCENTAGE)) {
      const { xN, yN } = getNormalizedCoordinatesWrtCanvas(event);
      const grabPoint = selectedCounter.getGrabPoint(xN, yN);
      if (grabPoint) {
        setSelectedPoint(grabPoint);
        setAction(CANVAS_STAGES.MOVING);
      } else if (action === CANVAS_STAGES.IDLE) {
        let currentLineType;
        if (!selectedCounter.countLine) {
          selectedCounter.createCountLine(xN, yN);
          currentLineType = LINE_TYPES_OBJECT.COUNT_LINE;
        } else if (
          selectedCounter.hasTurningMovement &&
          !selectedCounter.exitLine
        ) {
          selectedCounter.createExitLine(xN, yN);
          currentLineType = LINE_TYPES_OBJECT.EXIT_LINE;
        } else if (selectedCounter.measureSpeed && !selectedCounter.speedLine) {
          selectedCounter.createSpeedLine(xN, yN);
          currentLineType = LINE_TYPES_OBJECT.SPEED_LINE;
        }
        if (currentLineType) {
          setAction(CANVAS_STAGES.DRAWING);
          setLineType(currentLineType);
        }
        console.log(currentLineType);
      }
      // console.log(canvasX, canvasY);
      reRender(counters);
    }
    // if (tool === "selection") {
    //   const element = getElementAtPosition(canvasX, canvasY, elements);

    //   if (element) {
    //     setAction("moving");
    //     setMovingElement(element);
    //   }
    //   // if we are on an element
    // } else {
    //   setAction("drawing");

    //   const element = createLineElement(canvasX, canvasY, canvasX, canvasY);
    //   setElements((prevState) => [element, ...prevState]);
    // }
  };

  const handleMouseMove = (event) => {
    if (selectedCounter && isInAllowedArea(event, CANVAS_MARGIN_PERCENTAGE)) {
      const { xN, yN } = getNormalizedCoordinatesWrtCanvas(event);

      if (action === CANVAS_STAGES.MOVING) {
        selectedPoint.setPoint(xN, yN);
        reRender(counters);
      } else if (action === CANVAS_STAGES.DRAWING) {
        // console.log(selectedCounter);
        selectedCounter[lineType].updatePoint(xN, yN);
        reRender(counters);
      }
    }
    // if (action === "drawing") {
    //   const index = 0; //elements.length - 1;
    //   const { x1, y1 } = elements[index];
    //   const updatedElement = createLineElement(x1, y1, canvasX, canvasY);

    //   const elementsCopy = [...elements];
    //   elementsCopy[index] = updatedElement;
    //   setElements(elementsCopy);
    //   //   console.log(clientX, clientY);
    // } else if (action === "moving") {
    //   const index = elements.indexOf(movingElement); //elements.length - 1;
    //   const { x1, y1 } = elements[index];
    //   //   const { x: x1, y: y1 } = line.p1;
    //   //   const line = elements[index].line;
    //   //   const { x: x1, y: y1 } = line.p1;
    //   const updatedElement = createLineElement(x1, y1, canvasX, canvasY);

    //   const elementsCopy = [...elements];
    //   elementsCopy[index] = updatedElement;
    //   setMovingElement(updatedElement);
    //   setElements(elementsCopy);
    // }
    // if (tool === "selection") {
    //   event.target.style.cursor = getElementAtPosition(
    //     canvasX,
    //     canvasY,
    //     elements
    //   )
    //     ? action === "moving"
    //       ? "grabbing"
    //       : "grab"
    //     : "default";
    // }
  };

  const handleMouseUp = () => {
    setAction(CANVAS_STAGES.IDLE);
    reRender(counters);
  };

  const styles = StyleSheet.create({
    canvasStyles: {
      backgroundSize: "100% 100%",
      backgroundRepeat: "no-repeat",
      // width: "100%",
    },
  });

  // const canvas = document.getElementById("canvas");
  // if (canvas) canvas.height = (canvas?.width || 1 * 4) / 6;

  return (
    <canvas
      id={canvasRef}
      className={classNames(css(styles.canvasStyles), canvasClassNames)}
      // width="100%"
      height={height}
      width={width}
      // height={canvasDivHeight}
      // width={canvasDivWidth}
      style={{ background: `url(${imageURL})` }}
      onMouseDown={handleMouseDown}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
    ></canvas>
  );
};

// const styles = StyleSheet.create({
//   canvasStyles: { backgroundSize: "100% 100%", backgroundRepeat: "no-repeat" },
// });

export default DrawArea;
