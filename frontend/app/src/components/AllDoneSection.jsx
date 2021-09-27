import React, { useContext, useEffect, useState } from "react";

import { Card, Row, Spinner } from "react-bootstrap";

import classNames from "classnames";
import { css, StyleSheet } from "aphrodite";
import { getAllSheetUrl } from "../services/apiCalls";
import { SidContext } from "./../App";
import StageTracker from "./StageTracker";

const AllDoneSection = () => {
  const sid = useContext(SidContext);
  const [loading, setLoading] = useState(true);
  const [urls, setUrls] = useState([]);

  useEffect(() => {
    getAllSheetUrl(sid).then((result) => {
      console.log(result);
      setUrls(result);
      setLoading(false);
    });
  }, [sid]);

  if (loading) return <Spinner animation="grow" />;

  return (
    <React.Fragment>
      <StageTracker currentStage={4} />
      <Card className={classNames(css(styles.allDoneCard), "my-5 mx-auto")}>
        <Card.Header className="text-center">
          <h5>
            We are done processing the video feeds for SID:{" "}
            {<span style={{ color: "green" }}>{sid}</span>}. Please use the
            following URLs to view the results.
          </h5>
        </Card.Header>
        <Card.Body className="text-center">
          {Object.keys(urls).map((streamName, index) => (
            <Row key={index}>
              <span>
                {`${streamName}:`}{" "}
                <a href={urls[streamName]} target="_blank" rel="noreferrer">
                  {urls[streamName]}
                </a>
              </span>
            </Row>
          ))}
        </Card.Body>
      </Card>
    </React.Fragment>
  );
};

const styles = StyleSheet.create({
  allDoneCard: {
    maxWidth: 1200,
  },
});

export default AllDoneSection;
