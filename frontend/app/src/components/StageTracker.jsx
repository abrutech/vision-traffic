import React from "react";

import { Container, Row } from "react-bootstrap";
import Step from "@material-ui/core/Step";
import StepLabel from "@material-ui/core/StepLabel";
import Stepper from "@material-ui/core/Stepper";

const StageTracker = ({ currentStage }) => {
  const steps = ["Uploads", "Configure", "Running", "Finish"];
  return (
    <Container>
      <Row className="justify-content-center">
        <Stepper className="w-50" activeStep={currentStage} alternativeLabel>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>
      </Row>
    </Container>
  );
};

export default StageTracker;
