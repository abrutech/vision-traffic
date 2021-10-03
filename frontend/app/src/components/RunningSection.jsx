import React, { useContext, useEffect, useState } from "react";

import Button from "@material-ui/core/Button";
import {
  getClasses,
  getAllSheetUrl,
  // getStreamStatus,
  // getSessionStatus,
} from "../services/apiCalls";
import { Card, Col, Row, Tab, Tabs } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";
import { BACK_STREAM_BASE_URL } from "./../services/apiCalls";

import Swal from "sweetalert2";

import fireLoadingModal from "./../utilities/fireLoadingModal";
import { SidContext } from "../App";
import StageTracker from "./StageTracker";
import classNames from "classnames";

const RunningSection = ({ setStage }) => {
  const sid = useContext(SidContext);

  const [loading, setLoading] = useState(true);
  const [streamNames, setStreamNames] = useState([]);
  const [streams, setStreams] = useState({});
  const [activeStream, setActiveStream] = useState();

  useEffect(() => {
    (async () => {
      fireLoadingModal({
        title: "Please wait!",
      });
      const activeVehicleClasses = await getClasses(sid, "all");
      console.log("activeVehicleClasses", activeVehicleClasses);

      const streamNames = Object.keys(activeVehicleClasses);
      const sheetUrls = await getAllSheetUrl(sid);

      const streamsInit = {};

      streamNames.forEach((stream) => {
        streamsInit[stream] = {
          streamLabel: stream,
          sheetUrl: sheetUrls[stream],
          activeVehicleClasses: activeVehicleClasses[stream],
          countType: "all_time",
          imageStreamUrlSuffix: `${sid}/${stream}?filetype=webp`,
          completed: false,
        };
      });

      setStreams(streamsInit);
      setStreamNames(streamNames);
      setActiveStream(streamNames[0]);
      setLoading(false);
      Swal.close();
    })();
  }, [sid]);

  const handleTabSelect = (streamName) => {
    // check whether all streams are done processing
    // console.log("session status: ", getSessionStatus(sid));
    // getStreamStatus(sid, streamName).then((result) => {
    //   if (result !== "RUNNING") {
    //     streams[streamName].completed = true;
    //   }
    setActiveStream(streamName);
    // });
  };

  if (loading) return null;

  //   const submitReady = !Object.entries(streams).some(
  //     ([k, v]) => v.counters.length === 0
  //   );
  const { streamLabel, sheetUrl, imageStreamUrlSuffix, completed } =
    streams[activeStream];

  return (
    <React.Fragment>
      <StageTracker currentStage={2} />
      <Card className={classNames(css(styles.backStreamCard), "my-5 mx-auto")}>
        <Card.Header>
          <Row>
            <Col className="d-flex justify-content-center">
              <Tabs
                id="controlled-tabs-running"
                activeKey={activeStream}
                onSelect={(k) => handleTabSelect(k)}
              >
                {streamNames.map((streamName) => (
                  <Tab
                    key={streamName}
                    eventKey={streamName}
                    title={streamName.replace(/\.[^/.]+$/, "")}
                  />
                ))}
              </Tabs>
            </Col>
          </Row>
        </Card.Header>
        <Card.Body className="text-center">
          {completed ? (
            `The stream [${streamLabel}] is finished processing. Use the following URL`
          ) : (
            <img
              className={css(styles.backStream)}
              src={`${BACK_STREAM_BASE_URL}/${imageStreamUrlSuffix}`}
              alt="back stream"
            />
          )}
        </Card.Body>
        <Card.Footer className="d-flex justify-content-center">
          <Button
            variant="contained"
            color="primary"
            onClick={() => window.open(sheetUrl, "_blank")}
          >
            View Live Stats
          </Button>
        </Card.Footer>
      </Card>
    </React.Fragment>
  );
};

const styles = StyleSheet.create({
  backStream: {
    maxWidth: 500,
  },
  backStreamCard: {
    maxWidth: 600,
  },
});

export default RunningSection;
