import React from "react";

import { Container, Row } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";
import Stepper from "react-stepper-horizontal";

const StageTracker = ({ currentStage }) => {
  return (
    <Container>
      <Row className="justify-content-center">
        <div id="stepper" className={css(styles.stepper)}>
          <Stepper
            className="m-0"
            circleFontSize={18}
            activeColor="#D2FF28"
            completeColor="#D2FF28"
            circleFontColor="#000"
            completeBarColor="#8D9112"
            steps={[
              { title: "Upload" },
              { title: "Configure" },
              { title: "Running" },
              { title: "Finish" },
            ]}
            activeStep={currentStage - 1}
          />
        </div>
      </Row>
    </Container>
  );
};

const styles = StyleSheet.create({
  stepper: {
    maxWidth: "60%",
  },
});

export default StageTracker;
