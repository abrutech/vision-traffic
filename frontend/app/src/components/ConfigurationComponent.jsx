import React, { useContext, useEffect, useState } from "react";
import {
  getAllClasses,
  getThumbnails,
  getValidStreamNames,
} from "../services/apiCalls";
import { Button, Card, Col, Row, Tab, Tabs } from "react-bootstrap";

import Swal from "sweetalert2";

import fireLoadingModal from "./../utilities/fireLoadingModal";
import { SidContext } from "../App";
import StreamConfigurationView from "./StreamConfigurationView";
import StageTracker from "./StageTracker";
import { css, StyleSheet } from "aphrodite";
import classNames from "classnames";
import { handleSubmit } from "./../services/supportFunctions";
import { FLOW_STAGES } from "../services/constants";

const NUMBER_OF_THUMBNAILS = 5;
const FRAMES_BETWEEN_THUMBNAILS = 20;
const DEFAULT_INTERVAL_MINS = 15;

const ConfigurationComponent = ({ setStage }) => {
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
      const streamNames = await getValidStreamNames(sid);
      const allVehicleClasses = await getAllClasses();
      const thumbnails = await getThumbnails(
        sid,
        NUMBER_OF_THUMBNAILS,
        FRAMES_BETWEEN_THUMBNAILS
      );

      const vehicleClasses = allVehicleClasses.reduce((obj, vehicleClass) => {
        obj[vehicleClass] = true;
        return obj;
      }, {});

      const streamsInit = {};
      streamNames.forEach((stream) => {
        streamsInit[stream] = {
          counters: [],
          activeVehicleClasses: { ...vehicleClasses },
          thumbnails: thumbnails[stream],
          selectedThumbnail: 1,
          selectedCounter: null,
          intervalMins: DEFAULT_INTERVAL_MINS,
        };
      });

      setStreamNames(streamNames);
      setActiveStream(streamNames[0]);
      setStreams(streamsInit);
      setLoading(false);
      Swal.close();
    })();
  }, [sid]);
  // console.log("streamNames", streamNames);
  // console.log("streams", streams);
  // console.log("activeStream", activeStream);

  if (loading) return null;

  const submitReady = !Object.entries(streams).some(
    ([k, v]) => v.counters.length === 0
  );

  return (
    <React.Fragment>
      <StageTracker currentStage={1} />
      <Card className="mt-3 mx-4">
        <Card.Header>
          <Row>
            <Col sm={10}>
              <Tabs
                id="controlled-tabs"
                activeKey={activeStream}
                onSelect={(k) => setActiveStream(k)}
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
            <Col sm={2} className="d-flex justify-content-end">
              <Button
                disabled={!submitReady}
                className={classNames(css(styles.button), "w-100")}
                variant="success"
                size="sm"
                onClick={() => {
                  handleSubmit(sid, streams).then(
                    (result) => result === "OK" && setStage(FLOW_STAGES.RUNNING)
                  );
                }}
              >
                Submit
              </Button>
            </Col>
          </Row>
        </Card.Header>
        <Card.Body>
          <StreamConfigurationView
            stream={streams[activeStream]}
            setStream={(stream) =>
              setStreams({ ...streams, [activeStream]: stream })
            }
          />
        </Card.Body>
      </Card>
    </React.Fragment>
  );
};

const styles = StyleSheet.create({
  button: {
    maxWidth: 300,
    backgroundColor: "#33A64C",
    border: 0,
  },
});

export default ConfigurationComponent;
