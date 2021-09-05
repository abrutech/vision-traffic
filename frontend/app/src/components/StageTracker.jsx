import React from "react";

import classNames from "classnames";
import { Container, Row } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";

const StageTracker = ({ currentStage, totalStages = 4 }) => {
  const stages = {};
  for (let index = 1; index <= totalStages; index++) {
    stages[index] = index < currentStage;
  }
  return (
    <Container>
      <Row className="justify-content-center align-items-center my-3">
        {Object.entries(stages).map(([k, v]) => (
          <div
            className={classNames(
              "d-flex justify-content-center align-items-center mx-2",
              css(
                styles.stage,
                v && styles.completed,
                k === currentStage.toString() ? styles.current : ""
              )
            )}
            key={k}
          >
            {k}
          </div>
        ))}
      </Row>
    </Container>
  );
};

const styles = StyleSheet.create({
  stage: {
    height: 30,
    width: 30,
    border: "2px solid #8DAD68",
    borderRadius: "50%",
    fontWeight: "bold",
  },
  completed: {
    backgroundColor: "#D2FF28",
  },
  current: {
    height: 43,
    width: 43,
    backgroundColor: "rgba(210, 255, 40, 0.3)",
  },
});

export default StageTracker;
