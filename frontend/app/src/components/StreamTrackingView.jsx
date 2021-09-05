import React from "react";
import { Row } from "react-bootstrap";
import { BACK_STREAM_BASE_URL } from "./../services/apiCalls";
import { css, StyleSheet } from "aphrodite";

const StreamTrackingView = ({ sid, stream, setStream }) => {
  const { streamLabel, sheetUrl, imageStreamUrlSuffix } = stream;
  return (
    <React.Fragment>
      <Row>
        <h6 className="pb-3">
          Live stats for the stream can be viewed from the following URL:
        </h6>
        <span>
          {`${streamLabel}:`}{" "}
          <a href={sheetUrl} target="_blank" rel="noreferrer">
            {sheetUrl}
          </a>
        </span>
      </Row>
      <Row className="justify-content-center my-3">
        <img
          className={css(styles.backStream)}
          src={`${BACK_STREAM_BASE_URL}/${imageStreamUrlSuffix}`}
          alt="back stream"
        />
      </Row>
    </React.Fragment>
  );
};

const styles = StyleSheet.create({
  backStream: {
    maxWidth: 500,
  },
});

export default StreamTrackingView;
