import React, { useContext, useEffect, useState } from "react";

import { Container, Row, Spinner } from "react-bootstrap";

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
      <StageTracker currentStage={3} />
      <Container className="pt-5">
        <h4 className="pb-3">
          We are done processing the video feeds for SID:{" "}
          {<span style={{ color: "green" }}>{sid}</span>}. Please use the
          following URLs to view the results.
        </h4>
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
      </Container>
    </React.Fragment>
  );
};

export default AllDoneSection;
