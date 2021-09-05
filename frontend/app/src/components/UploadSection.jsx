import React from "react";
import { Container } from "react-bootstrap";
import UppyComponent from "./UppyComponent";
import Separator from "./Separator";
import { css, StyleSheet } from "aphrodite";
import classNames from "classnames";
import StageTracker from "./StageTracker";

const UploadSection = ({ setStage }) => {
  return (
    <React.Fragment>
      <StageTracker currentStage={1} />
      <Container className={classNames(css(styles.container), "mt-5")}>
        <h3 className="mb-3">Upload the video files</h3>
        <UppyComponent setStage={setStage} />
        <Separator />
        <h5 className="text-center">Enter the stream link below</h5>
      </Container>
    </React.Fragment>
  );
};

const styles = StyleSheet.create({
  container: {
    maxWidth: 700,
  },
});

export default UploadSection;
